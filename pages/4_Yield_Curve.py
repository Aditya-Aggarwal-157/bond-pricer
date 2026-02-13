"""
Yield Curve Builder
-------------------
Visualize, interpolate, and analyze yield curves with spot & forward rates.
"""

import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import sys, os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.yield_curve import interpolate_curve, bootstrap_spot_rates, forward_rate, SAMPLE_CURVES

st.set_page_config(page_title="Yield Curve | Bond Pricer", page_icon="📈", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    html, body, [class*="st-"] { font-family: 'Inter', sans-serif; }
    .page-title {
        background: linear-gradient(135deg, #6C63FF 0%, #3B82F6 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        font-size: 2.2rem; font-weight: 700; margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="page-title">📈 Yield Curve</h1>', unsafe_allow_html=True)
st.markdown("*Build, interpolate, and analyze term structures of interest rates.*")

# ── Sidebar-like config in columns ──────────────────────────────────
col_config, col_chart = st.columns([1, 2], gap="large")

with col_config:
    st.markdown("#### Data Source")
    source = st.radio("Choose source", ["Sample Curves", "Custom Input"], horizontal=True, key="yc_source")

    if source == "Sample Curves":
        selected = st.selectbox("Select Curve", list(SAMPLE_CURVES.keys()), key="yc_sample")
        curve = SAMPLE_CURVES[selected]
        maturities = curve["maturities"]
        yields = curve["yields"]
    else:
        st.markdown("Enter maturity-yield pairs (one per line: `maturity, yield`)")
        default_text = "0.25, 5.25\n0.5, 5.18\n1, 4.95\n2, 4.60\n3, 4.35\n5, 4.15\n7, 4.10\n10, 4.08\n20, 4.30\n30, 4.25"
        custom_input = st.text_area("Data", value=default_text, height=250, key="yc_custom")
        maturities, yields = [], []
        for line in custom_input.strip().split("\n"):
            if "," in line:
                parts = line.split(",")
                maturities.append(float(parts[0].strip()))
                yields.append(float(parts[1].strip()))

    interp_method = st.selectbox("Interpolation", ["cubic", "linear"], key="yc_interp")

    st.markdown("---")
    st.markdown("#### Curve Data")
    df_input = pd.DataFrame({"Maturity (yrs)": maturities, "Yield (%)": yields})
    st.dataframe(df_input, use_container_width=True, hide_index=True)

with col_chart:
    if len(maturities) >= 2:
        mat_fine, yields_fine = interpolate_curve(maturities, yields, method=interp_method)

        # ── Par / Spot / Forward tabs ───────────────────────────────
        tab_par, tab_spot, tab_fwd = st.tabs(["📉 Par Curve", "🎯 Spot Rates", "➡️ Forward Rates"])

        with tab_par:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=mat_fine, y=yields_fine, mode="lines",
                line=dict(color="#6C63FF", width=3), name="Interpolated",
                fill="tozeroy", fillcolor="rgba(108, 99, 255, 0.08)",
            ))
            fig.add_trace(go.Scatter(
                x=maturities, y=yields, mode="markers",
                marker=dict(size=10, color="#FF6B6B", line=dict(width=2, color="#FAFAFA")),
                name="Input Points",
            ))
            fig.update_layout(
                title="Par Yield Curve",
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#8B8FA3", family="Inter"),
                xaxis=dict(title="Maturity (years)", gridcolor="#1E2028"),
                yaxis=dict(title="Yield (%)", gridcolor="#1E2028"),
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                margin=dict(l=20, r=20, t=50, b=20), height=450,
            )
            st.plotly_chart(fig, use_container_width=True)

        with tab_spot:
            # Bootstrap spot rates
            par_decimal = [y / 100 for y in yields]
            try:
                spots = bootstrap_spot_rates(par_decimal, maturities)
                spots_pct = [s * 100 for s in spots]

                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(
                    x=maturities, y=yields, mode="lines+markers",
                    line=dict(color="#6C63FF", width=2, dash="dash"),
                    marker=dict(size=8), name="Par Rate",
                ))
                fig2.add_trace(go.Scatter(
                    x=maturities, y=spots_pct, mode="lines+markers",
                    line=dict(color="#06B6D4", width=3),
                    marker=dict(size=8), name="Spot Rate",
                ))
                fig2.update_layout(
                    title="Par vs Spot Rates",
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#8B8FA3", family="Inter"),
                    xaxis=dict(title="Maturity (years)", gridcolor="#1E2028"),
                    yaxis=dict(title="Rate (%)", gridcolor="#1E2028"),
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                    margin=dict(l=20, r=20, t=50, b=20), height=450,
                )
                st.plotly_chart(fig2, use_container_width=True)

                st.dataframe(
                    pd.DataFrame({"Maturity": maturities, "Par Rate (%)": yields, "Spot Rate (%)": [round(s, 4) for s in spots_pct]}),
                    use_container_width=True, hide_index=True,
                )
            except Exception as e:
                st.warning(f"Could not bootstrap spot rates: {e}")

        with tab_fwd:
            par_decimal = [y / 100 for y in yields]
            try:
                spots = bootstrap_spot_rates(par_decimal, maturities)
                fwd_rates = []
                fwd_labels = []
                for i in range(len(maturities) - 1):
                    f = forward_rate(spots, maturities, i, i + 1)
                    fwd_rates.append(f * 100)
                    fwd_labels.append(f"{maturities[i]:.1f}y → {maturities[i+1]:.1f}y")

                fig3 = go.Figure()
                fig3.add_trace(go.Bar(
                    x=fwd_labels, y=fwd_rates,
                    marker_color="#6C63FF",
                    marker_line_width=0,
                    name="Forward Rate",
                ))
                fig3.update_layout(
                    title="Implied Forward Rates",
                    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#8B8FA3", family="Inter"),
                    xaxis=dict(title="Period", gridcolor="#1E2028", tickangle=-45),
                    yaxis=dict(title="Forward Rate (%)", gridcolor="#1E2028"),
                    margin=dict(l=20, r=20, t=50, b=60), height=450,
                )
                st.plotly_chart(fig3, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not compute forward rates: {e}")
    else:
        st.info("Provide at least 2 data points to build a curve.")
