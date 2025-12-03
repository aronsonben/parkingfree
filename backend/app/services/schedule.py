from __future__ import annotations

import datetime as dt
from typing import List, Tuple

DAY_ORDER = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DAY_INDEX = {d: i for i, d in enumerate(DAY_ORDER)}
SLOTS_PER_DAY = 96  # 15-min increments
TOTAL_SLOTS = SLOTS_PER_DAY * 7


def _normalize_time(raw: str) -> Tuple[dt.time, bool]:
    """Return (time, end_is_24h_flag). If string starts with '24:00', set flag True.

    We also normalize '00:00' to 00:00.
    """
    s = raw.strip().upper()
    if s.startswith("24:00"):
        return dt.time(0, 0), True
    if s.startswith("00:00"):
        return dt.time(0, 0), False
    return dt.datetime.strptime(s, "%I:%M%p").time(), False


def parse_clause(clause: str) -> Tuple[dt.time, dt.time, List[str], bool]:
    """
    Parse a single clause like '08:00PM-24:00AM MON-SAT' into:
    (start_time, end_time, days_list, end_is_24h)
    """
    clause = clause.strip().upper()
    if " " not in clause:
        raise ValueError(f"Clause missing day part: {clause}")
    time_part, days_part = clause.split(" ", 1)

    if "," in time_part:
        raise ValueError(f"Unexpected comma in clause time part: {clause}")

    start_str, end_str = time_part.split("-")
    start_t, _ = _normalize_time(start_str)
    end_t, end_is_24 = _normalize_time(end_str)

    if "-" in days_part:
        start_day, end_day = [d.lower()[:3] for d in days_part.split("-")]
        s_idx = DAY_INDEX[start_day]
        e_idx = DAY_INDEX[end_day]
        if s_idx <= e_idx:
            days = DAY_ORDER[s_idx : e_idx + 1]
        else:  # wrap around
            days = DAY_ORDER[s_idx:] + DAY_ORDER[: e_idx + 1]
    else:
        days = [days_part.lower()[:3]]

    return start_t, end_t, days, end_is_24


def _time_to_slot(t: dt.time) -> int:
    return (t.hour * 60 + t.minute) // 15


def build_weekly_bitmask(rule: str | None) -> List[bool]:
    """Create a 7*96 bool list where True means FREE (no pay)."""
    mask = [False] * TOTAL_SLOTS
    if not rule or str(rule).strip().lower() == "none":
        return mask

    # Multiple comma-separated clauses
    clauses = [c.strip() for c in str(rule).split(",") if c.strip()]
    for clause in clauses:
        try:
            start_t, end_t, days, end_is_24 = parse_clause(clause)
        except Exception:
            # Skip malformed pieces
            continue

        start_slot = _time_to_slot(start_t)
        end_slot = _time_to_slot(end_t)

        for day in days:
            day_idx = DAY_INDEX.get(day)
            if day_idx is None:
                continue

            def set_range(d_idx: int, s: int, e: int, inclusive_end: bool = True):
                base = d_idx * SLOTS_PER_DAY
                if inclusive_end:
                    rng = range(s, e + 1) if e >= s else []
                else:
                    rng = range(s, e) if e > s else []
                for i in rng:
                    if 0 <= i < SLOTS_PER_DAY:
                        mask[base + i] = True

            if start_t < end_t or (start_t == end_t and end_is_24):
                # Same-day window (or explicit 24:00 meaning through midnight)
                # If 24:00, treat end as the last slot of day (23:45)
                if end_is_24:
                    set_range(day_idx, start_slot, SLOTS_PER_DAY - 1)
                else:
                    set_range(day_idx, start_slot, end_slot)
            else:
                # Overnight window: day_idx start -> end of day, and next day 0 -> end
                set_range(day_idx, start_slot, SLOTS_PER_DAY - 1)
                next_day = (day_idx + 1) % 7
                set_range(next_day, 0, end_slot)

    return mask


def slot_index(dt_local: dt.datetime) -> int:
    """Return 0..671 slot index for a local datetime at 15-min resolution."""
    weekday = dt_local.weekday()  # Monday=0
    minute_of_day = dt_local.hour * 60 + dt_local.minute
    idx_in_day = minute_of_day // 15
    return weekday * SLOTS_PER_DAY + idx_in_day


def is_free_at(mask: List[bool], dt_local: dt.datetime) -> bool:
    idx = slot_index(dt_local)
    if 0 <= idx < TOTAL_SLOTS:
        return bool(mask[idx])
    return False
