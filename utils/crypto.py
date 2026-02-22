"""
🔐 LatAm Truth Oracle — Crypto Utilities
Hashing, nonce generation, and signature helpers.
"""

import hashlib
import secrets
import time


def generate_nonce(length: int = 16) -> str:
    """Generate a cryptographically secure random nonce."""
    return secrets.token_hex(length)


def sha256_hash(data: str) -> str:
    """Compute SHA256 hash of a string."""
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


def generate_challenge_hash() -> str:
    """Generate a unique challenge hash for a new round."""
    raw = f"{time.time()}:{generate_nonce(32)}"
    return sha256_hash(raw)


def compute_commit_hash(prices_str: str, challenge_response: str, nonce: str) -> str:
    """Compute the commit hash from reveal data components."""
    full_str = f"{prices_str}|{challenge_response}|{nonce}"
    return sha256_hash(full_str)


def verify_hash_match(commit_hash: str, reveal_hash: str) -> bool:
    """Verify that the reveal hash matches the commit hash."""
    return commit_hash == reveal_hash
