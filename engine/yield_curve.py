"""
Yield Curve Utilities
---------------------
Interpolation, bootstrapping, and forward rate calculations.
"""

import numpy as np
from scipy.interpolate import CubicSpline


def interpolate_curve(
    maturities: list[float],
    yields: list[float],
    method: str = "cubic",
    num_points: int = 200
) -> tuple[np.ndarray, np.ndarray]:
    """
    Interpolate a yield curve.

    Parameters
    ----------
    maturities : list[float] – Known maturity points (years)
    yields : list[float] – Corresponding yield values (%)
    method : str – 'linear' or 'cubic'
    num_points : int – Number of interpolated points

    Returns
    -------
    (maturities_interp, yields_interp) – Smooth curve arrays
    """
    maturities = np.array(maturities, dtype=float)
    yields = np.array(yields, dtype=float)

    mat_fine = np.linspace(maturities.min(), maturities.max(), num_points)

    if method == "linear":
        yields_fine = np.interp(mat_fine, maturities, yields)
    else:
        cs = CubicSpline(maturities, yields)
        yields_fine = cs(mat_fine)

    return mat_fine, yields_fine


def bootstrap_spot_rates(par_rates: list[float], maturities: list[float]) -> list[float]:
    """
    Bootstrap zero/spot rates from par rates.

    Parameters
    ----------
    par_rates : list[float] – Par coupon rates (decimal, e.g. 0.05)
    maturities : list[float] – Corresponding maturities in years (must be integers or half-years)

    Returns
    -------
    list[float] – Spot (zero) rates for each maturity
    """
    spot_rates = []
    for i, (par, mat) in enumerate(zip(par_rates, maturities)):
        if i == 0:
            # First period: spot = par rate
            spot_rates.append(par)
        else:
            # Discount interim coupons at previously bootstrapped spot rates
            coupon = par  # par rate as decimal
            pv_coupons = 0.0
            for j in range(i):
                t_j = maturities[j]
                pv_coupons += coupon / (1 + spot_rates[j]) ** t_j

            # Solve: coupon / (1+s)^T + 1 / (1+s)^T = 1 + coupon * sum(...)
            # => (1 + coupon) / (1+s)^T = 1 - pv_coupons + coupon/(1+s_last)^...
            # Simplified: price = 1 (par), so:
            remaining = 1.0 + coupon - pv_coupons  # PV of last CF must equal this
            last_cf = 1.0 + coupon
            spot = (last_cf / remaining) ** (1.0 / mat) - 1.0
            spot_rates.append(spot)

    return spot_rates


def forward_rate(spot_rates: list[float], maturities: list[float], t1_idx: int, t2_idx: int) -> float:
    """
    Calculate the implied forward rate between two periods.

    Parameters
    ----------
    spot_rates : list[float] – Spot rates (decimal)
    maturities : list[float] – Maturities in years
    t1_idx, t2_idx : int – Indices into the maturities/spot_rates lists

    Returns
    -------
    float – Forward rate (decimal)
    """
    s1 = spot_rates[t1_idx]
    s2 = spot_rates[t2_idx]
    t1 = maturities[t1_idx]
    t2 = maturities[t2_idx]

    fwd = ((1 + s2) ** t2 / (1 + s1) ** t1) ** (1.0 / (t2 - t1)) - 1.0
    return fwd


# ---------- Sample Data ----------

SAMPLE_CURVES = {
    "US Treasury (Sample)": {
        "maturities": [0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30],
        "yields": [5.25, 5.18, 4.95, 4.60, 4.35, 4.15, 4.10, 4.08, 4.30, 4.25],
    },
    "Investment Grade Corp (Sample)": {
        "maturities": [0.5, 1, 2, 3, 5, 7, 10, 20, 30],
        "yields": [5.50, 5.35, 5.10, 4.90, 4.75, 4.70, 4.68, 4.90, 4.85],
    },
    "Flat Curve (4.5%)": {
        "maturities": [0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30],
        "yields": [4.5] * 10,
    },
}
