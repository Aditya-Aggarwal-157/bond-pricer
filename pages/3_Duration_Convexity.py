"""
Duration & Convexity Analysis
------------------------------
Macaulay, modified duration, convexity, DV01, and price sensitivity charts.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.bond_math import (
    price_bond, macaulay_duration, modified_duration, convexity, dv01,
    price_sensitivity_table,
)

st.set_page_config(page_title="Duration & Convexity | Bond Pricer", page_icon="⏱️", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }
    .page-title {
        background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        font-size: 2.2rem; font-weight: 700; margin-bottom: 0.5rem;
    }
    .metric-grid {
        display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 12px; margin: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(145deg, #1A1D23, #22252C);
        border: 1px solid #2A2D35; border-radius: 14px;
        padding: 20px; text-align: center;
    }
    .metric-val {
        font-size: clamp(0.9rem, 2vw, 1.4rem); font-weight: 700;
        background: linear-gradient(135deg, #6C63FF, #06B6D4);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .metric-lbl { color: #8B8FA3; font-size: 0.75rem; margin-top: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="page-title">⏱️ Duration & Convexity</h1>', unsafe_allow_html=True)
st.markdown("*Measure interest rate sensitivity and price curvature.*")

col_in, col_out = st.columns([1, 2], gap="large")

with col_in:
    st.markdown("#### Bond Parameters")
    face = st.number_input("Face Value ($)", value=1000.0, min_value=1.0, step=100.0, key="dc_face")
    coupon_rate = st.number_input("Annual Coupon Rate (%)", value=5.0, min_value=0.0, max_value=50.0, step=0.25, key="dc_coupon") / 100
    ytm = st.number_input("Yield to Maturity (%)", value=4.0, min_value=0.01, max_value=50.0, step=0.25, key="dc_ytm") / 100
    maturity_years = st.number_input("Maturity (years)", value=10, min_value=1, max_value=100, step=1, key="dc_mat")
    freq = st.selectbox("Payment Frequency", options=[1, 2, 4], index=1,
                        format_func=lambda x: {1: "Annual", 2: "Semi-Annual", 4: "Quarterly"}[x],
                        key="dc_freq")

periods = maturity_years * freq
bp = price_bond(face, coupon_rate, ytm, periods, freq)
mac_dur = macaulay_duration(face, coupon_rate, ytm, periods, freq)
mod_dur = modified_duration(face, coupon_rate, ytm, periods, freq)
conv = convexity(face, coupon_rate, ytm, periods, freq)
dv = dv01(face, coupon_rate, ytm, periods, freq)

with col_out:
    st.markdown("#### Risk Metrics")
    st.markdown(f"""
    <div class="metric-grid">
        <div class="metric-card"><div class="metric-val">${bp:,.2f}</div><div class="metric-lbl">Bond Price</div></div>
        <div class="metric-card"><div class="metric-val">{mac_dur:.4f}</div><div class="metric-lbl">Macaulay Duration (yrs)</div></div>
        <div class="metric-card"><div class="metric-val">{mod_dur:.4f}</div><div class="metric-lbl">Modified Duration</div></div>
        <div class="metric-card"><div class="metric-val">{conv:.4f}</div><div class="metric-lbl">Convexity</div></div>
        <div class="metric-card"><div class="metric-val">${dv:.4f}</div><div class="metric-lbl">DV01 (per $1000)</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Price Sensitivity Chart ─────────────────────────────────────
    st.markdown("#### Price Sensitivity to Yield Changes")

    shifts_bps = np.arange(-300, 301, 10)
    actual_prices = []
    duration_approx = []
    dur_conv_approx = []

    for s in shifts_bps:
        dy = s / 10000
        actual_prices.append(price_bond(face, coupon_rate, ytm + dy, periods, freq))
        # Duration-only approximation
        duration_approx.append(bp * (1 - mod_dur * dy))
        # Duration + convexity approximation
        dur_conv_approx.append(bp * (1 - mod_dur * dy + 0.5 * conv * dy**2))

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=shifts_bps, y=actual_prices, mode="lines",
        line=dict(color="#6C63FF", width=3), name="Actual Price",
    ))
    fig.add_trace(go.Scatter(
        x=shifts_bps, y=duration_approx, mode="lines",
        line=dict(color="#FF6B6B", width=2, dash="dash"), name="Duration Approx",
    ))
    fig.add_trace(go.Scatter(
        x=shifts_bps, y=dur_conv_approx, mode="lines",
        line=dict(color="#06B6D4", width=2, dash="dot"), name="Duration + Convexity",
    ))
    fig.add_vline(x=0, line_dash="dash", line_color="#3A3D45", line_width=1)
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8B8FA3", family="Inter"),
        xaxis=dict(title="Yield Shift (bps)", gridcolor="#1E2028"),
        yaxis=dict(title="Price ($)", gridcolor="#1E2028"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=40, b=20), height=420,
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Sensitivity Table ───────────────────────────────────────────────
st.markdown("#### Sensitivity Table")
sens_data = price_sensitivity_table(face, coupon_rate, ytm, periods, freq, shift_range_bps=300, step_bps=50)
df = pd.DataFrame(sens_data)
df.columns = ["Shift (bps)", "New Yield (%)", "Price ($)", "Change (%)"]

# Display sensitivity table
st.dataframe(df, use_container_width=True, height=400)
