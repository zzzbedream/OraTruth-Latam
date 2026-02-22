"""
🏛️ LatAm Truth Oracle — Protocol Definition
Pydantic models for the Commit-Reveal Oracle Synapse

Flow:
  1. Validator sends challenge_hash to miners
  2. Miners respond with commit_hash = SHA256(price_data)
  3. After 60s timeout, miners reveal full data
  4. Validator verifies hash match and scores responses
"""

import hashlib
import time
from typing import Optional, List
from pydantic import BaseModel, Field
import bittensor as bt


class PriceData(BaseModel):
    """Individual price observation from a miner."""
    currency: str = Field(..., description="Currency code (CLP, ARS, BRL, MXN, COP)")
    product: str = Field(..., description="Product name (bread, milk, rice, etc.)")
    price: float = Field(..., ge=0, description="Observed price in local currency")
    location: str = Field(default="", description="City or region")
    source: str = Field(default="direct", description="Data source (direct, web, api)")
    timestamp: float = Field(default_factory=time.time, description="Unix timestamp")

    def to_hash_string(self) -> str:
        """Create deterministic string for hashing."""
        return f"{self.currency}:{self.product}:{self.price:.4f}:{self.location}:{self.source}"


class OracleCommit(BaseModel):
    """Commit phase: miner sends hash of their data."""
    commit_hash: str = Field(..., description="SHA256 hash of the full response data")
    miner_hotkey: str = Field(default="", description="Miner's hotkey for identification")
    timestamp: float = Field(default_factory=time.time)


class OracleReveal(BaseModel):
    """Reveal phase: miner sends full data for verification."""
    prices: List[PriceData] = Field(default_factory=list, description="List of price observations")
    proof_image_b64: Optional[str] = Field(default=None, description="Base64 encoded proof image")
    challenge_response: str = Field(default="", description="Response to the challenge hash")
    nonce: str = Field(default="", description="Random nonce used in commit hash")
    miner_hotkey: str = Field(default="", description="Miner's hotkey")
    timestamp: float = Field(default_factory=time.time)

    def compute_hash(self) -> str:
        """Compute SHA256 hash of this reveal data (must match commit)."""
        data_str = "|".join([p.to_hash_string() for p in self.prices])
        full_str = f"{data_str}|{self.challenge_response}|{self.nonce}"
        return hashlib.sha256(full_str.encode()).hexdigest()


class OracleSynapse(bt.Synapse):
    """
    Main Synapse for the LatAm Truth Oracle subnet.
    
    Used in two phases:
    - Phase 1 (Commit): Validator sets challenge_hash, miner responds with commit
    - Phase 2 (Reveal): Validator requests reveal, miner sends full data
    """

    # --- Validator → Miner (Query) ---
    challenge_hash: str = ""
    phase: str = "commit"  # "commit" or "reveal"
    target_currencies: List[str] = Field(default_factory=lambda: ["CLP", "ARS", "BRL"])
    target_products: List[str] = Field(default_factory=lambda: ["bread", "milk", "rice"])

    # --- Miner → Validator (Response) ---
    commit: Optional[OracleCommit] = None
    reveal: Optional[OracleReveal] = None

    # --- Metadata ---
    response_time: float = 0.0

    def deserialize(self):
        """Deserialize the synapse response."""
        if self.phase == "commit":
            return self.commit
        return self.reveal

    class Config:
        """Pydantic config."""
        arbitrary_types_allowed = True


def generate_challenge() -> str:
    """Generate a unique challenge hash for a new round."""
    import secrets
    raw = f"{time.time()}:{secrets.token_hex(16)}"
    return hashlib.sha256(raw.encode()).hexdigest()


def verify_commit_reveal(commit: OracleCommit, reveal: OracleReveal) -> bool:
    """Verify that the reveal data matches the commit hash."""
    if commit is None or reveal is None:
        return False
    computed = reveal.compute_hash()
    return computed == commit.commit_hash
