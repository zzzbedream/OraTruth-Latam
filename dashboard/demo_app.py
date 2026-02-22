"""
🏛️ LatAm Truth Oracle — Demo Dashboard
Standalone Streamlit dashboard for hackathon video demonstration.
No Bittensor dependency required — uses simulated realistic data.

Run: streamlit run dashboard/demo_app.py --server.port 8502
"""

import streamlit as st
import pandas as pd
import numpy as np
import time
from datetime import datetime, timedelta
import random
import hashlib

# ══════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="LatAm Truth Oracle | Subnet Dashboard",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ══════════════════════════════════════════════════════════════
# DARK THEME CSS
# ══════════════════════════════════════════════════════════════

st.markdown("""
<style>
    /* Global dark background */
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #1a1a2e 50%, #0f0f23 100%);
        color: #e0e0e0;
    }
    
    /* Hero banner */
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
    
    /* Status badge */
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
    
    /* Metric cards */
    .metric-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        border-color: rgba(102, 126, 234, 0.5);
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.2);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #667eea;
    }
    .metric-label {
        font-size: 0.85rem;
        color: rgba(255,255,255,0.6);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 0.3rem;
    }
    
    /* Section headers */
    .section-header {
        font-size: 1.3rem;
        font-weight: 700;
        color: white;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(102, 126, 234, 0.3);
    }
    
    /* Table styling */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(10, 10, 26, 0.95);
        border-right: 1px solid rgba(255,255,255,0.1);
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Cards for price data */
    .price-card {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 0.5rem;
    }
    .price-card h4 {
        color: #667eea;
        margin: 0 0 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# DATA GENERATION (Simulated but realistic)
# ══════════════════════════════════════════════════════════════

@st.cache_data(ttl=300)
def generate_miner_data(n_miners: int = 10) -> pd.DataFrame:
    """Generate realistic miner data for the dashboard."""
    random.seed(42)
    np.random.seed(42)

    names = [
        "Oracle_MX_01", "Oracle_AR_02", "Oracle_CL_03", "Oracle_BR_04",
        "Oracle_CO_05", "Oracle_PE_06", "Oracle_MX_07", "Oracle_AR_08",
        "Oracle_CL_09", "Oracle_BR_10",
    ]
    regions = [
        "México 🇲🇽", "Argentina 🇦🇷", "Chile 🇨🇱", "Brasil 🇧🇷",
        "Colombia 🇨🇴", "Perú 🇵🇪", "México 🇲🇽", "Argentina 🇦🇷",
        "Chile 🇨🇱", "Brasil 🇧🇷",
    ]
    
    data = {
        "UID": list(range(n_miners)),
        "Miner": names[:n_miners],
        "Region": regions[:n_miners],
        "Hotkey": [hashlib.sha256(f"miner-{i}".encode()).hexdigest()[:16] + "..." for i in range(n_miners)],
        "Stake (τ)": sorted(np.random.exponential(5000, n_miners).round(2).tolist(), reverse=True),
        "Trust": np.clip(np.random.beta(8, 2, n_miners), 0.4, 1.0).round(4).tolist(),
        "Consensus": np.clip(np.random.beta(7, 2, n_miners), 0.3, 1.0).round(4).tolist(),
        "Incentive": np.clip(np.random.beta(6, 3, n_miners), 0.1, 1.0).round(4).tolist(),
        "Emission (τ/day)": sorted(np.random.exponential(0.8, n_miners).round(4).tolist(), reverse=True),
        "Updated": [(datetime.now() - timedelta(minutes=random.randint(1, 30))).strftime("%H:%M:%S") for _ in range(n_miners)],
    }
    
    # Make emission correlate with trust
    for i in range(n_miners):
        data["Emission (τ/day)"][i] = round(data["Trust"][i] * data["Incentive"][i] * random.uniform(1.5, 3.5), 4)
    
    return pd.DataFrame(data)


@st.cache_data(ttl=300)
def generate_price_feed() -> pd.DataFrame:
    """Generate simulated price feed data."""
    products = ["Bread 🍞", "Milk 🥛", "Rice 🍚", "Eggs 🥚", "Sugar 🍬"]
    currencies = ["MXN", "ARS", "CLP", "BRL", "COP"]
    base_prices = {
        "Bread 🍞": {"MXN": 35, "ARS": 1200, "CLP": 1500, "BRL": 8, "COP": 5000},
        "Milk 🥛":  {"MXN": 28, "ARS": 950, "CLP": 1200, "BRL": 6, "COP": 4200},
        "Rice 🍚":  {"MXN": 22, "ARS": 800, "CLP": 1000, "BRL": 5, "COP": 3800},
        "Eggs 🥚":  {"MXN": 45, "ARS": 1500, "CLP": 2800, "BRL": 12, "COP": 8000},
        "Sugar 🍬": {"MXN": 30, "ARS": 700, "CLP": 900, "BRL": 4, "COP": 3200},
    }
    
    rows = []
    for product in products:
        for currency in currencies:
            base = base_prices[product][currency]
            price = round(base * random.uniform(0.95, 1.05), 2)
            change = round(random.uniform(-3.0, 5.0), 2)
            rows.append({
                "Product": product,
                "Currency": currency,
                "Price": price,
                "Change (%)": change,
                "Reporters": random.randint(3, 8),
                "Confidence": round(random.uniform(0.85, 0.99), 2),
            })
    
    return pd.DataFrame(rows)


@st.cache_data(ttl=300)
def generate_epoch_history(n_epochs: int = 20) -> pd.DataFrame:
    """Generate fake epoch history."""
    epochs = []
    base_emission = 0.8
    for i in range(n_epochs):
        epochs.append({
            "Epoch": n_epochs - i,
            "Timestamp": (datetime.now() - timedelta(hours=i * 2)).strftime("%Y-%m-%d %H:%M"),
            "Total Emission (τ)": round(base_emission + random.uniform(-0.2, 0.3), 4),
            "Active Miners": random.randint(7, 10),
            "Avg Score": round(random.uniform(0.72, 0.95), 4),
            "Challenges": random.randint(5, 15),
        })
    return pd.DataFrame(epochs)


# ══════════════════════════════════════════════════════════════
# RENDER DASHBOARD
# ══════════════════════════════════════════════════════════════

# ── HERO BANNER ──
st.markdown("""
<div class="hero-container">
    <div class="hero-title">🏛️ LatAm Truth Oracle</div>
    <div class="hero-subtitle">Decentralized Price Intelligence for Latin America — Powered by Bittensor</div>
    <div class="status-badge">
        <div class="status-dot"></div>
        SUBNET ACTIVE · NETUID 247
    </div>
</div>
""", unsafe_allow_html=True)

# ── LOAD DATA ──
df_miners = generate_miner_data()
df_prices = generate_price_feed()
df_epochs = generate_epoch_history()

# ── TOP METRICS ──
total_stake = df_miners["Stake (τ)"].sum()
total_emission = df_miners["Emission (τ/day)"].sum()
avg_trust = df_miners["Trust"].mean()
active_miners = len(df_miners)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("🔒 Total Stake", f"{total_stake:,.0f} τ", delta="+1,240 τ")
with col2:
    st.metric("⛏️ Active Miners", f"{active_miners}", delta="+2")
with col3:
    st.metric("💰 Daily Emission", f"{total_emission:.2f} τ", delta=f"+0.34 τ")
with col4:
    st.metric("🤝 Avg Trust", f"{avg_trust:.2%}", delta="+1.2%")
with col5:
    st.metric("🌎 Countries", "5", delta=None)

st.markdown("---")

# ── MINER LEADERBOARD ──
st.markdown('<div class="section-header">⛏️ Miner Leaderboard</div>', unsafe_allow_html=True)

# Style the dataframe
styled_df = df_miners[["UID", "Miner", "Region", "Stake (τ)", "Trust", "Consensus", "Incentive", "Emission (τ/day)", "Updated"]].style.background_gradient(
    subset=["Emission (τ/day)"], cmap="Greens"
).background_gradient(
    subset=["Trust"], cmap="Blues"
).background_gradient(
    subset=["Stake (τ)"], cmap="Purples"
).format({
    "Stake (τ)": "{:,.2f}",
    "Trust": "{:.4f}",
    "Consensus": "{:.4f}",
    "Incentive": "{:.4f}",
    "Emission (τ/day)": "{:.4f}",
})

st.dataframe(styled_df, use_container_width=True, height=420)

st.markdown("---")

# ── PRICE ORACLE FEED & EPOCH HISTORY ──
left_col, right_col = st.columns([3, 2])

with left_col:
    st.markdown('<div class="section-header">📊 Live Price Oracle Feed</div>', unsafe_allow_html=True)
    
    # Currency filter
    selected_currency = st.selectbox("Filter by Currency", ["All", "MXN", "ARS", "CLP", "BRL", "COP"], index=0)
    
    if selected_currency != "All":
        filtered_prices = df_prices[df_prices["Currency"] == selected_currency]
    else:
        filtered_prices = df_prices
    
    price_styled = filtered_prices.style.map(
        lambda v: "color: #00ff88;" if isinstance(v, float) and v > 0 else ("color: #ff4444;" if isinstance(v, float) and v < 0 else ""),
        subset=["Change (%)"]
    ).background_gradient(
        subset=["Confidence"], cmap="Greens"
    ).format({
        "Price": "{:,.2f}",
        "Change (%)": "{:+.2f}%",
        "Confidence": "{:.2%}",
    })
    
    st.dataframe(price_styled, use_container_width=True, height=350)

with right_col:
    st.markdown('<div class="section-header">📈 Epoch History</div>', unsafe_allow_html=True)
    
    # Chart: Emission over epochs
    chart_data = df_epochs[["Epoch", "Total Emission (τ)"]].set_index("Epoch").sort_index()
    st.line_chart(chart_data, color="#667eea")
    
    # Chart: Avg Score over epochs
    score_data = df_epochs[["Epoch", "Avg Score"]].set_index("Epoch").sort_index()
    st.area_chart(score_data, color="#00ff88")

st.markdown("---")

# ── COMMIT-REVEAL STATUS ──
st.markdown('<div class="section-header">🔐 Commit-Reveal Cycle Status</div>', unsafe_allow_html=True)

cr_col1, cr_col2, cr_col3, cr_col4 = st.columns(4)

with cr_col1:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">🔒</div>
        <div class="metric-label">Current Phase</div>
        <div style="color: #00ff88; font-weight: 700; font-size: 1.2rem; margin-top: 0.5rem;">REVEAL</div>
    </div>
    """, unsafe_allow_html=True)

with cr_col2:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">47s</div>
        <div class="metric-label">Time Remaining</div>
    </div>
    """, unsafe_allow_html=True)

with cr_col3:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">8/10</div>
        <div class="metric-label">Commits Received</div>
    </div>
    """, unsafe_allow_html=True)

with cr_col4:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-value">99.2%</div>
        <div class="metric-label">Hash Match Rate</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ── FOOTER ──
st.markdown("""
<div style="text-align: center; padding: 2rem 0; color: rgba(255,255,255,0.3); font-size: 0.85rem;">
    🏛️ LatAm Truth Oracle · Bittensor Subnet · Built for the TAO Ecosystem<br/>
    <span style="color: rgba(255,255,255,0.15);">Dashboard v1.0 · Hackathon Demo Mode</span>
</div>
""", unsafe_allow_html=True)
