<div align="center">

# 🏛️ LatAm Truth Oracle

### Decentralized, Censorship-Resistant Price Verification for Latin America

*Trustless price discovery powered by Bittensor — because 700 million people deserve data they can verify.*

[![Bittensor](https://img.shields.io/badge/Bittensor-Subnet-purple?style=for-the-badge)](https://bittensor.com/)
[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red?style=for-the-badge&logo=streamlit)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

[Design Proposal](docs/SUBNET_DESIGN_PROPOSAL.md) · [Pitch Deck](docs/PITCH_DECK.md) · [Demo Video](#-demo-video)

</div>

---

## 🎯 Vision

**LatAm Truth Oracle** is a Bittensor subnet that creates the world's first **physically-verified, real-time consumer price index** for Latin America. Human miners report prices from on-the-ground markets; validators verify authenticity through a **cryptographic commit-reveal protocol** and **OCR-based proof of physical presence**. The result: a trustworthy price feed that no government, corporation, or bad actor can manipulate.

> *"What if you could verify the price of bread in Buenos Aires without trusting anyone?"*

---

## 🔴 The Problem

Latin America faces a **crisis of data trust**:

| Country | Issue |
|---------|-------|
| 🇦🇷 **Argentina** | Government manipulated official inflation by **2-3×** for 8 years (INDEC scandal, 2007-2015) |
| 🇻🇪 **Venezuela** | Official exchange rate diverged **1,000×** from black market reality |
| 🇨🇱🇧🇷🇨🇴 **Chile, Brazil, Colombia** | Statistics are monthly, centralized, geographically sparse |
| 🌎 **Region-wide** | **$150B/year** in remittances — senders cannot verify what recipients can buy |

**Existing solutions fail:** Government stats are delayed and biased. Web scrapers miss physical markets. Crypto oracles (Chainlink, Pyth) only cover financial assets, not consumer goods. **No oracle provides physically-verified, real-time consumer price data.**

---

## 💡 The Solution: Commit-Reveal + OCR Proof

```
🔒 COMMIT    →  Miners submit SHA256(price_data) blindly — no one sees another's answer
⏳ 60s WAIT   →  Anti-gaming timeout prevents front-running and coordination
🔓 REVEAL    →  Miners reveal full data + photograph proving physical presence
🏆 SCORE     →  Gaussian consensus (60%) + OCR verification (30%) + Latency (10%)
```

---

## ⚙️ How It Works

### Protocol Lifecycle

```mermaid
sequenceDiagram
    participant V as 📡 Validator
    participant M1 as ⛏️ Honest Miner
    participant M2 as 🐱 Copycat
    participant M3 as 💀 Attacker

    Note over V: Generate unique challenge_hash
    V->>M1: Challenge (hash + target products)
    V->>M2: Challenge (hash + target products)
    V->>M3: Challenge (hash + target products)

    Note over M1,M3: ── COMMIT PHASE (30s) ──
    M1->>V: commit_hash = SHA256(real_prices + nonce)
    M2->>V: commit_hash = SHA256(copied_prices + nonce)
    M3->>V: commit_hash = SHA256(fake_prices + nonce)

    Note over V: ⏳ 60-second anti-gaming timeout
    Note over V: No communication allowed

    Note over M1,M3: ── REVEAL PHASE (30s) ──
    M1->>V: prices + proof_photo + nonce ✅
    M2->>V: prices + NO proof + nonce ⚠️
    M3->>V: extreme prices + fake photo + nonce ❌

    Note over V: ── VERIFICATION & SCORING ──
    V->>V: 1. Verify SHA256(reveal) == commit_hash
    V->>V: 2. Run EasyOCR on proof images
    V->>V: 3. Compute Gaussian consensus
    V->>V: 4. Calculate weighted scores

    Note over M1: Score: ~0.91 → Earns TAO ✅
    Note over M2: Score: ~0.62 → Reduced reward ⚠️
    Note over M3: Score: ~0.11 → Near-zero reward ❌
```

### Validator Round Lifecycle

```mermaid
graph LR
    A[🎲 Generate<br/>Challenge Hash] --> B[📤 Broadcast<br/>to Miners]
    B --> C[🔒 Collect<br/>Commits]
    C --> D[⏳ 60s<br/>Timeout]
    D --> E[🔓 Collect<br/>Reveals]
    E --> F[🔍 Hash<br/>Verification]
    F --> G[📸 OCR<br/>Proof Check]
    G --> H[📊 Gaussian<br/>Consensus]
    H --> I[🏆 Score<br/>60/30/10]
    I --> J[⚖️ Set<br/>Weights]
    J --> A

    style A fill:#667eea,stroke:#333,color:#fff
    style D fill:#f5a623,stroke:#333,color:#fff
    style I fill:#00b894,stroke:#333,color:#fff
    style J fill:#e17055,stroke:#333,color:#fff
```

### Reward Function

| Component | Weight | Formula | Purpose |
|-----------|--------|---------|---------|
| 🎯 **Accuracy** | **60%** | `exp(-z²/2)` where `z = \|price - μ\| / σ` | Gaussian consensus — miners near the mean are rewarded; outliers beyond **2σ = 0** |
| 📸 **Proof** | **30%** | `PASS = 1.0, FAIL = 0.0` | EasyOCR verification that the miner's photo contains the challenge hash |
| ⚡ **Latency** | **10%** | `exp(-t / 10)` | Exponential decay — faster responses earn a small bonus |

```python
# From reward/reward.py
final_score = 0.60 * accuracy + 0.30 * proof + 0.10 * latency
```

---

## 🛡️ Adversarial Defense: Proof of Physical Truth (PoPT)

Our design constitutes a **genuine Proof of Intelligence/Effort** that cannot be automated by simple bots:

> **The commit-reveal protocol forces miners to cryptographically commit to their price observations *before* seeing any other miner's data, making collusion and front-running mathematically impossible within the 60-second anti-gaming window.** Beyond cryptographic guarantees, the subnet's most powerful defense is the **OCR proof requirement**: miners must physically photograph a handwritten note containing the round's unique challenge hash at the point of sale. This proof-of-presence mechanism creates an irreducible cost of participation — a bot cannot generate a valid photograph from a physical market. The challenge hash changes every round (~120s), so pre-captured images are useless. EasyOCR verification (English + Spanish models) validates the hash at character level, and the Gaussian consensus layer eliminates any fabricated prices that deviate beyond 2σ from the honest majority. The combination of **cryptographic commitment + physical proof + statistical consensus** creates a triple-verification layer where gaming any single dimension still results in a heavily penalized score. This is not proof of compute — it is **proof of physical truth**: a real human, in a real market, observing a real price.

### Attack Vector Matrix

| Attack | Defense | Outcome |
|--------|---------|---------|
| **Front-running** | Commit-reveal: SHA256 hash submitted before data visible | Cannot copy — score intact |
| **Fabrication** | OCR proof: photo with unique challenge hash required | No proof → 30% of score = 0 |
| **Collusion** | 60s timeout + blind commits + Gaussian consensus | Statistically impossible to coordinate |
| **Sybil** | Bittensor registration cost + staking + Gaussian dilution | Economically prohibitive |
| **Replay** | Unique challenge hash per round | Old data → hash mismatch → score = 0 |
| **Bot automation** | Physical photo at market + OCR verification | Bots cannot visit physical markets |

---

## 📋 Technical Specification: Miner I/O

### Input (Validator → Miner)

```json
{
  "challenge_hash": "a1b2c3d4e5f67890abcdef1234567890abcdef1234567890abcdef1234567890",
  "phase": "commit | reveal",
  "target_currencies": ["CLP", "ARS", "BRL", "MXN", "COP"],
  "target_products": ["bread", "milk", "rice"]
}
```

### Output — Commit Phase (Miner → Validator)

```json
{
  "commit_hash": "SHA256(price_data|challenge_response|nonce)",
  "miner_hotkey": "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY",
  "timestamp": 1740268800.0
}
```

### Output — Reveal Phase (Miner → Validator)

```json
{
  "prices": [
    {
      "currency": "CLP",
      "product": "bread",
      "price": 1520.00,
      "location": "Santiago, Mercado Central",
      "source": "direct",
      "timestamp": 1740268800.0
    },
    {
      "currency": "CLP",
      "product": "milk",
      "price": 1180.00,
      "location": "Santiago, Mercado Central",
      "source": "direct",
      "timestamp": 1740268802.0
    }
  ],
  "proof_image_b64": "<base64 encoded JPEG — photo of handwritten challenge hash at market>",
  "challenge_response": "SHA256(challenge_hash + miner_hotkey)",
  "nonce": "a7f3b2e1c9d04f68",
  "miner_hotkey": "5GrwvaEF5zXb26Fz9rcQpDWS57CtERHpNehXCPcNoHGKutQY",
  "timestamp": 1740268805.0
}
```

### Scoring Output (Internal)

```json
{
  "accuracy_scores": [0.9821, 0.8834, 0.9012, 0.8818, 0.1353],
  "proof_scores":    [1.0, 1.0, 1.0, 0.0, 0.0],
  "latency_scores":  [0.8187, 0.7408, 0.8607, 0.9418, 0.3012],
  "final_scores":    [0.9131, 0.9070, 0.9130, 0.6232, 0.1126],
  "weights": { "accuracy": 0.60, "proof": 0.30, "latency": 0.10 },
  "consensus_mean": 1.0012,
  "consensus_std": 0.0234
}
```

---

## 📊 Market Rationale

### The Crisis of Inflation Data in the Cono Sur

Latin America's Southern Cone (Argentina, Chile, Uruguay, Brazil) has endured decades of inflation volatility, data manipulation, and institutional distrust. Argentina's INDEC scandal (2007-2015) — where the government systematically understated inflation by 2-3× — destroyed public confidence in official statistics and spawned independent alternatives like **PriceStats** and MIT's **Billion Prices Project**. In Venezuela, hyperinflation rendered official data meaningless; citizens relied on the black-market "DolarToday" rate for survival pricing.

### The Remittance Corridor Opportunity

The LatAm remittance market exceeds **$150 billion annually** (World Bank, 2024). Senders in the US, Spain, and Europe have no way to know the real purchasing power of the money they send. *"I sent $200 to my mother in Buenos Aires — but can she buy a week of groceries?"* No existing fintech or oracle answers this question with physically-verified, real-time data. OraTruth fills this gap by providing **ground-truth prices** that remittance platforms (Wise, Remitly, Mercado Pago) can integrate via API to show senders exactly what their transfer buys.

### Addressable Market

| Segment | Size | OraTruth Use Case |
|---------|------|-------------------|
| Inflation-linked bonds | $800B outstanding in LatAm | Real-time CPI alternative for traders |
| Remittance platforms | $150B annual flow | Purchasing power transparency for senders |
| Fintech consumer apps | 300M+ users (Nubank, Ualá, Mercado Pago) | Real inflation dashboards |
| Insurance & agriculture | $50B annual premiums | Price + weather models |
| Central banks & NGOs | — | Independent data verification |
| DeFi / stablecoins | Growing | LatAm CPI feeds for on-chain applications |

---

## 🎬 Demo Video

> 📹 **[Watch the Demo Video](https://youtube.com/YOUR_VIDEO_LINK_HERE)** *(Unlisted YouTube — 7 min)*

The demo showcases:
1. **Terminal simulation** (`scripts/local_demo.py`) — Full commit-reveal cycle with 5 miners: 3 honest, 1 copycat, 1 attacker. Shows how honest miners earn ~79% of TAO while attackers receive near-zero rewards.
2. **Live Dashboard** (`dashboard/demo_app.py`) — Professional dark-theme Streamlit UI with miner leaderboard, price oracle feed, epoch history charts, and commit-reveal status panel.

---

## 🚀 Quick Start

### Option A: Local Demo (No Bittensor Required)

```bash
# Install dependencies
pip install rich numpy pandas streamlit

# Run the Commit-Reveal terminal simulation
python scripts/local_demo.py

# Launch the demo dashboard (separate terminal)
streamlit run dashboard/demo_app.py --server.port 8502
```

### Option B: Full Deployment (Testnet)

```bash
# 1. Build Docker container
docker compose build && docker compose up -d

# 2. Create wallets
docker exec -it latam-oracle-node bash
btcli wallet new_coldkey --wallet.name owner
btcli wallet new_hotkey --wallet.name owner --wallet.hotkey default

# 3. Get testnet TAO & deploy
./scripts/auto_faucet.sh owner test
./scripts/deploy_testnet.sh

# 4. Open live dashboard
# http://localhost:8501
```

---

## 🖥️ Dashboard

The Streamlit dashboard provides production-grade monitoring:

| Feature | Description |
|---------|-------------|
| 📊 **Miner Leaderboard** | Stake, trust, consensus, emission — with color-gradient heatmaps |
| 🌎 **Price Oracle Feed** | Real-time consumer prices filterable by currency (MXN/ARS/CLP/BRL/COP) |
| 📈 **Epoch History** | Emission and average score charts over time |
| 🔐 **Commit-Reveal Status** | Current phase, time remaining, commits received, hash match rate |
| 💰 **Top Metrics** | Total Stake, Active Miners, Daily Emission, Average Trust |

---

## 📁 Project Structure

```
OraTruth/
├── protocol/              # Pydantic models & Synapse
│   ├── __init__.py
│   └── oracle.py          # OracleSynapse, PriceData, commit-reveal models
├── reward/                # Scoring engine
│   ├── __init__.py
│   ├── reward.py          # Gaussian consensus (60/30/10 weighted scoring)
│   └── ocr_verifier.py    # EasyOCR proof verification (EN+ES)
├── neurons/               # Bittensor neurons
│   ├── validator.py       # Async commit-reveal orchestrator
│   └── miner.py           # Price reporter (real/dummy/noisy/dead modes)
├── utils/                 # Utilities
│   ├── __init__.py
│   ├── crypto.py          # SHA256 hashing, nonce generation, verification
│   └── logger.py          # Rich console output
├── dashboard/             # Streamlit monitoring UI
│   ├── app.py             # Live metagraph dashboard (connected to blockchain)
│   └── demo_app.py        # Standalone demo dashboard (simulated data)
├── scripts/               # Automation
│   ├── local_demo.py      # Terminal commit-reveal simulation
│   ├── auto_faucet.sh     # Automated TAO faucet loop
│   ├── spawn_miners.sh    # Miner fleet deployment
│   └── deploy_testnet.sh  # Full testnet deployment
├── docs/                  # Documentation
│   ├── SUBNET_DESIGN_PROPOSAL.md  # Full technical proposal
│   ├── PITCH_DECK.md      # 10-slide business presentation
│   ├── VIDEO_SCRIPT.md    # Demo video script
│   └── TWITTER_POST.md    # Launch announcement
├── Dockerfile             # CPU-only Python 3.11
├── docker-compose.yml     # oracle-node + dashboard services
├── requirements.txt       # Dependencies
└── README.md              # ← You are here
```

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Network** | Bittensor SDK | Subnet registration, metagraph, weight setting |
| **Protocol** | Pydantic + btSynapse | Typed commit-reveal data models |
| **Consensus** | NumPy (Gaussian) | Statistical price verification |
| **Proof** | EasyOCR (EN+ES) | Optical character recognition of proof images |
| **Dashboard** | Streamlit | Real-time monitoring with dark theme |
| **CLI** | Rich | Premium console output with tables and progress bars |
| **Hashing** | hashlib (SHA256) | Commit-reveal integrity |
| **Container** | Docker | Reproducible deployment |

---

## 📄 Documentation

| Document | Description |
|----------|-------------|
| [Subnet Design Proposal](docs/SUBNET_DESIGN_PROPOSAL.md) | Full technical specification — protocol, incentives, anti-adversarial, architecture |
| [Pitch Deck](docs/PITCH_DECK.md) | 10-slide investor/judge presentation |
| [Video Script](docs/VIDEO_SCRIPT.md) | 7-minute demo video storyboard |

---

## 📜 License

MIT License — Built for the Bittensor Hackathon 2026

---

<div align="center">

*🏛️ LatAm Truth Oracle — In a region where data is power, decentralizing that data is an act of liberation.*

**[Design Proposal](docs/SUBNET_DESIGN_PROPOSAL.md)** · **[Pitch Deck](docs/PITCH_DECK.md)** · **[Demo Video](https://youtube.com/YOUR_VIDEO_LINK_HERE)**

</div>
