from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from collections.abc import Sequence
from typing import Literal
from zoneinfo import ZoneInfo

UTC = timezone.utc

CellKind = Literal["off", "working", "overlap"]

WORK_START_HOUR = 9
WORK_END_HOUR = 17
PERIOD_DAYS = 7

EMPTY_SELECTION_INFO = "Add at least one city to see clocks and the 24-hour view."
NO_OVERLAP_INFO = "No common 09:00-17:00 window in the next 7 days."

_WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
_WEEKDAYS_ABBR = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


@dataclass(frozen=True)
class City:
    id: str
    name: str
    tz: str


CATALOG: tuple[City, ...] = (
    City("london", "London", "Europe/London"),
    City("bali", "Bali", "Asia/Makassar"),
    City("new-york", "New York", "America/New_York"),
    City("tokyo", "Tokyo", "Asia/Tokyo"),
    City("sydney", "Sydney", "Australia/Sydney"),
    City("singapore", "Singapore", "Asia/Singapore"),
    City("dubai", "Dubai", "Asia/Dubai"),
    City("paris", "Paris", "Europe/Paris"),
    City("berlin", "Berlin", "Europe/Berlin"),
    City("madrid", "Madrid", "Europe/Madrid"),
    City("rome", "Rome", "Europe/Rome"),
    City("amsterdam", "Amsterdam", "Europe/Amsterdam"),
    City("zurich", "Zurich", "Europe/Zurich"),
    City("stockholm", "Stockholm", "Europe/Stockholm"),
    City("warsaw", "Warsaw", "Europe/Warsaw"),
    City("istanbul", "Istanbul", "Europe/Istanbul"),
    City("moscow", "Moscow", "Europe/Moscow"),
    City("cairo", "Cairo", "Africa/Cairo"),
    City("lagos", "Lagos", "Africa/Lagos"),
    City("nairobi", "Nairobi", "Africa/Nairobi"),
    City("johannesburg", "Johannesburg", "Africa/Johannesburg"),
    City("tel-aviv", "Tel Aviv", "Asia/Jerusalem"),
    City("karachi", "Karachi", "Asia/Karachi"),
    City("mumbai", "Mumbai", "Asia/Kolkata"),
    City("delhi", "Delhi", "Asia/Kolkata"),
    City("dhaka", "Dhaka", "Asia/Dhaka"),
    City("bangkok", "Bangkok", "Asia/Bangkok"),
    City("jakarta", "Jakarta", "Asia/Jakarta"),
    City("manila", "Manila", "Asia/Manila"),
    City("hong-kong", "Hong Kong", "Asia/Hong_Kong"),
    City("shanghai", "Shanghai", "Asia/Shanghai"),
    City("seoul", "Seoul", "Asia/Seoul"),
    City("sao-paulo", "São Paulo", "America/Sao_Paulo"),
    City("buenos-aires", "Buenos Aires", "America/Argentina/Buenos_Aires"),
    City("mexico-city", "Mexico City", "America/Mexico_City"),
    City("los-angeles", "Los Angeles", "America/Los_Angeles"),
)

CATALOG_BY_ID: dict[str, City] = {city.id: city for city in CATALOG}


def _to_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def _working_windows_utc(
    city: City, start: datetime, end: datetime
) -> list[tuple[datetime, datetime]]:
    tz = ZoneInfo(city.tz)
    day = start.astimezone(tz).date() - timedelta(days=1)
    last_day = end.astimezone(tz).date() + timedelta(days=1)
    windows: list[tuple[datetime, datetime]] = []
    while day <= last_day:
        open_utc = datetime(day.year, day.month, day.day, WORK_START_HOUR, tzinfo=tz).astimezone(UTC)
        close_utc = datetime(day.year, day.month, day.day, WORK_END_HOUR, tzinfo=tz).astimezone(UTC)
        if open_utc < end and close_utc > start:
            windows.append((max(open_utc, start), min(close_utc, end)))
        day += timedelta(days=1)
    return windows


def _intersect_intervals(
    a: list[tuple[datetime, datetime]],
    b: list[tuple[datetime, datetime]],
) -> list[tuple[datetime, datetime]]:
    clipped = [
        (max(s0, s1), min(e0, e1))
        for s0, e0 in a
        for s1, e1 in b
        if max(s0, s1) < min(e0, e1)
    ]
    clipped.sort()
    merged: list[tuple[datetime, datetime]] = []
    for s, e in clipped:
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged


def is_working(city: City, t: datetime) -> bool:
    local = _to_utc(t).astimezone(ZoneInfo(city.tz))
    return WORK_START_HOUR <= local.hour < WORK_END_HOUR


def overlap_intervals(
    cities: Sequence[City], now: datetime
) -> list[tuple[datetime, datetime]]:
    start = _to_utc(now)
    end = start + timedelta(days=PERIOD_DAYS)
    if not cities:
        return []
    intervals = _working_windows_utc(cities[0], start, end)
    for city in cities[1:]:
        intervals = _intersect_intervals(intervals, _working_windows_utc(city, start, end))
        if not intervals:
            break
    return intervals


def overlap_hours(cities: Sequence[City], now: datetime) -> float:
    return sum((e - s).total_seconds() for s, e in overlap_intervals(cities, now)) / 3600.0


def classify_cells(
    cities: Sequence[City], now: datetime
) -> dict[str, list[CellKind]]:
    result: dict[str, list[CellKind]] = {}
    if not cities:
        return result
    start = _to_utc(now)
    overlap = overlap_intervals(cities, start)
    for city in cities:
        tz = ZoneInfo(city.tz)
        local_date = start.astimezone(tz).date()
        kinds: list[CellKind] = []
        for hour in range(24):
            cell_start = datetime(
                local_date.year, local_date.month, local_date.day, hour, tzinfo=tz
            ).astimezone(UTC)
            cell_end = (
                datetime(local_date.year, local_date.month, local_date.day, hour, tzinfo=tz)
                + timedelta(hours=1)
            ).astimezone(UTC)
            green = any(
                max(cell_start, o_start) < min(cell_end, o_end)
                for o_start, o_end in overlap
            )
            if green:
                kinds.append("overlap")
            elif WORK_START_HOUR <= hour < WORK_END_HOUR:
                kinds.append("working")
            else:
                kinds.append("off")
        result[city.id] = kinds
    return result


def local_now(city: City, now: datetime | None = None) -> datetime:
    if now is None:
        now = datetime.now(UTC)
    return _to_utc(now).astimezone(ZoneInfo(city.tz))


def format_clock(dt: datetime) -> str:
    return f"{dt.hour:02d}:{dt.minute:02d}:{dt.second:02d}"


def weekday_name(dt: datetime) -> str:
    return _WEEKDAYS[dt.weekday()]


def format_offset(city: City | str, now: datetime) -> str:
    tz_key = city.tz if isinstance(city, City) else city
    offset = _to_utc(now).astimezone(ZoneInfo(tz_key)).utcoffset() or timedelta(0)
    total_minutes = int(offset.total_seconds()) // 60
    sign = "+" if total_minutes >= 0 else "-"
    hours, minutes = divmod(abs(total_minutes), 60)
    return f"UTC{sign}{hours}" + (f":{minutes:02d}" if minutes else "")


def format_overlap_hours(hours: float) -> str:
    return f"{hours:.1f} h"


def selection_caption(n_selected: int) -> str:
    return f"{n_selected} of {len(CATALOG)} cities selected"


def row_label(city: City, now: datetime) -> str:
    local = local_now(city, now)
    date = f"{local.year:04d}-{local.month:02d}-{local.day:02d}"
    return f"{city.name} — {_WEEKDAYS_ABBR[local.weekday()]} {date} local · green = overlap"
