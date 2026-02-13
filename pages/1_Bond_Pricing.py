"""
Bond Pricing Module
-------------------
Price coupon and zero-coupon bonds with cash flow visualization.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.bond_math import price_bond, price_zero_coupon, cash_flows

st.set_page_config(page_title="Bond Pricing | Bond Pricer", page_icon="💰", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }
    .page-title {
        background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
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

st.markdown('<h1 class="page-title">💰 Bond Pricing</h1>', unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📋 Coupon Bond", "📋 Zero-Coupon Bond"])

# ── Coupon Bond ─────────────────────────────────────────────────────
with tab1:
    col_in, col_out = st.columns([1, 1.5], gap="large")

    with col_in:
        st.markdown("#### Parameters")
        face = st.number_input("Face Value ($)", value=1000.0, min_value=1.0, step=100.0, key="cp_face")
        coupon_rate = st.number_input("Annual Coupon Rate (%)", value=5.0, min_value=0.0, max_value=50.0, step=0.25, key="cp_coupon") / 100
        ytm = st.number_input("Yield to Maturity (%)", value=4.0, min_value=-5.0, max_value=50.0, step=0.25, key="cp_ytm") / 100
        maturity_years = st.number_input("Maturity (years)", value=10, min_value=1, max_value=100, step=1, key="cp_mat")
        freq = st.selectbox("Payment Frequency", options=[1, 2, 4, 12], index=1,
                            format_func=lambda x: {1: "Annual", 2: "Semi-Annual", 4: "Quarterly", 12: "Monthly"}[x],
                            key="cp_freq")

    periods = maturity_years * freq
    bond_price = price_bond(face, coupon_rate, ytm, periods, freq)
    cfs = cash_flows(face, coupon_rate, periods, freq)
    coupon_pmt = face * coupon_rate / freq
    total_coupons = coupon_pmt * periods
    total_return = total_coupons + face - bond_price

    with col_out:
        st.markdown("#### Results")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"""<div class="result-card">
                <div class="result-value">${bond_price:,.2f}</div>
                <div class="result-label">Bond Price</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            premium_discount = "Premium" if bond_price > face else "Discount" if bond_price < face else "Par"
            st.markdown(f"""<div class="result-card">
                <div class="result-value">{premium_discount}</div>
                <div class="result-label">{"↑" if bond_price > face else "↓" if bond_price < face else "="} vs Par</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""<div class="result-card">
                <div class="result-value">${coupon_pmt:,.2f}</div>
                <div class="result-label">Coupon Payment</div>
            </div>""", unsafe_allow_html=True)

        # Cash flow chart
        st.markdown("#### Cash Flow Schedule")
        period_labels = [f"T{i+1}" for i in range(periods)]
        coupon_cfs = np.full(periods, coupon_pmt)
        principal_cf = np.zeros(periods)
        principal_cf[-1] = face

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=period_labels, y=coupon_cfs, name="Coupon",
            marker_color="#6C63FF", marker_line_width=0,
        ))
        fig.add_trace(go.Bar(
            x=period_labels, y=principal_cf, name="Principal",
            marker_color="#06B6D4", marker_line_width=0,
        ))
        fig.update_layout(
            barmode="stack",
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8B8FA3", family="Inter"),
            xaxis=dict(title="Period", gridcolor="#1E2028"),
            yaxis=dict(title="Cash Flow ($)", gridcolor="#1E2028"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=40, b=20), height=350,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Summary table
    with st.expander("📊 Detailed Breakdown", expanded=False):
        st.markdown(f"""
        | Metric | Value |
        |--------|-------|
        | Face Value | ${face:,.2f} |
        | Annual Coupon | ${face * coupon_rate:,.2f} ({coupon_rate*100:.2f}%) |
        | Per-Period Coupon | ${coupon_pmt:,.2f} |
        | Total Coupon Payments | ${total_coupons:,.2f} |
        | Bond Price | ${bond_price:,.2f} |
        | Total Return (if held) | ${total_return:,.2f} |
        | Periods | {periods} |
        """)

# ── Zero-Coupon Bond ────────────────────────────────────────────────
with tab2:
    col_in2, col_out2 = st.columns([1, 1.5], gap="large")

    with col_in2:
        st.markdown("#### Parameters")
        zc_face = st.number_input("Face Value ($)", value=1000.0, min_value=1.0, step=100.0, key="zc_face")
        zc_ytm = st.number_input("Yield to Maturity (%)", value=4.5, min_value=0.01, max_value=50.0, step=0.25, key="zc_ytm") / 100
        zc_years = st.number_input("Maturity (years)", value=5, min_value=1, max_value=100, step=1, key="zc_mat")
        zc_freq = st.selectbox("Compounding Frequency", options=[1, 2, 4], index=1,
                               format_func=lambda x: {1: "Annual", 2: "Semi-Annual", 4: "Quarterly"}[x],
                               key="zc_freq")

    zc_periods = zc_years * zc_freq
    zc_price = price_zero_coupon(zc_face, zc_ytm, zc_periods, zc_freq)
    zc_discount = zc_face - zc_price

    with col_out2:
        st.markdown("#### Results")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""<div class="result-card">
                <div class="result-value">${zc_price:,.2f}</div>
                <div class="result-label">Zero-Coupon Price</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""<div class="result-card">
                <div class="result-value">${zc_discount:,.2f}</div>
                <div class="result-label">Discount Amount</div>
            </div>""", unsafe_allow_html=True)

        # Price over time chart
        st.markdown("#### Price Accretion Over Time")
        years_arr = np.linspace(0, zc_years, 100)
        prices_arr = [price_zero_coupon(zc_face, zc_ytm, int((zc_years - y) * zc_freq), zc_freq) if (zc_years - y) > 0 else zc_face for y in years_arr]

        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            x=years_arr, y=prices_arr, mode="lines",
            line=dict(color="#6C63FF", width=3),
            fill="tozeroy", fillcolor="rgba(108, 99, 255, 0.1)",
            name="Bond Value"
        ))
        fig2.add_hline(y=zc_face, line_dash="dash", line_color="#06B6D4",
                       annotation_text=f"Face Value: ${zc_face:,.0f}")
        fig2.update_layout(
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#8B8FA3", family="Inter"),
            xaxis=dict(title="Year", gridcolor="#1E2028"),
            yaxis=dict(title="Price ($)", gridcolor="#1E2028"),
            margin=dict(l=20, r=20, t=40, b=20), height=350,
        )
        st.plotly_chart(fig2, use_container_width=True)
