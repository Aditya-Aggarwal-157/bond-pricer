"""
Bond & Fixed Income Pricing App
================================
Main landing page and Streamlit configuration.
"""

import streamlit as st

st.set_page_config(
    page_title="Bond Pricer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 50%, #06B6D4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3.2rem;
        font-weight: 700;
        margin-bottom: 0;
        letter-spacing: -1px;
    }

    .sub-header {
        color: #8B8FA3;
        font-size: 1.15rem;
        font-weight: 300;
        margin-top: -10px;
        margin-bottom: 2rem;
    }

    .feature-card {
        background: linear-gradient(145deg, #1A1D23 0%, #22252C 100%);
        border: 1px solid #2A2D35;
        border-radius: 16px;
        padding: 28px 24px;
        margin-bottom: 16px;
        transition: all 0.3s ease;
        min-height: 200px;
    }

    .feature-card:hover {
        border-color: #6C63FF;
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(108, 99, 255, 0.15);
    }

    .feature-icon {
        font-size: 2.2rem;
        margin-bottom: 12px;
    }

    .feature-title {
        color: #FAFAFA;
        font-size: 1.15rem;
        font-weight: 600;
        margin-bottom: 8px;
    }

    .feature-desc {
        color: #8B8FA3;
        font-size: 0.9rem;
        line-height: 1.5;
    }

    .stat-container {
        display: flex;
        gap: 24px;
        margin: 2rem 0;
    }

    .stat-box {
        background: linear-gradient(145deg, #1A1D23 0%, #22252C 100%);
        border: 1px solid #2A2D35;
        border-radius: 12px;
        padding: 20px 24px;
        flex: 1;
        text-align: center;
    }

    .stat-value {
        font-size: 2rem;
        font-weight: 700;
        background: linear-gradient(135deg, #6C63FF, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .stat-label {
        color: #8B8FA3;
        font-size: 0.85rem;
        margin-top: 4px;
    }

    .divider {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #2A2D35, transparent);
        margin: 2rem 0;
    }

    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background: #12151A;
        border-right: 1px solid #1E2028;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #1A1D23 0%, #22252C 100%);
        border: 1px solid #2A2D35;
        border-radius: 12px;
        padding: 16px;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ──────────────────────────────────────────────────────────────
st.markdown('<h1 class="main-header">Bond Pricer</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Professional fixed income analytics & pricing engine</p>', unsafe_allow_html=True)

# ── Stats Row ───────────────────────────────────────────────────────────
st.markdown("""
<div class="stat-container">
    <div class="stat-box">
        <div class="stat-value">6</div>
        <div class="stat-label">Analytics Modules</div>
    </div>
    <div class="stat-box">
        <div class="stat-value">4</div>
        <div class="stat-label">Day Count Conventions</div>
    </div>
    <div class="stat-box">
        <div class="stat-value">±300</div>
        <div class="stat-label">BPS Scenario Range</div>
    </div>
    <div class="stat-box">
        <div class="stat-value">∞</div>
        <div class="stat-label">Custom Configurations</div>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ── Feature Cards ───────────────────────────────────────────────────────
st.markdown("### 🗂️ Modules")

features = [
    ("💰", "Bond Pricing", "Price coupon & zero-coupon bonds with full cash flow visualization. Supports multiple payment frequencies."),
    ("📊", "Yield to Maturity", "Solve for YTM from market price using numerical methods. View the full price-yield relationship curve."),
    ("⏱️", "Duration & Convexity", "Macaulay duration, modified duration, convexity, and DV01. Visualize price sensitivity to rate changes."),
    ("📈", "Yield Curve", "Build, interpolate, and analyze yield curves. Bootstrap spot rates and compute forward rates."),
    ("🏦", "Accrued Interest", "Clean & dirty price calculator with 30/360, ACT/ACT, ACT/360, ACT/365 day count conventions."),
    ("🔬", "Scenario Analysis", "Stress-test bonds with parallel yield shifts. Heatmap visualization across yield × maturity dimensions."),
]

cols = st.columns(3)
for idx, (icon, title, desc) in enumerate(features):
    with cols[idx % 3]:
        st.markdown(f"""
        <div class="feature-card">
            <div class="feature-icon">{icon}</div>
            <div class="feature-title">{title}</div>
            <div class="feature-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ── Footer ──────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align: center; color: #555; font-size: 0.85rem; padding: 1rem 0;">
    👈 Select a module from the sidebar to get started
</div>
""", unsafe_allow_html=True)
