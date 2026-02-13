"""
Accrued Interest & Clean/Dirty Price
--------------------------------------
Day count convention calculator with clean/dirty price breakdown.
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import date, timedelta
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.day_count import accrued_interest, day_count_factor, clean_price, generate_coupon_dates
from engine.bond_math import price_bond

st.set_page_config(page_title="Accrued Interest | Bond Pricer", page_icon="🏦", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }
    .page-title {
        background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        font-size: 2.2rem; font-weight: 700; margin-bottom: 0.5rem;
    }
    .price-card {
        background: linear-gradient(145deg, #1A1D23, #22252C);
        border: 1px solid #2A2D35; border-radius: 14px;
        padding: 24px; text-align: center; margin: 8px 0;
    }
    .price-val {
        font-size: clamp(1rem, 2.5vw, 1.4rem); font-weight: 700;
        background: linear-gradient(135deg, #6C63FF, #06B6D4);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    }
    .price-lbl { color: #8B8FA3; font-size: 0.8rem; margin-top: 4px; white-space: nowrap; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="page-title">🏦 Accrued Interest & Clean/Dirty Price</h1>', unsafe_allow_html=True)
st.markdown("*Calculate accrued interest using different day count conventions.*")

col_in, col_out = st.columns([1, 1.5], gap="large")

with col_in:
    st.markdown("#### Bond Parameters")
    face = st.number_input("Face Value ($)", value=1000.0, min_value=1.0, step=100.0, key="ai_face")
    coupon_rate = st.number_input("Annual Coupon Rate (%)", value=5.0, min_value=0.0, max_value=50.0, step=0.25, key="ai_coupon") / 100
    ytm = st.number_input("Yield to Maturity (%)", value=4.5, min_value=0.01, max_value=50.0, step=0.25, key="ai_ytm") / 100
    freq = st.selectbox("Payment Frequency", options=[1, 2, 4], index=1,
                        format_func=lambda x: {1: "Annual", 2: "Semi-Annual", 4: "Quarterly"}[x],
                        key="ai_freq")

    st.markdown("---")
    st.markdown("#### Dates")
    settlement = st.date_input("Settlement Date", value=date(2025, 4, 15), key="ai_settle")
    last_coupon = st.date_input("Last Coupon Date", value=date(2025, 1, 15), key="ai_last")
    next_coupon = st.date_input("Next Coupon Date", value=date(2025, 7, 15), key="ai_next")

    st.markdown("---")
    convention = st.selectbox(
        "Day Count Convention",
        ["ACT/ACT", "30/360", "ACT/360", "ACT/365"],
        key="ai_conv"
    )

with col_out:
    # Compute accrued interest for the selected convention
    ai = accrued_interest(face, coupon_rate, settlement, last_coupon, next_coupon, convention, freq)

    # Compute a theoretical dirty price (full DCF price)
    # Use remaining periods from settlement (approximate)
    maturity_approx = date(settlement.year + 10, settlement.month, settlement.day)
    remaining_years = 10  # default
    periods = remaining_years * freq
    dirty = price_bond(face, coupon_rate, ytm, periods, freq)
    clean = clean_price(dirty, ai)

    st.markdown("#### Results")

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""<div class="price-card">
            <div class="price-val">${dirty:,.4f}</div>
            <div class="price-lbl">Dirty Price (Full)</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="price-card">
            <div class="price-val">${ai:,.4f}</div>
            <div class="price-lbl">Accrued Interest</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="price-card">
            <div class="price-val">${clean:,.4f}</div>
            <div class="price-lbl">Clean Price</div>
        </div>""", unsafe_allow_html=True)

    # ── Day Count Details ───────────────────────────────────────────
    st.markdown("#### Day Count Analysis")
    days_accrued = (settlement - last_coupon).days
    days_in_period = (next_coupon - last_coupon).days
    dcf = day_count_factor(last_coupon, settlement, convention)

    st.markdown(f"""
    | Detail | Value |
    |--------|-------|
    | Actual Days Accrued | {days_accrued} |
    | Actual Days in Period | {days_in_period} |
    | Day Count Fraction | {dcf:.6f} |
    | Convention | {convention} |
    | Per-Period Coupon | ${face * coupon_rate / freq:,.2f} |
    """)

    # ── Compare All Conventions ─────────────────────────────────────
    st.markdown("#### Convention Comparison")
    conventions = ["ACT/ACT", "30/360", "ACT/360", "ACT/365"]
    ai_values = []
    dcf_values = []
    for conv in conventions:
        ai_v = accrued_interest(face, coupon_rate, settlement, last_coupon, next_coupon, conv, freq)
        dcf_v = day_count_factor(last_coupon, settlement, conv)
        ai_values.append(ai_v)
        dcf_values.append(dcf_v)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=conventions, y=ai_values,
        marker_color=["#6C63FF" if c == convention else "#3A3D45" for c in conventions],
        text=[f"${v:,.2f}" for v in ai_values],
        textposition="outside",
        textfont=dict(color="#FAFAFA"),
    ))
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8B8FA3", family="Inter"),
        xaxis=dict(title="Convention", gridcolor="#1E2028"),
        yaxis=dict(title="Accrued Interest ($)", gridcolor="#1E2028"),
        margin=dict(l=20, r=20, t=30, b=20), height=350,
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)
