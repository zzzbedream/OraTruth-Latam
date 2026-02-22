"""
🏛️ LatAm Truth Oracle - Live Dashboard
Real-time Bittensor Subnet Monitoring

Run: streamlit run dashboard/app.py --server.port 8501
"""

import streamlit as st
import pandas as pd
import time
from datetime import datetime

# ============================================
# Page Configuration
# ============================================

st.set_page_config(
    page_title="LatAm Truth Oracle | Live Dashboard",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# Custom CSS - Dark Theme with Premium Look
# ============================================

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #1a1a2e 50%, #0f0f23 100%);
    }
    .hero-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem 3rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.3);
    }
    .hero-title {
        font-size: 2.5rem;
        font-weight: 800;
        color: white;
        margin: 0;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 1.1rem;
        color: rgba(255,255,255,0.85);
        margin-top: 0.5rem;
    }
    .status-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba(0,255,136,0.15);
        border: 1px solid rgba(0,255,136,0.3);
        padding: 6px 16px;
        border-radius: 20px;
        color: #00ff88;
        font-size: 0.85rem;
        font-weight: 600;
        margin-top: 1rem;
    }
    .status-dot {
        width: 8px; height: 8px;
        background: #00ff88;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.4; }
    }
    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        backdrop-filter: blur(10px);
    }
    .metric-card:hover {
        border-color: rgba(102, 126, 234, 0.5);
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.2);
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #667eea; }
    .metric-label {
        font-size: 0.85rem; color: rgba(255,255,255,0.6);
        text-transform: uppercase; letter-spacing: 0.05em; margin-top: 0.3rem;
    }
    .section-header {
        font-size: 1.3rem; font-weight: 700; color: white;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(102, 126, 234, 0.3);
    }
    .reward-card {
        border-radius: 12px; padding: 1.5rem; text-align: center;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .reward-accuracy { background: linear-gradient(135deg, rgba(0,200,83,0.15), rgba(0,200,83,0.05)); border-color: rgba(0,200,83,0.3); }
    .reward-proof { background: linear-gradient(135deg, rgba(102,126,234,0.15), rgba(102,126,234,0.05)); border-color: rgba(102,126,234,0.3); }
    .reward-latency { background: linear-gradient(135deg, rgba(255,171,0,0.15), rgba(255,171,0,0.05)); border-color: rgba(255,171,0,0.3); }
    .timeline-step {
        background: rgba(255,255,255,0.05);
        border-left: 3px solid #667eea;
        padding: 1rem 1.5rem; margin-bottom: 0.5rem;
        border-radius: 0 8px 8px 0;
    }
    .timeline-step.active { border-left-color: #00ff88; background: rgba(0,255,136,0.05); }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    [data-testid="stSidebar"] {
        background: rgba(10,10,26,0.95);
        border-right: 1px solid rgba(255,255,255,0.1);
    }
</style>
""", unsafe_allow_html=True)


# ============================================
# Data Connection (Cached — prevents RPC rate limiting)
# ============================================

@st.cache_data(ttl=60)
def load_metagraph(network: str, netuid: int):
    """Load metagraph from Bittensor. Cached 60s to prevent rate limiting."""
    try:
        import bittensor as bt
        subtensor = bt.subtensor(network=network)
        metagraph = subtensor.metagraph(netuid)
        data = {
            "UID": [uid.item() for uid in metagraph.uids],
            "Hotkey": [hk[:12] + "..." for hk in metagraph.hotkeys],
            "Stake (τ)": [s.item() for s in metagraph.S],
            "Trust": [t.item() for t in metagraph.T],
            "Consensus": [c.item() for c in metagraph.C],
            "Incentive": [i.item() for i in metagraph.I],
            "Dividends": [d.item() for d in metagraph.D],
            "Emission (ρ)": [e.item() for e in metagraph.E],
            "Active": [True] * len(metagraph.uids)
        }
        df = pd.DataFrame(data)
        return df, df["Stake (τ)"].sum(), df["Emission (ρ)"].sum(), len(df[df["Emission (ρ)"] > 0]), True
    except Exception:
        return get_demo_data(), 1250.0, 15.7, 5, False


def get_demo_data():
    """Demo data: realistic metagraph with 7 nodes (2 good, 2 noisy, 1 dead)."""
    return pd.DataFrame({
        "UID": [0, 1, 2, 3, 4, 5, 6],
        "Hotkey": ["5Grw...QY", "5FHn...ty", "5DAn...kz", "5HGj...mn", "5Cak...pq", "5Evn...rs", "5Bxm...tu"],
        "Stake (τ)": [500.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        "Trust": [1.0, 0.92, 0.88, 0.75, 0.10, 0.05, 0.0],
        "Consensus": [1.0, 0.95, 0.90, 0.70, 0.05, 0.02, 0.0],
        "Incentive": [0.0, 0.35, 0.30, 0.25, 0.08, 0.02, 0.0],
        "Dividends": [0.45, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
        "Emission (ρ)": [4.5, 3.5, 3.0, 2.5, 0.8, 0.2, 0.0],
        "Active": [True, True, True, True, True, True, False],
        "Role": ["Validator", "Miner ✅", "Miner ✅", "Miner ⚠️", "Miner ❌", "Miner ❌", "Miner 💀"]
    })


# ============================================
# Sidebar
# ============================================

with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    network = st.selectbox("Network", ["test", "finney"], index=0)
    netuid = st.number_input("Subnet UID", min_value=1, max_value=500, value=1)
    st.markdown("---")
    demo_mode = st.toggle("📺 Demo Mode", value=True)
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.markdown("---")
    st.markdown("### 📊 Reward Weights")
    st.markdown("| Component | Weight |\n|---|---|\n| 🎯 Accuracy | **60%** |\n| 📸 Proof (OCR) | **30%** |\n| ⚡ Latency | **10%** |")
    st.markdown("---")
    st.markdown(f"<div style='color:rgba(255,255,255,0.3);font-size:0.75rem;'>Last: {datetime.now().strftime('%H:%M:%S')} · Auto-refresh: 60s</div>", unsafe_allow_html=True)


# ============================================
# Main Content
# ============================================

st.markdown("""
<div class="hero-container">
    <p class="hero-title">🏛️ LatAm Truth Oracle</p>
    <p class="hero-subtitle">Verifiable Real-World Price Data on Bittensor</p>
    <div class="status-badge"><div class="status-dot"></div>Live on Testnet</div>
</div>
""", unsafe_allow_html=True)

if demo_mode:
    df, total_stake, total_emission, active_nodes = get_demo_data(), 500.0, 14.5, 5
    connected = False
else:
    df, total_stake, total_emission, active_nodes, connected = load_metagraph(network, netuid)

if not demo_mode:
    st.success(f"✅ Connected to {network} | netuid: {netuid}") if connected else st.warning("⚠️ Demo data (no connection)")

# Metrics
st.markdown('<p class="section-header">📊 Live Network Metrics</p>', unsafe_allow_html=True)
cols = st.columns(4)
for col, (val, label) in zip(cols, [
    (f"{total_stake:,.1f} τ", "Total Stake"),
    (f"{total_emission:,.1f} ρ", "Total Emission"),
    (str(active_nodes), "Active Nodes"),
    (str(len(df)), "Total Neurons"),
]):
    col.markdown(f'<div class="metric-card"><div class="metric-value">{val}</div><div class="metric-label">{label}</div></div>', unsafe_allow_html=True)

# Metagraph Table
st.markdown('<p class="section-header">🧠 Metagraph — Validators & Miners</p>', unsafe_allow_html=True)
display_df = df.sort_values("Emission (ρ)", ascending=False).reset_index(drop=True)
for c in ["Stake (τ)", "Trust", "Consensus", "Incentive", "Dividends", "Emission (ρ)"]:
    if c in display_df.columns:
        display_df[c] = display_df[c].round(4)

st.dataframe(
    display_df.style
        .background_gradient(subset=["Emission (ρ)"], cmap="Greens", vmin=0)
        .background_gradient(subset=["Trust"], cmap="Blues", vmin=0, vmax=1)
        .format({c: "{:.4f}" for c in ["Stake (τ)", "Trust", "Consensus", "Incentive", "Dividends", "Emission (ρ)"]}),
    use_container_width=True, height=320
)

# Reward Mechanism
st.markdown('<p class="section-header">🏆 Incentive Mechanism</p>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
c1.markdown('<div class="reward-card reward-accuracy"><h2 style="color:#00c853;margin:0;">🎯 60%</h2><h3 style="color:white;margin:0.5rem 0;">Accuracy</h3><p style="color:rgba(255,255,255,0.7);font-size:0.85rem;">Gaussian consensus<br>Outliers (z>2σ) = 0</p><code style="color:#00c853;">exp(-z²/2)</code></div>', unsafe_allow_html=True)
c2.markdown('<div class="reward-card reward-proof"><h2 style="color:#667eea;margin:0;">📸 30%</h2><h3 style="color:white;margin:0.5rem 0;">Proof (OCR)</h3><p style="color:rgba(255,255,255,0.7);font-size:0.85rem;">EasyOCR verification<br>of challenge hash</p><code style="color:#667eea;">PASS=1.0 | FAIL=0.0</code></div>', unsafe_allow_html=True)
c3.markdown('<div class="reward-card reward-latency"><h2 style="color:#ffab00;margin:0;">⚡ 10%</h2><h3 style="color:white;margin:0.5rem 0;">Latency</h3><p style="color:rgba(255,255,255,0.7);font-size:0.85rem;">Exponential decay<br>rewards speed</p><code style="color:#ffab00;">exp(-t/10)</code></div>', unsafe_allow_html=True)

# Commit-Reveal Timeline
st.markdown('<p class="section-header">🔐 Commit-Reveal Protocol</p>', unsafe_allow_html=True)
c1, c2 = st.columns([2, 1])
with c1:
    for step, active in [
        ("Phase 1: Challenge — Validator generates unique hash → sends to all miners", True),
        ("Phase 2: Commit — Miners submit SHA256(response) blindly", True),
        ("⏳ 60s Timeout — Anti-gaming window prevents front-running", False),
        ("Phase 3: Reveal — Miners reveal full data, validator verifies hash", True),
        ("Phase 4: Score & Weight — Reward function → weights set on-chain", True),
    ]:
        cls = "timeline-step active" if active else "timeline-step"
        st.markdown(f'<div class="{cls}"><span style="color:{"#00ff88" if active else "#667eea"};font-weight:bold;">{step.split("—")[0]}</span><br><span style="color:rgba(255,255,255,0.7);">{step.split("—")[1] if "—" in step else ""}</span></div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="metric-card"><h3 style="color:white;margin:0 0 0.5rem 0;">🛡️ Anti-Gaming</h3><p style="color:rgba(255,255,255,0.7);font-size:0.85rem;text-align:left;"><strong style="color:#00ff88;">✓</strong> Front-running prevention<br><strong style="color:#00ff88;">✓</strong> Sybil detection<br><strong style="color:#00ff88;">✓</strong> Replay protection<br><strong style="color:#00ff88;">✓</strong> Physical proof required<br><strong style="color:#00ff88;">✓</strong> Statistical outlier removal</p></div>', unsafe_allow_html=True)

# Emission Chart
st.markdown('<p class="section-header">📈 Emission Distribution</p>', unsafe_allow_html=True)
chart_df = df[["UID", "Emission (ρ)"]].copy()
chart_df = chart_df[chart_df["Emission (ρ)"] > 0].sort_values("Emission (ρ)", ascending=True)
chart_df["UID"] = chart_df["UID"].astype(str).apply(lambda x: f"UID {x}")
if len(chart_df) > 0:
    st.bar_chart(chart_df.set_index("UID"), horizontal=True, color="#667eea")
else:
    st.info("No emission data yet.")

# Footer
st.markdown('<div style="text-align:center;padding:2rem;color:rgba(255,255,255,0.3);font-size:0.8rem;margin-top:3rem;">Built with ❤️ for the Bittensor Hackathon 2026<br>LatAm Truth Oracle — Verifiable Price Data for Latin America</div>', unsafe_allow_html=True)
