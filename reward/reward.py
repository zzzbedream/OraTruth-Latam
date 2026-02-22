"""
🏆 LatAm Truth Oracle — Reward Mechanism
Scoring function with 60/30/10 weights:
  - 60% Accuracy (Gaussian consensus)
  - 30% Proof (OCR verification)
  - 10% Latency (exponential decay)
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from rich.console import Console
from rich.table import Table

console = Console()


def gaussian_score(value: float, mean: float, std: float) -> float:
    """
    Gaussian scoring: exp(-z²/2) where z = (value - mean) / std
    Returns 0 for outliers (z > 2σ), 1 for perfect consensus.
    """
    if std < 1e-6:
        return 1.0 if abs(value - mean) < 1e-6 else 0.0

    z = abs(value - mean) / std
    if z > 2.0:
        return 0.0  # Outlier penalty
    return float(np.exp(-0.5 * z * z))


def accuracy_score(prices: List[float]) -> List[float]:
    """
    Calculate accuracy scores using Gaussian consensus.
    Miners reporting prices close to the consensus get high scores.
    """
    if not prices:
        return []
    if len(prices) == 1:
        return [1.0]

    arr = np.array(prices, dtype=float)
    mean = np.mean(arr)
    std = np.std(arr)

    return [gaussian_score(p, mean, std) for p in prices]


def proof_score(proof_results: List[bool]) -> List[float]:
    """
    Binary scoring for OCR proof verification.
    PASS = 1.0, FAIL = 0.0
    """
    return [1.0 if passed else 0.0 for passed in proof_results]


def latency_score(response_times: List[float], decay_constant: float = 10.0) -> List[float]:
    """
    Exponential decay scoring: exp(-t/decay_constant)
    Faster responses get higher scores.
    """
    scores = []
    for t in response_times:
        if t <= 0:
            scores.append(1.0)
        else:
            scores.append(float(np.exp(-t / decay_constant)))
    return scores


def calculate_rewards(
    prices: List[float],
    proof_results: List[bool],
    response_times: List[float],
    w_accuracy: float = 0.6,
    w_proof: float = 0.3,
    w_latency: float = 0.1
) -> Tuple[List[float], Dict]:
    """
    Calculate final rewards using weighted scoring.

    Args:
        prices: List of reported prices from each miner
        proof_results: List of OCR verification results
        response_times: List of response times in seconds
        w_accuracy: Weight for accuracy score (default 0.6)
        w_proof: Weight for proof score (default 0.3)
        w_latency: Weight for latency score (default 0.1)

    Returns:
        Tuple of (final_scores, breakdown_dict)
    """
    n = len(prices)
    if n == 0:
        return [], {}

    # Calculate component scores
    acc_scores = accuracy_score(prices)
    prf_scores = proof_score(proof_results)
    lat_scores = latency_score(response_times)

    # Weighted combination
    final_scores = []
    for i in range(n):
        score = (
            w_accuracy * acc_scores[i] +
            w_proof * prf_scores[i] +
            w_latency * lat_scores[i]
        )
        final_scores.append(round(score, 6))

    # Build breakdown
    breakdown = {
        "accuracy_scores": acc_scores,
        "proof_scores": prf_scores,
        "latency_scores": lat_scores,
        "final_scores": final_scores,
        "weights": {"accuracy": w_accuracy, "proof": w_proof, "latency": w_latency},
        "consensus_mean": float(np.mean(prices)) if prices else 0.0,
        "consensus_std": float(np.std(prices)) if prices else 0.0,
    }

    return final_scores, breakdown


def display_reward_table(
    uids: List[int],
    breakdown: Dict,
    title: str = "🏆 Reward Breakdown"
):
    """Display a rich table with reward breakdown for each miner."""
    table = Table(title=title, show_lines=True)

    table.add_column("UID", style="cyan", justify="center")
    table.add_column("🎯 Accuracy (60%)", style="green", justify="center")
    table.add_column("📸 Proof (30%)", style="blue", justify="center")
    table.add_column("⚡ Latency (10%)", style="yellow", justify="center")
    table.add_column("🏆 Final Score", style="magenta bold", justify="center")

    acc = breakdown.get("accuracy_scores", [])
    prf = breakdown.get("proof_scores", [])
    lat = breakdown.get("latency_scores", [])
    final = breakdown.get("final_scores", [])

    for i, uid in enumerate(uids):
        table.add_row(
            str(uid),
            f"{acc[i]:.4f}" if i < len(acc) else "-",
            f"{prf[i]:.4f}" if i < len(prf) else "-",
            f"{lat[i]:.4f}" if i < len(lat) else "-",
            f"{final[i]:.4f}" if i < len(final) else "-",
        )

    # Footer with consensus info
    mean = breakdown.get("consensus_mean", 0)
    std = breakdown.get("consensus_std", 0)
    table.caption = f"Consensus: μ={mean:.2f}, σ={std:.2f}"

    console.print(table)
