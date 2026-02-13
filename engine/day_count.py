"""
Day Count Conventions
---------------------
Accrued interest and day count fraction calculations for common conventions.
"""

from datetime import date, timedelta
import calendar


def day_count_factor(start: date, end: date, convention: str = "ACT/ACT") -> float:
    """
    Compute the day count fraction between two dates.

    Supported conventions: '30/360', 'ACT/360', 'ACT/ACT', 'ACT/365'
    """
    convention = convention.upper().replace(" ", "")

    if convention == "30/360":
        d1 = min(start.day, 30)
        d2 = min(end.day, 30) if d1 == 30 else end.day
        y1, m1 = start.year, start.month
        y2, m2 = end.year, end.month
        days = 360 * (y2 - y1) + 30 * (m2 - m1) + (d2 - d1)
        return days / 360.0

    elif convention == "ACT/360":
        actual_days = (end - start).days
        return actual_days / 360.0

    elif convention == "ACT/365":
        actual_days = (end - start).days
        return actual_days / 365.0

    elif convention == "ACT/ACT":
        actual_days = (end - start).days
        # Use the average year length across the period
        years_spanned = end.year - start.year + 1
        total_days_in_years = sum(
            366 if calendar.isleap(y) else 365
            for y in range(start.year, end.year + 1)
        )
        avg_year = total_days_in_years / years_spanned
        return actual_days / avg_year

    else:
        raise ValueError(f"Unsupported convention: {convention}")


def accrued_interest(
    face: float,
    coupon_rate: float,
    settlement: date,
    last_coupon: date,
    next_coupon: date,
    convention: str = "ACT/ACT",
    freq: int = 2,
) -> float:
    """
    Calculate accrued interest from the last coupon date to the settlement date.

    Parameters
    ----------
    face : float – Face value
    coupon_rate : float – Annual coupon rate (decimal)
    settlement : date – Settlement date
    last_coupon : date – Last coupon payment date
    next_coupon : date – Next coupon payment date
    convention : str – Day count convention
    freq : int – Coupons per year

    Returns
    -------
    float – Accrued interest amount
    """
    coupon_payment = face * coupon_rate / freq

    if convention.upper().replace(" ", "") in ("30/360", "ACT/360", "ACT/365"):
        accrual_fraction = day_count_factor(last_coupon, settlement, convention)
        period_fraction = day_count_factor(last_coupon, next_coupon, convention)
    else:
        # ACT/ACT: use actual days ratio
        days_accrued = (settlement - last_coupon).days
        days_in_period = (next_coupon - last_coupon).days
        if days_in_period == 0:
            return 0.0
        return coupon_payment * days_accrued / days_in_period

    if period_fraction == 0:
        return 0.0
    return coupon_payment * accrual_fraction / period_fraction


def clean_price(dirty_price: float, accrued: float) -> float:
    """Clean price = Dirty price - Accrued interest."""
    return dirty_price - accrued


def dirty_price(clean: float, accrued: float) -> float:
    """Dirty price = Clean price + Accrued interest."""
    return clean + accrued


def generate_coupon_dates(
    maturity: date,
    issue: date,
    freq: int = 2,
) -> list[date]:
    """
    Generate coupon payment dates working backward from maturity.
    """
    months_between = 12 // freq
    dates = []
    current = maturity
    while current > issue:
        dates.append(current)
        month = current.month - months_between
        year = current.year
        if month <= 0:
            month += 12
            year -= 1
        day = min(current.day, calendar.monthrange(year, month)[1])
        current = date(year, month, day)
    dates.reverse()
    return dates
