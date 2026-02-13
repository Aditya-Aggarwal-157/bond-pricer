"""
Scenario Analysis
-----------------
Stress-test bonds with parallel yield shifts, heatmaps, and portfolio P&L.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import pandas as pd
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.bond_math import price_bond, modified_duration, convexity

st.set_page_config(page_title="Scenario Analysis | Bond Pricer", page_icon="🔬", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }
    .page-title {
        background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        font-size: 2.2rem; font-weight: 700; margin-bottom: 0.5rem;
    }
    .scenario-card {
        background: linear-gradient(145deg, #1A1D23, #22252C);
        border: 1px solid #2A2D35; border-radius: 14px;
        padding: 20px; text-align: center; margin: 8px 0;
    }
    .scenario-val {
        font-size: clamp(0.85rem, 2vw, 1.2rem); font-weight: 700;
        background: linear-gradient(135deg, #6C63FF, #06B6D4);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .scenario-lbl { color: #8B8FA3; font-size: 0.75rem; margin-top: 4px; white-space: nowrap; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="page-title">🔬 Scenario Analysis</h1>', unsafe_allow_html=True)
st.markdown("*Stress-test bonds across yield and maturity dimensions.*")

tab1, tab2 = st.tabs(["📊 Single Bond Stress Test", "🗺️ Yield × Maturity Heatmap"])

# ══════════════════════════════════════════════════════════════════════
# TAB 1: Single Bond Stress Test
# ══════════════════════════════════════════════════════════════════════
with tab1:
    col_in, col_out = st.columns([1, 2], gap="large")

    with col_in:
        st.markdown("#### Bond Parameters")
        face = st.number_input("Face Value ($)", value=1000.0, min_value=1.0, step=100.0, key="sa_face")
        coupon_rate = st.number_input("Coupon Rate (%)", value=5.0, min_value=0.0, max_value=50.0, step=0.25, key="sa_coupon") / 100
        ytm = st.number_input("Current YTM (%)", value=4.0, min_value=0.01, max_value=50.0, step=0.25, key="sa_ytm") / 100
        maturity = st.number_input("Maturity (years)", value=10, min_value=1, max_value=100, step=1, key="sa_mat")
        freq = st.selectbox("Frequency", [1, 2, 4], index=1,
                            format_func=lambda x: {1: "Annual", 2: "Semi-Annual", 4: "Quarterly"}[x],
                            key="sa_freq")
        max_shift = st.slider("Max Shift (bps)", 50, 500, 300, step=25, key="sa_shift")

    periods = maturity * freq
    base_price = price_bond(face, coupon_rate, ytm, periods, freq)
    mod_dur = modified_duration(face, coupon_rate, ytm, periods, freq)
    conv = convexity(face, coupon_rate, ytm, periods, freq)

    with col_out:
        # Scenario cards for key shifts
        st.markdown("#### Key Scenarios")
        scenarios = [-100, -50, 0, 50, 100]
        prices = [price_bond(face, coupon_rate, ytm + s/10000, periods, freq) for s in scenarios]
        pnls = [(p - base_price) for p in prices]

        cols = st.columns(len(scenarios))
        for i, (s, p, pnl) in enumerate(zip(scenarios, prices, pnls)):
            with cols[i]:
                color = "#4ADE80" if pnl > 0 else "#F87171" if pnl < 0 else "#8B8FA3"
                st.markdown(f"""<div class="scenario-card">
                    <div style="color: #8B8FA3; font-size: 0.75rem; white-space: nowrap;">{s:+d} bps</div>
                    <div class="scenario-val">${p:,.0f}</div>
                    <div style="color: {color}; font-weight: 600; font-size: 0.8rem; white-space: nowrap;">{pnl:+,.1f}</div>
                </div>""", unsafe_allow_html=True)

        # Full curve
        st.markdown("#### P&L Profile")
        shifts = np.arange(-max_shift, max_shift + 1, 5)
        pnl_vals = []
        for s in shifts:
            p = price_bond(face, coupon_rate, ytm + s / 10000, periods, freq)
            pnl_vals.append(p - base_price)

        colors = ["#4ADE80" if v >= 0 else "#F87171" for v in pnl_vals]

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=shifts, y=pnl_vals,
            marker_color=colors,
            marker_line_width=0,
        ))
        fig.add_hline(y=0, line_color="#3A3D45", line_width=1)
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8B8FA3", family="Inter"),
            xaxis=dict(title="Yield Shift (bps)", gridcolor="#1E2028"),
            yaxis=dict(title="P&L ($)", gridcolor="#1E2028"),
            margin=dict(l=20, r=20, t=20, b=20), height=400,
            showlegend=False,
        )
        st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════
# TAB 2: Yield × Maturity Heatmap
# ══════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("#### Price Change Heatmap")
    st.markdown("*Shows % price change across different yield shifts and maturities for the configured bond.*")

    col_cfg, col_heat = st.columns([1, 3])

    with col_cfg:
        hm_face = st.number_input("Face Value", value=1000.0, min_value=1.0, step=100.0, key="hm_face")
        hm_coupon = st.number_input("Coupon (%)", value=5.0, min_value=0.0, step=0.25, key="hm_coupon") / 100
        hm_ytm = st.number_input("Base YTM (%)", value=4.0, min_value=0.01, step=0.25, key="hm_ytm") / 100
        hm_freq = st.selectbox("Freq", [1, 2, 4], index=1,
                               format_func=lambda x: {1: "Ann", 2: "Semi", 4: "Qtr"}[x],
                               key="hm_freq")

    with col_heat:
        maturities = [1, 2, 3, 5, 7, 10, 15, 20, 30]
        shifts_bps = list(range(-300, 301, 50))

        z_data = []
        for mat in maturities:
            row = []
            per = mat * hm_freq
            bp = price_bond(hm_face, hm_coupon, hm_ytm, per, hm_freq)
            for s in shifts_bps:
                new_ytm = hm_ytm + s / 10000
                if new_ytm <= 0:
                    new_ytm = 0.001
                np_ = price_bond(hm_face, hm_coupon, new_ytm, per, hm_freq)
                pct = (np_ - bp) / bp * 100
                row.append(round(pct, 2))
            z_data.append(row)

        fig2 = go.Figure(data=go.Heatmap(
            z=z_data,
            x=[f"{s:+d}" for s in shifts_bps],
            y=[f"{m}y" for m in maturities],
            colorscale=[
                [0.0, "#F87171"],
                [0.5, "#1A1D23"],
                [1.0, "#4ADE80"],
            ],
            text=[[f"{v:+.1f}%" for v in row] for row in z_data],
            texttemplate="%{text}",
            textfont=dict(size=10, color="#FAFAFA"),
            colorbar=dict(title="% Change", tickfont=dict(color="#8B8FA3")),
            hovertemplate="Maturity: %{y}<br>Shift: %{x} bps<br>Change: %{text}<extra></extra>",
        ))
        fig2.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8B8FA3", family="Inter"),
            xaxis=dict(title="Yield Shift (bps)", gridcolor="#1E2028"),
            yaxis=dict(title="Maturity", gridcolor="#1E2028"),
            margin=dict(l=20, r=20, t=20, b=20), height=500,
        )
        st.plotly_chart(fig2, use_container_width=True)
