"""
🏆 LatAm Truth Oracle — Reward Package
"""

from reward.reward import calculate_rewards, display_reward_table, accuracy_score, proof_score, latency_score
from reward.ocr_verifier import verify_proof_image, create_dummy_proof

__all__ = [
    "calculate_rewards",
    "display_reward_table",
    "accuracy_score",
    "proof_score",
    "latency_score",
    "verify_proof_image",
    "create_dummy_proof",
]
