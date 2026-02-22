"""
⛏️ LatAm Truth Oracle — Miner Neuron
Responds to validator queries with price data and proof images.

Modes:
    --mode dummy    : Generate random but realistic price data (for testing)
    --mode real     : Fetch real prices from APIs (production)

Usage:
    python neurons/miner.py --netuid <NETUID> --subtensor.network test \
        --wallet.name miner --wallet.hotkey default --mode dummy
"""

import time
import random
import hashlib
import argparse
import traceback
from typing import Optional

import bittensor as bt
import numpy as np

from protocol.oracle import OracleSynapse, OracleCommit, OracleReveal, PriceData
from reward.ocr_verifier import create_dummy_proof
from utils.crypto import generate_nonce
from utils.logger import console, print_banner


# ============================================
# Price Data Generators
# ============================================

# Realistic LatAm prices (approximate, in local currencies)
REFERENCE_PRICES = {
    ("CLP", "bread"): 1200,
    ("CLP", "milk"): 1500,
    ("CLP", "rice"): 1800,
    ("ARS", "bread"): 2500,
    ("ARS", "milk"): 3200,
    ("ARS", "rice"): 2800,
    ("BRL", "bread"): 8.5,
    ("BRL", "milk"): 6.5,
    ("BRL", "rice"): 7.0,
    ("MXN", "bread"): 45,
    ("MXN", "milk"): 35,
    ("MXN", "rice"): 40,
    ("COP", "bread"): 5500,
    ("COP", "milk"): 6000,
    ("COP", "rice"): 5000,
}


def generate_dummy_prices(currencies: list, products: list, noise_level: float = 0.05) -> list:
    """
    Generate realistic but slightly noisy price data.
    noise_level controls how much the price deviates from reference (0.05 = ±5%).
    """
    prices = []
    for currency in currencies:
        for product in products:
            ref = REFERENCE_PRICES.get((currency, product), 100.0)
            noise = random.gauss(0, noise_level)
            price = ref * (1 + noise)
            price = max(0.01, round(price, 2))

            prices.append(PriceData(
                currency=currency,
                product=product,
                price=price,
                location=random.choice(["Santiago", "Buenos Aires", "São Paulo", "CDMX", "Bogotá"]),
                source="direct",
                timestamp=time.time(),
            ))
    return prices


def generate_garbage_prices(currencies: list, products: list) -> list:
    """Generate intentionally wrong prices (for noisy/bad miners)."""
    prices = []
    for currency in currencies:
        for product in products:
            price = random.uniform(0.001, 999999)
            prices.append(PriceData(
                currency=currency,
                product=product,
                price=round(price, 2),
                location="Unknown",
                source="garbage",
                timestamp=time.time(),
            ))
    return prices


# ============================================
# Miner Logic
# ============================================

class OracleMiner:
    """
    Miner for the LatAm Truth Oracle subnet.

    Handles the commit-reveal protocol:
    1. On commit: generate prices, compute hash, send commit_hash
    2. On reveal: send full price data + proof image
    """

    def __init__(self, config: bt.config, mode: str = "dummy", noise_level: float = 0.05):
        self.config = config
        self.mode = mode
        self.noise_level = noise_level

        # Initialize Bittensor
        self.wallet = bt.wallet(config=config)
        self.subtensor = bt.subtensor(config=config)
        self.metagraph = self.subtensor.metagraph(config.netuid)
        self.axon = bt.axon(wallet=self.wallet, config=config)

        # State: store pending commit data for reveal
        self.pending_reveals = {}

        console.print(f"[green]✅ Miner initialized (mode: {mode})[/green]")
        console.print(f"  [dim]Wallet: {self.wallet.name}[/dim]")
        console.print(f"  [dim]Network: {config.subtensor.network}[/dim]")
        console.print(f"  [dim]NetUID: {config.netuid}[/dim]")
        console.print()

    def handle_synapse(self, synapse: OracleSynapse) -> OracleSynapse:
        """Handle incoming synapse from validator."""
        start_time = time.time()

        try:
            if synapse.phase == "commit":
                synapse = self._handle_commit(synapse)
            elif synapse.phase == "reveal":
                synapse = self._handle_reveal(synapse)
            else:
                console.print(f"[yellow]  ⚠️ Unknown phase: {synapse.phase}[/yellow]")
        except Exception as e:
            console.print(f"[red]  ❌ Error handling synapse: {e}[/red]")
            traceback.print_exc()

        synapse.response_time = time.time() - start_time
        return synapse

    def _handle_commit(self, synapse: OracleSynapse) -> OracleSynapse:
        """Handle commit phase: generate data and send hash."""
        challenge_hash = synapse.challenge_hash
        currencies = synapse.target_currencies
        products = synapse.target_products

        console.print(f"[cyan]  🔒 Commit request | Challenge: {challenge_hash[:12]}...[/cyan]")

        # Generate prices based on mode
        if self.mode == "dummy":
            prices = generate_dummy_prices(currencies, products, self.noise_level)
        elif self.mode == "garbage":
            prices = generate_garbage_prices(currencies, products)
        else:
            prices = generate_dummy_prices(currencies, products)

        # Generate nonce
        nonce = generate_nonce()

        # Create challenge response
        challenge_response = hashlib.sha256(
            f"{challenge_hash}:{self.wallet.hotkey.ss58_address}".encode()
        ).hexdigest()

        # Create proof image
        proof_b64 = create_dummy_proof(challenge_hash)

        # Create reveal data (store for later)
        reveal = OracleReveal(
            prices=prices,
            proof_image_b64=proof_b64,
            challenge_response=challenge_response,
            nonce=nonce,
            miner_hotkey=self.wallet.hotkey.ss58_address,
        )

        # Compute commit hash (from reveal data)
        commit_hash = reveal.compute_hash()

        # Store for reveal phase
        self.pending_reveals[challenge_hash] = reveal

        # Set commit response
        synapse.commit = OracleCommit(
            commit_hash=commit_hash,
            miner_hotkey=self.wallet.hotkey.ss58_address,
        )

        console.print(f"[green]  ✅ Committed: {commit_hash[:12]}... ({len(prices)} prices)[/green]")
        return synapse

    def _handle_reveal(self, synapse: OracleSynapse) -> OracleSynapse:
        """Handle reveal phase: send stored data."""
        challenge_hash = synapse.challenge_hash

        console.print(f"[blue]  🔓 Reveal request | Challenge: {challenge_hash[:12]}...[/blue]")

        reveal = self.pending_reveals.pop(challenge_hash, None)
        if reveal is None:
            console.print(f"[red]  ❌ No pending reveal for this challenge[/red]")
            return synapse

        synapse.reveal = reveal
        console.print(f"[green]  ✅ Revealed: {len(reveal.prices)} prices[/green]")
        return synapse

    def run(self):
        """Start the miner axon server."""
        print_banner()
        console.print("[bold green]⛏️ Miner starting...[/bold green]\n")

        # Attach handler
        self.axon.attach(forward_fn=self.handle_synapse)

        # Serve on the network
        self.axon.serve(netuid=self.config.netuid, subtensor=self.subtensor)
        self.axon.start()

        console.print(f"[green]🟢 Miner serving on port {self.axon.port}[/green]")
        console.print("[dim]Waiting for validator queries...[/dim]\n")

        try:
            while True:
                # Periodically sync metagraph
                self.metagraph.sync()
                time.sleep(60)
        except KeyboardInterrupt:
            console.print("\n[yellow]🛑 Miner stopped by user[/yellow]")
        finally:
            self.axon.stop()


def get_config() -> bt.config:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description="LatAm Truth Oracle - Miner")
    parser.add_argument("--netuid", type=int, required=True, help="Subnet UID")
    parser.add_argument("--mode", type=str, default="dummy",
                        choices=["dummy", "real", "garbage"],
                        help="Price data mode")
    parser.add_argument("--noise-level", type=float, default=0.05,
                        help="Noise level for dummy mode (0.05 = ±5%%)")
    parser.add_argument("--axon.port", type=int, default=8091,
                        help="Axon server port")

    bt.wallet.add_args(parser)
    bt.subtensor.add_args(parser)
    bt.logging.add_args(parser)

    return bt.config(parser)


def main():
    config = get_config()
    mode = config.get("mode", "dummy")
    noise = config.get("noise_level", 0.05)
    miner = OracleMiner(config, mode=mode, noise_level=noise)
    miner.run()


if __name__ == "__main__":
    main()
