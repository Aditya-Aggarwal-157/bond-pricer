# 📈 Bond Pricer

A professional bond and fixed income pricing application built with **Streamlit** and **Python**.

## Features

| Module | Description |
|--------|-------------|
| 💰 **Bond Pricing** | Price coupon & zero-coupon bonds with cash flow visualization |
| 📊 **Yield to Maturity** | Solve for YTM from market price with price-yield curves |
| ⏱️ **Duration & Convexity** | Macaulay/modified duration, convexity, DV01 analysis |
| 📈 **Yield Curve** | Build, interpolate, and bootstrap spot & forward rates |
| 🏦 **Accrued Interest** | Clean/dirty price with 30/360, ACT/ACT, ACT/360, ACT/365 |
| 🔬 **Scenario Analysis** | Stress-test with yield shifts and yield×maturity heatmaps |

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tech Stack

- **Python 3.10+**
- **Streamlit** – Interactive web UI
- **Plotly** – Charts and visualizations
- **NumPy / SciPy** – Numerical computations
- **Pandas** – Data handling

## Project Structure

```
bond-pricing-app/
├── app.py                  # Landing page
├── engine/
│   ├── bond_math.py        # Pricing, YTM, duration, convexity
│   ├── yield_curve.py      # Curve interpolation & bootstrapping
│   └── day_count.py        # Day count conventions
├── pages/
│   ├── 1_Bond_Pricing.py
│   ├── 2_Yield_To_Maturity.py
│   ├── 3_Duration_Convexity.py
│   ├── 4_Yield_Curve.py
│   ├── 5_Accrued_Interest.py
│   └── 6_Scenario_Analysis.py
└── .streamlit/config.toml  # Dark theme
```
