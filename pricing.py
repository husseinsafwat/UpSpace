"""Pure pricing rules. No UI and no database, so they are easy to test.

ROOM  : exact minutes / 60 x discounted hourly price. No rounding, no minimum.
        Discount is per card: EGP off each hour, or % off the hourly price.
HALL  : no minimum. The first 30 min are free (up to exactly 30:00 -> 0 h); even one
        second past 30:00 -> 1 h.
        From 1 h on, a leftover under 30 min is dropped and 30 min or more
        counts as a full hour (1:29 -> 1 h, 1:30 -> 2 h).
        Per chair: tier prices for hours 1-4 (default 15, 15, 10, 10, so max 50),
        x number of chairs. The tiers are edited in Settings and copied onto each
        hall card when it starts.
        No discount for the hall.
ITEMS : drinks / add-ons are added at full price, never discounted.
TOTAL : time + items, rounded to the nearest pound.
"""
from __future__ import annotations

from config import HALL_HOUR_TIERS

DISCOUNT_NONE = "none"
DISCOUNT_EGP = "egp"   # EGP off the hourly price
DISCOUNT_PCT = "pct"   # percentage off the hourly price


def elapsed_minutes(seconds: float) -> int:
    """Whole minutes that have fully passed."""
    return max(0, int(seconds // 60))


def discounted_rate(price_per_hour: float, discount_type: str, discount_value: float) -> float:
    price = float(price_per_hour)
    value = float(discount_value or 0)
    if discount_type == DISCOUNT_EGP:
        rate = price - value
    elif discount_type == DISCOUNT_PCT:
        rate = price * (1 - value / 100.0)
    else:
        rate = price
    return max(0.0, rate)


def room_time_cost(minutes: int, price_per_hour: float,
                   discount_type: str = DISCOUNT_NONE, discount_value: float = 0) -> float:
    rate = discounted_rate(price_per_hour, discount_type, discount_value)
    return round(minutes / 60.0 * rate, 2)


def hall_billed_hours(minutes: float) -> int:
    """minutes may be fractional (seconds / 60), so 30:01 is already past the free half hour."""
    if minutes <= 30:
        return 0
    if minutes < 60:
        return 1
    hours = int(minutes // 60)
    rest = minutes - hours * 60
    return hours + (1 if rest >= 30 else 0)


def hall_price_per_chair(billed_hours: int, tiers=None) -> float:
    """Sum of the tier prices for the billed hours. Hours past the last tier are free,
    so a chair never costs more than sum(tiers)."""
    tiers = HALL_HOUR_TIERS if tiers is None else tiers
    return float(sum(tiers[:max(0, billed_hours)]))


def hall_time_cost(minutes: float, chairs: int, tiers=None) -> float:
    return round(hall_price_per_chair(hall_billed_hours(minutes), tiers) * int(chairs), 2)


def tiers_to_text(tiers) -> str:
    return ",".join(fmt_money(t).replace(",", "") for t in tiers)


def tiers_from_text(text: str | None):
    if not text:
        return None
    return [float(x) for x in text.split(",") if x.strip()]


def round_pound(value: float) -> float:
    """Bill totals are rounded to the nearest pound; .50 goes up (158.33 -> 158, 158.50 -> 159)."""
    import math
    return float(math.floor(float(value) + 0.5 + 1e-9))


def validate_discount(discount_type: str, discount_value: float, price_per_hour: float) -> str | None:
    """Return an error message, or None if the discount is fine."""
    if discount_type == DISCOUNT_NONE:
        return None
    if discount_value < 0:
        return "Discount cannot be negative."
    if discount_type == DISCOUNT_PCT and discount_value > 100:
        return "Percentage discount cannot be more than 100%."
    if discount_type == DISCOUNT_EGP and discount_value > price_per_hour:
        return "Discount cannot be more than the room's hourly price."
    return None


def fmt_money(value: float) -> str:
    value = round(float(value), 2)
    return f"{value:,.0f}" if value == int(value) else f"{value:,.2f}"


def fmt_duration(minutes: int) -> str:
    h, m = divmod(int(minutes), 60)
    return f"{h}h {m:02d}m"
