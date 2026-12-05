from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from logic import (
    CATALOG,
    CATALOG_BY_ID,
    EMPTY_SELECTION_INFO,
    NO_OVERLAP_INFO,
    classify_cells,
    format_clock,
    format_offset,
    format_overlap_hours,
    is_working,
    local_now,
    overlap_hours,
    overlap_intervals,
    row_label,
    selection_caption,
    weekday_name,
)

UTC = timezone.utc
LONDON_WINTER = datetime(2026, 1, 5, 9, 0, tzinfo=ZoneInfo("Europe/London"))
LONDON_SUMMER = datetime(2026, 7, 6, 9, 0, tzinfo=ZoneInfo("Europe/London"))


def city(city_id: str):
    return CATALOG_BY_ID[city_id]


def test_T1_catalog_is_36_unique_valid_cities():
    assert len(CATALOG) == 36
    assert len({c.id for c in CATALOG}) == 36
    assert len({c.name for c in CATALOG}) == 36
    for c in CATALOG:
        ZoneInfo(c.tz)


def test_T2_selection_caption_matches_mockup_copy():
    assert selection_caption(2) == "2 of 36 cities selected"
    assert selection_caption(0) == "0 of 36 cities selected"
    assert selection_caption(36) == "36 of 36 cities selected"


def test_T3_single_city_overlap_cells_and_row_label():
    london = city("london")
    assert overlap_hours([london], LONDON_WINTER) == 56.0
    kinds = classify_cells([london], LONDON_WINTER)[london.id]
    assert len(kinds) == 24
    assert kinds[9:17] == ["overlap"] * 8
    for hour, kind in enumerate(kinds):
        if not 9 <= hour <= 16:
            assert kind == "off", hour
    assert (
        row_label(london, LONDON_WINTER)
        == "London — Mon 2026-01-05 local · green = overlap"
    )


def test_T4_london_new_york_overlap_and_cell_colors():
    london, ny = city("london"), city("new-york")
    assert overlap_hours([london, ny], LONDON_WINTER) == 21.0

    intervals = overlap_intervals([london, ny], LONDON_WINTER)
    assert len(intervals) == 7
    assert intervals[0] == (
        datetime(2026, 1, 5, 14, 0, tzinfo=UTC),
        datetime(2026, 1, 5, 17, 0, tzinfo=UTC),
    )
    assert intervals == sorted(intervals)

    kinds = classify_cells([london, ny], LONDON_WINTER)
    london_kinds = kinds[london.id]
    assert [h for h, k in enumerate(london_kinds) if k == "overlap"] == [14, 15, 16]
    assert [h for h, k in enumerate(london_kinds) if k == "working"] == [9, 10, 11, 12, 13]

    ny_kinds = kinds[ny.id]
    assert [h for h, k in enumerate(ny_kinds) if k == "overlap"] == [9, 10, 11]
    assert [h for h, k in enumerate(ny_kinds) if k == "working"] == [12, 13, 14, 15, 16]


def test_T5_london_bali_winter_has_no_overlap():
    london, bali = city("london"), city("bali")
    assert overlap_hours([london, bali], LONDON_WINTER) == 0.0
    assert overlap_intervals([london, bali], LONDON_WINTER) == []
    kinds = classify_cells([london, bali], LONDON_WINTER)
    assert not any(
        kind == "overlap" for city_kinds in kinds.values() for kind in city_kinds
    )


def test_T6_london_bali_summer_overlap_proves_dst_handling():
    london, bali = city("london"), city("bali")
    assert overlap_hours([london, bali], LONDON_SUMMER) == 7.0
    intervals = overlap_intervals([london, bali], LONDON_SUMMER)
    assert intervals[0] == (
        datetime(2026, 7, 6, 8, 0, tzinfo=UTC),
        datetime(2026, 7, 6, 9, 0, tzinfo=UTC),
    )


def test_T7_adding_a_city_never_increases_overlap():
    london, ny, bali = city("london"), city("new-york"), city("bali")
    two = overlap_hours([london, ny], LONDON_WINTER)
    three = overlap_hours([london, ny, bali], LONDON_WINTER)
    assert three == 0.0
    assert three <= two


def test_T8_empty_selection_yields_zero_overlap_and_exact_info_copy():
    assert overlap_hours([], LONDON_WINTER) == 0.0
    assert overlap_intervals([], LONDON_WINTER) == []
    assert classify_cells([], LONDON_WINTER) == {}
    assert format_overlap_hours(0.0) == "0.0 h"
    assert EMPTY_SELECTION_INFO == (
        "Add at least one city to see clocks and the 24-hour view."
    )
    assert NO_OVERLAP_INFO == "No common 09:00-17:00 window in the next 7 days."


def test_T9_clock_formats():
    assert format_clock(datetime(2026, 1, 5, 16, 22, 21, tzinfo=UTC)) == "16:22:21"
    assert format_clock(datetime(2026, 1, 5, 0, 5, 9, tzinfo=UTC)) == "00:05:09"
    assert format_offset("Europe/London", LONDON_WINTER) == "UTC+0"
    assert format_offset("Europe/London", LONDON_SUMMER) == "UTC+1"
    assert format_offset("America/New_York", LONDON_WINTER) == "UTC-5"
    assert format_offset("Asia/Kolkata", LONDON_WINTER) == "UTC+5:30"
    assert format_offset(city("bali"), LONDON_WINTER) == "UTC+8"
    assert weekday_name(datetime(2026, 1, 5, tzinfo=UTC)) == "Monday"
    assert weekday_name(datetime(2026, 1, 11, tzinfo=UTC)) == "Sunday"
    assert local_now(city("london"), datetime(2026, 1, 5, 12, 0, tzinfo=UTC)).hour == 12
    assert local_now(city("bali"), datetime(2026, 1, 5, 12, 0, tzinfo=UTC)).hour == 20
    assert format_overlap_hours(21.0) == "21.0 h"


def test_T10_row_label_uses_city_local_date():
    now = datetime(2026, 1, 5, 20, 0, tzinfo=UTC)
    bali = city("bali")
    assert local_now(bali, now).date().isoformat() == "2026-01-06"
    assert (
        row_label(bali, now)
        == "Bali — Tue 2026-01-06 local · green = overlap"
    )


def test_is_working_boundaries():
    london = city("london")
    assert is_working(london, datetime(2026, 1, 5, 9, 0, tzinfo=UTC)) is True
    assert is_working(london, datetime(2026, 1, 5, 8, 59, 59, tzinfo=UTC)) is False
    assert is_working(london, datetime(2026, 1, 5, 16, 59, 59, tzinfo=UTC)) is True
    assert is_working(london, datetime(2026, 1, 5, 17, 0, tzinfo=UTC)) is False
    assert is_working(london, datetime(2026, 1, 3, 12, 0, tzinfo=UTC)) is True
