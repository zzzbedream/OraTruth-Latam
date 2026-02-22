"""
📡 LatAm Truth Oracle — Validator Neuron
Orchestrates the commit-reveal cycle, scores miners, and sets weights.

Usage:
    python neurons/validator.py --netuid <NETUID> --subtensor.network test \
        --wallet.name validator --wallet.hotkey default
"""

import asyncio
import time
import argparse
import traceback
from typing import Dict, List, Optional

import bittensor as bt
import numpy as np

from protocol.oracle import OracleSynapse, generate_challenge, verify_commit_reveal
from reward.reward import calculate_rewards, display_reward_table
from reward.ocr_verifier import verify_proof_image
from utils.logger import (
    print_banner, print_phase, print_miner_response,
    print_score_summary, create_countdown, print_weights_set, console
)


class OracleValidator:
    """
    Validator for the LatAm Truth Oracle subnet.

    Lifecycle per round:
    1. Generate challenge hash
    2. Send commit request to all miners
    3. Wait 60 seconds (anti-gaming timeout)
    4. Send reveal request to all miners
    5. Verify commit-reveal hash matches
    6. Score responses (accuracy, proof, latency)
    7. Set weights on-chain
    """

    def __init__(self, config: bt.config):
        self.config = config

        # Initialize Bittensor components
        self.wallet = bt.wallet(config=config)
        self.subtensor = bt.subtensor(config=config)
        self.metagraph = self.subtensor.metagraph(config.netuid)
        self.dendrite = bt.dendrite(wallet=self.wallet)

        # Validator state
        self.commit_timeout = 30  # seconds for commit phase
        self.reveal_timeout = 30  # seconds for reveal phase
        self.anti_gaming_delay = 60  # seconds between commit and reveal
        self.round_interval = 120  # seconds between rounds
        self.current_round = 0

        # Storage for current round
        self.commits: Dict[int, object] = {}
        self.reveals: Dict[int, object] = {}
        self.response_times: Dict[int, float] = {}

        console.print(f"[green]✅ Validator initialized[/green]")
        console.print(f"  [dim]Wallet: {self.wallet.name}[/dim]")
        console.print(f"  [dim]Network: {config.subtensor.network}[/dim]")
        console.print(f"  [dim]NetUID: {config.netuid}[/dim]")
        console.print(f"  [dim]Miners: {len(self.metagraph.uids)}[/dim]")
        console.print()

    def get_miner_uids(self) -> List[int]:
        """Get list of miner UIDs from the metagraph."""
        my_uid = self.metagraph.hotkeys.index(self.wallet.hotkey.ss58_address)
        uids = [uid.item() for uid in self.metagraph.uids if uid.item() != my_uid]
        return uids

    async def run_commit_phase(self, challenge_hash: str, miner_uids: List[int]):
        """Phase 1: Send challenge and collect commits."""
        print_phase("COMMIT", f"Challenge: {challenge_hash[:16]}... → {len(miner_uids)} miners")

        axons = [self.metagraph.axons[uid] for uid in miner_uids]

        synapse = OracleSynapse(
            challenge_hash=challenge_hash,
            phase="commit",
            target_currencies=["CLP", "ARS", "BRL"],
            target_products=["bread", "milk", "rice"],
        )

        start_time = time.time()
        responses = self.dendrite.query(
            axons=axons,
            synapse=synapse,
            timeout=self.commit_timeout,
        )

        for uid, response in zip(miner_uids, responses):
            elapsed = time.time() - start_time
            if response is not None and response.commit is not None:
                self.commits[uid] = response.commit
                self.response_times[uid] = elapsed
                print_miner_response(uid, "COMMIT", f"hash={response.commit.commit_hash[:12]}...")
            else:
                print_miner_response(uid, "TIMEOUT", "No commit received")

    async def run_reveal_phase(self, challenge_hash: str, miner_uids: List[int]):
        """Phase 2: Request reveals from miners who committed."""
        committed_uids = [uid for uid in miner_uids if uid in self.commits]
        print_phase("REVEAL", f"Requesting reveals from {len(committed_uids)} miners")

        if not committed_uids:
            console.print("[yellow]  ⚠️ No commits to reveal[/yellow]")
            return

        axons = [self.metagraph.axons[uid] for uid in committed_uids]

        synapse = OracleSynapse(
            challenge_hash=challenge_hash,
            phase="reveal",
        )

        responses = self.dendrite.query(
            axons=axons,
            synapse=synapse,
            timeout=self.reveal_timeout,
        )

        for uid, response in zip(committed_uids, responses):
            if response is not None and response.reveal is not None:
                self.reveals[uid] = response.reveal
                print_miner_response(uid, "REVEAL", f"prices={len(response.reveal.prices)}")
            else:
                print_miner_response(uid, "TIMEOUT", "No reveal received")

    def verify_and_score(self, challenge_hash: str) -> tuple:
        """Verify commit-reveal matches and compute scores."""
        print_phase("SCORE", "Verifying integrity and computing rewards")

        valid_uids = []
        prices = []
        proof_results = []
        response_times = []

        for uid in self.reveals:
            commit = self.commits.get(uid)
            reveal = self.reveals[uid]

            # Verify hash match
            if not verify_commit_reveal(commit, reveal):
                print_miner_response(uid, "FAILED", "Hash mismatch!")
                continue

            # Verify OCR proof
            proof_passed, proof_reason = verify_proof_image(
                reveal.proof_image_b64,
                challenge_hash
            )
            print_miner_response(
                uid,
                "VERIFIED" if proof_passed else "PROOF_FAIL",
                proof_reason
            )

            # Extract average price
            if reveal.prices:
                avg_price = sum(p.price for p in reveal.prices) / len(reveal.prices)
            else:
                avg_price = 0.0

            valid_uids.append(uid)
            prices.append(avg_price)
            proof_results.append(proof_passed)
            response_times.append(self.response_times.get(uid, 30.0))

        # Calculate rewards
        if valid_uids:
            final_scores, breakdown = calculate_rewards(
                prices, proof_results, response_times
            )
            display_reward_table(valid_uids, breakdown)
        else:
            final_scores = []
            breakdown = {}

        total_miners = len(self.commits)
        valid = len(valid_uids)
        print_score_summary(total_miners, valid, total_miners - valid)

        return valid_uids, final_scores

    def set_weights(self, uids: List[int], scores: List[float]):
        """Set weights on-chain based on scores."""
        if not uids or not scores:
            console.print("[yellow]  ⚠️ No valid scores to set weights[/yellow]")
            return

        print_phase("WEIGHT", f"Setting weights for {len(uids)} miners")

        # Normalize scores
        total = sum(scores)
        if total > 0:
            weights = [s / total for s in scores]
        else:
            weights = [1.0 / len(scores)] * len(scores)

        try:
            self.subtensor.set_weights(
                netuid=self.config.netuid,
                wallet=self.wallet,
                uids=uids,
                weights=weights,
            )
            print_weights_set(self.config.netuid, uids, weights)
        except Exception as e:
            console.print(f"[red]  ❌ Failed to set weights: {e}[/red]")

    async def run_round(self):
        """Execute a complete commit-reveal round."""
        self.current_round += 1
        self.commits.clear()
        self.reveals.clear()
        self.response_times.clear()

        console.rule(f"[bold magenta]🔄 Round {self.current_round}[/bold magenta]")
        console.print()

        # Refresh metagraph
        self.metagraph.sync()
        miner_uids = self.get_miner_uids()

        if not miner_uids:
            console.print("[yellow]  ⚠️ No miners found in metagraph[/yellow]")
            return

        # Generate challenge
        challenge_hash = generate_challenge()

        # Phase 1: Commit
        await self.run_commit_phase(challenge_hash, miner_uids)

        # Anti-gaming timeout
        print_phase("TIMEOUT", f"Waiting {self.anti_gaming_delay}s (anti-gaming)")
        create_countdown(self.anti_gaming_delay, "⏳ Anti-Gaming Timeout")

        # Phase 2: Reveal
        await self.run_reveal_phase(challenge_hash, miner_uids)

        # Phase 3: Score
        valid_uids, scores = self.verify_and_score(challenge_hash)

        # Phase 4: Set Weights
        self.set_weights(valid_uids, scores)

    async def run(self):
        """Main loop: run rounds continuously."""
        print_banner()
        console.print("[bold green]🚀 Validator starting...[/bold green]\n")

        while True:
            try:
                await self.run_round()
                console.print(f"\n[dim]Next round in {self.round_interval}s...[/dim]\n")
                await asyncio.sleep(self.round_interval)
            except KeyboardInterrupt:
                console.print("\n[yellow]🛑 Validator stopped by user[/yellow]")
                break
            except Exception as e:
                console.print(f"\n[red]❌ Error in round: {e}[/red]")
                traceback.print_exc()
                await asyncio.sleep(30)


def get_config() -> bt.config:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="LatAm Truth Oracle - Validator")
    parser.add_argument("--netuid", type=int, required=True, help="Subnet UID")

    bt.wallet.add_args(parser)
    bt.subtensor.add_args(parser)
    bt.dendrite.add_args(parser)
    bt.logging.add_args(parser)

    return bt.config(parser)


def main():
    config = get_config()
    validator = OracleValidator(config)
    asyncio.run(validator.run())


if __name__ == "__main__":
    main()
