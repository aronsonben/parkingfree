from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo
from typing import Optional

try:
    # Prefer python-dateutil for flexible parsing
    from dateutil import parser as dateutil_parser
except Exception:  # pragma: no cover
    dateutil_parser = None

LOCAL_TZ = ZoneInfo("America/New_York")


def parse_to_local(iso_str: str) -> dt.datetime:
    """Parse an ISO datetime string, attach/convert to America/New_York.

    - If string has a timezone offset, convert to local.
    - If naive, assume it's already local and set tzinfo accordingly.
    """
    if dateutil_parser:
        dt_parsed = dateutil_parser.isoparse(iso_str)
    else:
        # Fallback: fromisoformat handles a subset of ISO 8601
        dt_parsed = dt.datetime.fromisoformat(iso_str)

    if dt_parsed.tzinfo is None:
        return dt_parsed.replace(tzinfo=LOCAL_TZ)
    return dt_parsed.astimezone(LOCAL_TZ)
