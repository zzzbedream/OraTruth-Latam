# 🎬 LatAm Truth Oracle — Explanation Video Script

## Duration: 7-8 minutes
## Format: Screen recording + voiceover (or face-to-camera + screen share)

---

## SCENE 1: HOOK (0:00 - 0:30)

**Visual**: Dark screen → animated text appears

**Script**:
> *"Imagine you're sending $100 to your family in Argentina. You check the exchange rate — but do you know what that money can actually buy? A loaf of bread? How much does bread really cost in Buenos Aires today? Not last month's government report — TODAY."*

> *"The truth is: nobody knows. And that's a problem for 700 million Latin Americans."*

**Visual**: Transition to title card: "LatAm Truth Oracle — Verifiable Price Data on Bittensor"

---

## SCENE 2: THE PROBLEM (0:30 - 1:30)

**Visual**: Screen share showing news article about INDEC scandal

**Script**:
> *"Latin America has a data trust crisis. Argentina's government famously manipulated inflation statistics for 8 years — understating real inflation by 2-3x. Venezuela's official exchange rate diverged a thousand times from reality. Even in Chile and Brazil, where stats are more reliable, data is monthly, centralized, and covers limited geographies."*

> *"Existing solutions don't work here. Government stats are slow and potentially biased. Web scraping only captures online prices — but most of LatAm's economy is physical markets. And crypto oracles like Chainlink only handle financial assets, not the price of bread."*

> *"We asked: what if you could verify the real price of goods on the ground, in real-time, without trusting any single authority?"*

---

## SCENE 3: THE SOLUTION (1:30 - 3:00)

**Visual**: Screen share of architecture diagram + code walkthrough

**Script**:
> *"LatAm Truth Oracle is a Bittensor subnet that creates a decentralized network of human price reporters. Miners physically go to local markets and report what they see."*

> *"But here's the innovation — we don't just trust them. Every round uses a cryptographic commit-reveal protocol:"*

**Visual**: Animate the commit-reveal flow:

> *"Step 1: The validator generates a unique challenge hash and sends it to all miners."*

> *"Step 2: Each miner observes prices, then submits a SHA256 hash of their data — a cryptographic commitment. They can't see anyone else's answer."*

> *"Step 3: A 60-second anti-gaming timeout. No communication allowed. This prevents last-second price adjustments."*

> *"Step 4: Miners reveal their full data plus a photograph proving they were physically present. The photo must contain the challenge hash — verified by OCR."*

> *"Step 5: The validator checks three things: Does the hash match? Does the OCR find the challenge string? And is the price close to the group consensus?"*

---

## SCENE 4: THE REWARD MECHANISM (3:00 - 4:30)

**Visual**: Screen share of the reward function code + table

**Script**:
> *"Scoring uses a three-component weighted function:"*

> *"60% is Accuracy — we compute a Gaussian consensus across all miners. Prices close to the mean get high scores. Outliers beyond two standard deviations get zero. This is a pure mathematical truth-finding mechanism."*

> *"30% is Proof — did the miner actually photograph the challenge hash? We run EasyOCR with English and Spanish models. Pass or fail, 1 or 0."*

> *"10% is Latency — faster responses earn a small bonus via exponential decay."*

> *"The result? Honest miners who physically observe, prove their presence, and respond quickly earn the most TAO. Bad actors — colluders, fabricators, copycats — are mathematically eliminated."*

**Visual**: Show the Rich console output with the reward breakdown table

---

## SCENE 5: ANTI-GAMING DEEP DIVE (4:30 - 5:30)

**Visual**: Table of attack vectors and defenses

**Script**:
> *"Let me walk through how we handle every major attack vector:"*

> *"Collusion — miners can't see each other's answers because of the commit phase. Even if they collude offline, the 60-second timeout between commit and reveal prevents last-second coordination."*

> *"Fabrication — the OCR proof requirement means you need a physical photograph with the challenge hash. Can you fake it? Maybe once, but each round has a unique hash, and EasyOCR checks for exact character matches."*

> *"Front-running — completely prevented by the commit-reveal protocol. You hash your answer before seeing anyone else's."*

> *"Sybil attacks — Bittensor's registration costs plus our Gaussian consensus make it expensive and statistically useless to flood the network with fake identities."*

---

## SCENE 6: LIVE DEMO (5:30 - 7:00)

**Visual**: Split screen — Terminal (left) + Streamlit Dashboard (right)

**Script**:
> *"Now let me show you the system in action. On the left, I'm running our terminal simulation — scripts/local_demo.py — which executes a full commit-reveal cycle with five miners."*

> *"Three are honest miners from Mexico, Argentina, and Chile, reporting real market prices. One is a Copycat attempting front-running. And one is an Attacker trying to manipulate prices."*

**Visual**: Point to the terminal output showing commit hashes being collected

> *"Watch the commit phase — each miner submits a SHA256 hash of their price data. No one can see anyone else's answer. Now the 60-second timeout begins..."*

**Visual**: Point to the reveal table

> *"In the reveal phase, our validation logic immediately catches two things: the Copycat has NO valid proof — their OCR check failed. And the Attacker's prices are 5-10x the consensus — way beyond 2 standard deviations."*

> *"As you can see in the final scoring table, our logic detected the front-running attempt and reduced the Copycat's score automatically. The Attacker receives near-zero reward. Meanwhile, honest miners share 79% of the epoch's TAO emission."*

**Visual**: Switch to Streamlit dashboard (dashboard/demo_app.py on port 8502)

> *"On the right, our Streamlit dashboard acts as a Bloomberg Terminal for Latin America's real economy. Here's the miner leaderboard with stake, trust, and emission heatmaps. The Price Oracle Feed shows real-time consumer prices across five currencies — filterable by country. And these Epoch History charts would allow any fintech to consume this data in real-time via API."*

> *"This dashboard is fully functional today — not a mockup. It's production-ready for Round II testnet deployment."*
---

## SCENE 7: WHY BITTENSOR + CLOSING (7:00 - 7:45)

**Visual**: Comparison table + closing slide

**Script**:
> *"Why build this on Bittensor? Because no other platform combines decentralized incentives, built-in Sybil resistance, and economic alignment this well."*

> *"TAO emission naturally incentivizes geographic coverage. If you're the only miner in Bogotá, you face zero competition — all the emission is yours. This fills data gaps organically."*

> *"Our market opportunity is real. $150 billion in annual remittances to LatAm, 300 million fintech users, and zero existing oracles serving consumer price data."*

> *"We've built the protocol, the neurons, the dashboard, and the math. Now we need the network."*

> *"LatAm Truth Oracle — because in a region where data is power, decentralizing that data is an act of liberation."*

> *"Thank you."*

---

## RECORDING TIPS

1. **Software**: OBS Studio (free) or Loom (easy)
2. **Audio**: Use a headset microphone, record in a quiet room
3. **Screen**: 1920x1080, dark theme IDE + dashboard
4. **Pacing**: Speak slowly and clearly, ~120 words/minute
5. **Split Screen Layout**:
   - **Left half**: Terminal running `python scripts/local_demo.py`
   - **Right half**: Browser showing `streamlit run dashboard/demo_app.py --server.port 8502`
6. **Key moments to emphasize**:
   - When the Copycat is detected: *"our validation logic detected the front-running attempt and reduced their score to zero automatically"*
   - When the Attacker is scored: *"prices deviate >5σ from consensus — flagged as manipulation"*
   - The final reward table: *"honest miners earn ~79% of TAO, dishonest miners earn near-zero"*
7. **Code to briefly show**: Open `protocol/oracle.py` (Pydantic models) or `reward/reward.py` (60/30/10 scoring with numpy). Judges love seeing well-implemented Pydantic + NumPy.
8. **Dashboard talking points**: Call it *"our Bloomberg Terminal for LatAm's real economy"*. Mention the Price Oracle Feed allows any fintech to consume data in real-time.
9. **Export**: MP4, 1080p, upload to YouTube (unlisted) and paste link in README + submission form
