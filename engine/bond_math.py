"""
Bond Mathematics Engine
-----------------------
Core functions for bond pricing, yield calculation, duration, convexity, and DV01.
"""

import numpy as np
from scipy.optimize import brentq


def price_bond(face: float, coupon_rate: float, ytm: float, periods: int, freq: int = 2) -> float:
    """
    Price a coupon-bearing bond using discounted cash flow.

    Parameters
    ----------
    face : float – Face (par) value
    coupon_rate : float – Annual coupon rate (e.g., 0.05 for 5%)
    ytm : float – Annual yield to maturity (decimal)
    periods : int – Total number of coupon periods remaining
    freq : int – Coupon payments per year (1=annual, 2=semi-annual, 4=quarterly)

    Returns
    -------
    float – Present value (dirty price) of the bond
    """
    coupon = face * coupon_rate / freq
    r = ytm / freq
    if r == 0:
        return coupon * periods + face
    pv_coupons = coupon * (1 - (1 + r) ** -periods) / r
    pv_face = face / (1 + r) ** periods
    return pv_coupons + pv_face


def price_zero_coupon(face: float, ytm: float, periods: int, freq: int = 2) -> float:
    """Price a zero-coupon bond."""
    r = ytm / freq
    return face / (1 + r) ** periods


def cash_flows(face: float, coupon_rate: float, periods: int, freq: int = 2) -> np.ndarray:
    """
    Generate the cash flow schedule for a coupon bond.
    Returns an array of length `periods`, with the final element including par repayment.
    """
    coupon = face * coupon_rate / freq
    cfs = np.full(periods, coupon)
    cfs[-1] += face
    return cfs


def yield_to_maturity(
    price: float, face: float, coupon_rate: float, periods: int, freq: int = 2,
    tol: float = 1e-10
) -> float:
    """
    Solve for yield to maturity using Brent's method.

    Parameters
    ----------
    price : float – Market (dirty) price of the bond
    face : float – Face value
    coupon_rate : float – Annual coupon rate (decimal)
    periods : int – Number of coupon periods remaining
    freq : int – Payments per year

    Returns
    -------
    float – Annual yield to maturity (decimal)
    """
    def objective(ytm_guess):
        return price_bond(face, coupon_rate, ytm_guess, periods, freq) - price

    # Search in a wide bracket
    ytm = brentq(objective, -0.5, 10.0, xtol=tol)
    return ytm


def macaulay_duration(face: float, coupon_rate: float, ytm: float, periods: int, freq: int = 2) -> float:
    """
    Macaulay duration in years.
    """
    coupon = face * coupon_rate / freq
    r = ytm / freq
    price = price_bond(face, coupon_rate, ytm, periods, freq)

    weighted_sum = 0.0
    for t in range(1, periods + 1):
        cf = coupon if t < periods else coupon + face
        weighted_sum += (t / freq) * cf / (1 + r) ** t

    return weighted_sum / price


def modified_duration(face: float, coupon_rate: float, ytm: float, periods: int, freq: int = 2) -> float:
    """Modified duration = Macaulay duration / (1 + y/freq)."""
    mac = macaulay_duration(face, coupon_rate, ytm, periods, freq)
    return mac / (1 + ytm / freq)


def convexity(face: float, coupon_rate: float, ytm: float, periods: int, freq: int = 2) -> float:
    """
    Bond convexity (in years²).
    """
    coupon = face * coupon_rate / freq
    r = ytm / freq
    price = price_bond(face, coupon_rate, ytm, periods, freq)

    conv_sum = 0.0
    for t in range(1, periods + 1):
        cf = coupon if t < periods else coupon + face
        conv_sum += cf * t * (t + 1) / (1 + r) ** (t + 2)

    return conv_sum / (price * freq ** 2)


def dv01(face: float, coupon_rate: float, ytm: float, periods: int, freq: int = 2) -> float:
    """
    Dollar Value of a Basis Point (DV01).
    Approximate change in price for a 1bp change in yield.
    """
    price_up = price_bond(face, coupon_rate, ytm + 0.0001, periods, freq)
    price_down = price_bond(face, coupon_rate, ytm - 0.0001, periods, freq)
    return abs(price_down - price_up) / 2


def price_sensitivity_table(
    face: float, coupon_rate: float, ytm: float, periods: int, freq: int = 2,
    shift_range_bps: int = 300, step_bps: int = 25
) -> list[dict]:
    """
    Generate a table of bond prices for parallel yield shifts.
    Returns list of dicts with keys: shift_bps, new_yield, price, pct_change.
    """
    base_price = price_bond(face, coupon_rate, ytm, periods, freq)
    results = []
    for shift in range(-shift_range_bps, shift_range_bps + 1, step_bps):
        new_ytm = ytm + shift / 10_000
        new_price = price_bond(face, coupon_rate, new_ytm, periods, freq)
        pct_change = (new_price - base_price) / base_price * 100
        results.append({
            "shift_bps": shift,
            "new_yield": new_ytm * 100,
            "price": round(new_price, 4),
            "pct_change": round(pct_change, 4),
        })
    return results
