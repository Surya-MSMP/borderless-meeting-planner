from datetime import datetime

import streamlit as st

from logic import (
    CATALOG,
    CATALOG_BY_ID,
    EMPTY_SELECTION_INFO,
    NO_OVERLAP_INFO,
    UTC,
    City,
    classify_cells,
    format_clock,
    format_offset,
    format_overlap_hours,
    local_now,
    overlap_hours,
    row_label,
    selection_caption,
    weekday_name,
)

st.set_page_config(page_title="Borderless Meeting Planner", layout="wide")

CELL_BG = {"working": "#A9C9EC", "overlap": "#8FCB94", "off": "#EFEFEF"}
CELL_TEXT = "#1F2937"


def _chip(label: str, background: str) -> str:
    return (
        '<span style="display:inline-block;padding:2px 12px;border-radius:10px;'
        f"font-size:0.8rem;margin-right:8px;color:{CELL_TEXT};background:{background};"
        f'">{label}</span>'
    )


def _legend_html() -> str:
    return (
        _chip("Working hours", CELL_BG["working"])
        + _chip("Common overlap", CELL_BG["overlap"])
        + _chip("Non-overlap hours", CELL_BG["off"])
    )


def _cells_html(kinds: list[str]) -> str:
    cells = "".join(
        '<div style="flex:1 1 0;min-width:0;text-align:center;padding:6px 0;'
        f"border-radius:4px;font-size:0.7rem;color:{CELL_TEXT};"
        f'background:{CELL_BG[kind]};">{hour:02d}</div>'
        for hour, kind in enumerate(kinds)
    )
    return f'<div style="display:flex;gap:3px;">{cells}</div>'


@st.fragment(run_every="1s")
def render_clocks(cities: list[City]) -> None:
    now = datetime.now(UTC)
    for start in range(0, len(cities), 4):
        chunk = cities[start : start + 4]
        columns = st.columns(len(chunk))
        for column, city in zip(columns, chunk):
            local = local_now(city, now)
            with column:
                st.markdown(f"**{city.name}**")
                st.markdown(
                    '<div style="font-size:2rem;font-weight:600;">'
                    f"{format_clock(local)}</div>",
                    unsafe_allow_html=True,
                )
                st.caption(f"{weekday_name(local)} ({format_offset(city, now)})")


st.title("Borderless Meeting Planner")
st.caption("Find a window where everybody is inside 09:00-17:00 local time.")

with st.sidebar:
    st.header("Cities")
    selected_ids = st.multiselect(
        "Add or remove cities",
        options=[city.id for city in CATALOG],
        format_func=lambda city_id: CATALOG_BY_ID[city_id].name,
        key="selected_cities",
    )
    st.caption(selection_caption(len(selected_ids)))

cities = [CATALOG_BY_ID[city_id] for city_id in selected_ids]
now = datetime.now(UTC)
total_hours = overlap_hours(cities, now)

metrics = st.columns(2)
metrics[0].metric("Cities", len(cities))
metrics[1].metric("Overlapping hours (next 7 days)", format_overlap_hours(total_hours))

if not cities:
    st.info(EMPTY_SELECTION_INFO)
else:
    if total_hours == 0:
        st.warning(NO_OVERLAP_INFO)

    st.subheader("Local clocks")
    render_clocks(cities)

    st.subheader("24-hour local view")
    st.markdown(_legend_html(), unsafe_allow_html=True)
    kinds_by_city = classify_cells(cities, now)
    for city in cities:
        st.markdown(f"**{row_label(city, now)}**")
        st.markdown(_cells_html(kinds_by_city[city.id]), unsafe_allow_html=True)
