"""
Yield to Maturity Calculator
-----------------------------
Solve for YTM from market price with price-yield curve visualization.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.bond_math import yield_to_maturity, price_bond

st.set_page_config(page_title="YTM Calculator | Bond Pricer", page_icon="📊", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }
    .page-title {
        background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        font-size: 2.2rem; font-weight: 700; margin-bottom: 0.5rem;
    }
    .result-card {
        background: linear-gradient(145deg, #1A1D23, #22252C);
        border: 1px solid #2A2D35; border-radius: 14px;
        padding: 24px; text-align: center; margin: 8px 0;
    }
    .result-value {
        font-size: clamp(1rem, 2.5vw, 1.5rem); font-weight: 700;
        background: linear-gradient(135deg, #6C63FF, #06B6D4);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .result-label { color: #8B8FA3; font-size: 0.8rem; margin-top: 4px; white-space: nowrap; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="page-title">📊 Yield to Maturity</h1>', unsafe_allow_html=True)
st.markdown("*Solve for the yield that equates the present value of cash flows to the market price.*")

col_in, col_out = st.columns([1, 1.5], gap="large")

with col_in:
    st.markdown("#### Bond Details")
    face = st.number_input("Face Value ($)", value=1000.0, min_value=1.0, step=100.0, key="ytm_face")
    coupon_rate = st.number_input("Annual Coupon Rate (%)", value=5.0, min_value=0.0, max_value=50.0, step=0.25, key="ytm_coupon") / 100
    market_price = st.number_input("Market Price ($)", value=950.0, min_value=1.0, step=1.0, key="ytm_price")
    maturity_years = st.number_input("Maturity (years)", value=10, min_value=1, max_value=100, step=1, key="ytm_mat")
    freq = st.selectbox("Payment Frequency", options=[1, 2, 4, 12], index=1,
                        format_func=lambda x: {1: "Annual", 2: "Semi-Annual", 4: "Quarterly", 12: "Monthly"}[x],
                        key="ytm_freq")

periods = maturity_years * freq

try:
    ytm = yield_to_maturity(market_price, face, coupon_rate, periods, freq)
    ytm_valid = True
except Exception:
    ytm = 0.0
    ytm_valid = False

with col_out:
    st.markdown("#### Results")

    if ytm_valid:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"""<div class="result-card">
                <div class="result-value">{ytm * 100:.4f}%</div>
                <div class="result-label">Yield to Maturity</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            current_yield = (face * coupon_rate) / market_price * 100
            st.markdown(f"""<div class="result-card">
                <div class="result-value">{current_yield:.4f}%</div>
                <div class="result-label">Current Yield</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            spread = (ytm - coupon_rate) * 10000
            st.markdown(f"""<div class="result-card">
                <div class="result-value">{spread:+.0f} bps</div>
                <div class="result-label">Spread vs Coupon</div>
            </div>""", unsafe_allow_html=True)

        # Price-Yield Curve
        st.markdown("#### Price-Yield Relationship")
        ytm_range = np.linspace(max(0.001, ytm - 0.04), ytm + 0.04, 300)
        prices = [price_bond(face, coupon_rate, y, periods, freq) for y in ytm_range]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=ytm_range * 100, y=prices, mode="lines",
            line=dict(color="#6C63FF", width=3),
            name="Price-Yield Curve",
            fill="tozeroy", fillcolor="rgba(108, 99, 255, 0.08)",
        ))
        # Mark the solved YTM point
        fig.add_trace(go.Scatter(
            x=[ytm * 100], y=[market_price], mode="markers",
            marker=dict(size=14, color="#FF6B6B", symbol="diamond",
                        line=dict(width=2, color="#FAFAFA")),
            name=f"YTM = {ytm*100:.4f}%",
        ))
        # Par value line
        fig.add_hline(y=face, line_dash="dash", line_color="#06B6D4",
                      annotation_text=f"Par: ${face:,.0f}")
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8B8FA3", family="Inter"),
            xaxis=dict(title="Yield (%)", gridcolor="#1E2028"),
            yaxis=dict(title="Price ($)", gridcolor="#1E2028"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=40, b=20), height=420,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.error("⚠️ Could not solve for YTM. Check that inputs are valid and price is achievable.")

    # Interpretation
    if ytm_valid:
        with st.expander("📖 Interpretation", expanded=False):
            if market_price < face:
                st.info(f"The bond is trading at a **discount** (${market_price:,.2f} < ${face:,.2f}), "
                        f"so the YTM ({ytm*100:.4f}%) is **higher** than the coupon rate ({coupon_rate*100:.2f}%).")
            elif market_price > face:
                st.info(f"The bond is trading at a **premium** (${market_price:,.2f} > ${face:,.2f}), "
                        f"so the YTM ({ytm*100:.4f}%) is **lower** than the coupon rate ({coupon_rate*100:.2f}%).")
            else:
                st.info("The bond is trading **at par**, so the YTM equals the coupon rate.")
