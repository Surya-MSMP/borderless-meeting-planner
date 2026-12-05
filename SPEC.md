# SPEC — Borderless Meeting Planner

Reference UI: `ui-design.jpg` (layout and copy authority). This document is the
semantics authority: numbers shown in the screenshot are placeholders and do not
override the rules below.

## 1. Overview

A Streamlit app that helps teams find a meeting window across time zones. The
user selects cities from a fixed catalog of 36; the app shows each city's local
clock, headline stats, and a 24-hour color view marking each city's working
hours (09:00–17:00 local) and the common overlap across all selected cities.

Stack: Python 3.13, Streamlit 1.66, pytest 9.1. No new dependencies beyond
`streamlit`, `pytest`, `tzdata` (already installed).

## 2. Feature requirements

### F1 — Sidebar city selection
- Sidebar header: `Cities`.
- Label: `Add or remove cities`. Implemented as a multiselect whose options are
  the 36 catalog `id`s, displaying `City.name`, chips with an ✕ remove control
  and a dropdown to add more (as in the mockup).
- Caption below it, exact string: `f"{n_selected} of {len(CATALOG)} cities selected"`
  (e.g. `2 of 36 cities selected`).
- Selection state lives in the multiselect widget (`key="selected_cities"`).

### F2 — Local clocks
- Section header: `Local clocks`.
- One column per selected city (max 4 per row, wrap with `st.columns`), each
  showing: city name, big time formatted `%H:%M:%S` in that city's zone, and
  caption `f"{weekday} ({offset})"` where `weekday` is the full English name
  (`%A`) — e.g. `Monday (UTC+0)`.
- Clocks tick every second via `@st.fragment(run_every="1s")` around only this
  section (built into Streamlit; no extra package).
- Offset label format: `UTC+0`, `UTC+1`, `UTC-5`, `UTC+8`, `UTC+5:30`
  (sign always present, `:MM` only when minutes ≠ 0), derived from
  `utcoffset()` at `now` (DST-aware).

### F3 — Stats
- Two `st.metric`s side by side, exact labels:
  - `Cities` → integer count of selected cities.
  - `Overlapping hours (next 7 days)` → `f"{overlap_hours:.1f} h"` (e.g. `5.0 h`).

### F4 — 24-hour local view
- Section header: `24-hour local view`.
- Legend of three colored chips, exact labels: `Working hours`,
  `Common overlap`, `Non-overlap hours`.
- One row per selected city with label (exact format):
  `f"{name} — {local_date:%a %Y-%m-%d} local · green = overlap"`
  where `local_date` is the city's own local calendar date at page-run `now`
  (rows for different cities may therefore show different dates).
- The row renders 24 cells `00`…`23` (that city's local hours), colored per
  `classify_cells()` (Section 4):
  - `overlap` → green `#8FCB94`
  - `working` (in window but not overlap) → blue `#A9C9EC`
  - `off` → gray `#EFEFEF`
- Cells are rendered as a single flex-row HTML block per city
  (`st.markdown(..., unsafe_allow_html=True)`), cell label = zero-padded hour,
  text color `#1F2937`.

### F5 — Empty / zero states (exact strings)
- No city selected: stats show `Cities` = `0`, overlap = `0.0 h`; Local clocks
  and 24-hour view are replaced by
  `st.info("Add at least one city to see clocks and the 24-hour view.")`.
- ≥1 city and overlap = 0: metric shows `0.0 h` and
  `st.warning("No common 09:00-17:00 window in the next 7 days.")`.

### Page chrome (exact strings from mockup)
- Title: `Borderless Meeting Planner`
- Subtitle (caption): `Find a window where everybody is inside 09:00-17:00 local time.`
- Stats, view rows, and overlap are computed from a page-level `now` captured
  once per run; only the clocks fragment re-runs on a timer. UI labels must not
  change between page runs (keeps tests deterministic).

## 3. Data structures and modules

```text
meeting planner/
├── app.py                 # Streamlit entrypoint (UI only)
├── planner/
│   ├── __init__.py
│   ├── cities.py          # City + CATALOG (36 entries)
│   ├── clocks.py          # local_now, format_clock, format_offset, weekday_name
│   └── overlap.py         # is_working, overlap_intervals, overlap_hours, classify_cells
├── tests/
│   ├── test_catalog.py
│   ├── test_overlap.py
│   ├── test_clocks.py
│   └── test_app.py        # streamlit.testing.v1.AppTest
├── requirements.txt       # streamlit==1.66.0, pytest==9.1.1, tzdata==2026.5
├── ui-design.jpg
└── AGENTS.md
```

```python
@dataclass(frozen=True)
class City:
    id: str      # unique ASCII slug, e.g. "sao-paulo" (multiselect value)
    name: str    # display name, e.g. "São Paulo"
    tz: str      # IANA key, e.g. "America/Sao_Paulo"

CATALOG: tuple[City, ...]  # exactly 36, in the order below
```

### CATALOG (exactly 36)

| # | id | name | tz | | # | id | name | tz |
|--:|---|---|---|---|--:|---|---|---|
| 1 | london | London | Europe/London | | 19 | lagos | Lagos | Africa/Lagos |
| 2 | bali | Bali | Asia/Makassar | | 20 | nairobi | Nairobi | Africa/Nairobi |
| 3 | new-york | New York | America/New_York | | 21 | johannesburg | Johannesburg | Africa/Johannesburg |
| 4 | tokyo | Tokyo | Asia/Tokyo | | 22 | tel-aviv | Tel Aviv | Asia/Jerusalem |
| 5 | sydney | Sydney | Australia/Sydney | | 23 | karachi | Karachi | Asia/Karachi |
| 6 | singapore | Singapore | Asia/Singapore | | 24 | mumbai | Mumbai | Asia/Kolkata |
| 7 | dubai | Dubai | Asia/Dubai | | 25 | delhi | Delhi | Asia/Kolkata |
| 8 | paris | Paris | Europe/Paris | | 26 | dhaka | Dhaka | Asia/Dhaka |
| 9 | berlin | Berlin | Europe/Berlin | | 27 | bangkok | Bangkok | Asia/Bangkok |
| 10 | madrid | Madrid | Europe/Madrid | | 28 | jakarta | Jakarta | Asia/Jakarta |
| 11 | rome | Rome | Europe/Rome | | 29 | manila | Manila | Asia/Manila |
| 12 | amsterdam | Amsterdam | Europe/Amsterdam | | 30 | hong-kong | Hong Kong | Asia/Hong_Kong |
| 13 | zurich | Zurich | Europe/Zurich | | 31 | shanghai | Shanghai | Asia/Shanghai |
| 14 | stockholm | Stockholm | Europe/Stockholm | | 32 | seoul | Seoul | Asia/Seoul |
| 15 | warsaw | Warsaw | Europe/Warsaw | | 33 | sao-paulo | São Paulo | America/Sao_Paulo |
| 16 | istanbul | Istanbul | Europe/Istanbul | | 34 | buenos-aires | Buenos Aires | America/Argentina/Buenos_Aires |
| 17 | moscow | Moscow | Europe/Moscow | | 35 | mexico-city | Mexico City | America/Mexico_City |
| 18 | cairo | Cairo | Africa/Cairo | | 36 | los-angeles | Los Angeles | America/Los_Angeles |

Notes: two cities may share a tz (`mumbai`/`delhi` → Asia/Kolkata); `Bali` maps
to `Asia/Makassar` (WITA, UTC+8). All ids/names unique.

### Pure-logic API (no Streamlit imports; `now` always injectable)

```python
def is_working(city: City, t: datetime) -> bool          # 9 <= local hour < 17
def overlap_intervals(cities, now) -> list[tuple[datetime, datetime]]
    # sorted, merged, UTC, clipped to [now_utc, now_utc + 7 days), [] if no cities
def overlap_hours(cities, now) -> float                  # sum of durations in hours
def classify_cells(city: City, now) -> list[CellKind]    # len == 24, values
    # "off" | "working" | "overlap" for the city's local date containing `now`
```

`overlap_hours([])` == `0.0`. `overlap_intervals` returns exact UTC half-open
intervals (no float rounding); rounding to one decimal happens only at display.

## 4. Semantics (normative)

- **Working window**: for any instant `t`, a city is *working* iff its local
  wall-clock time at `t` is in `[09:00, 17:00)` — every calendar day, weekends
  included. Converted to UTC with `zoneinfo` (DST-aware; requires `tzdata`).
- **Period**: `P = [now_utc, now_utc + timedelta(days=7))` — a fixed 7×24 h
  span computed in UTC (do not do wall-clock `+ 7 days` on a local datetime).
- **Overlap**: `O = P ∩ ⋂_c {t : c is working at t}` over all selected cities.
  `overlap_hours` = measure(O)/3600. Adding a city can only shrink `O`.
- **Cell rule**: for hour cell `h` (local interval `[h:00, h+1:00)` on the
  city's local date): `overlap` iff its intersection with `O` has positive
  duration; else `working` iff `9 <= h <= 16`; else `off`.
  (Working cells are always exactly 09–16 regardless of UTC offset.)

## 5. Acceptance criteria (example test cases)

All logic tests inject a pinned `now` so DST can never make them flaky.
Assertion style is illustrative; implement as ordinary pytest tests.

| # | Given (pinned `now`) | When | Then |
|---|---|---|---|
| T1 | — | inspect `CATALOG` | `len == 36`; ids and names unique; every `tz` resolves via `ZoneInfo` |
| T2 | `now = 2026-01-05T09:00+00:00` | run app with `selected = [london, bali]` | sidebar caption is exactly `2 of 36 cities selected` |
| T3 | `now = 2026-01-05T09:00 Europe/London` (GMT), cities = `[london]` | `overlap_hours`, `classify_cells` | `== 56.0`; cells 09–16 all `overlap`, rest `off`; row label `London — Mon 2026-01-05 local · green = overlap` |
| T4 | same `now`, cities = `[london, new-york]` | `overlap_hours`, `classify_cells` | `== 21.0` (7 × 3 h, windows 14:00–17:00Z); London cells: 14–16 `overlap`, 09–13 `working`; NY cells: 09–11 `overlap`, 12–16 `working` |
| T5 | same `now`, cities = `[london, bali]` | `overlap_hours`, `overlap_intervals` | `== 0.0`; `== []`; `classify_cells` has zero `overlap` cells |
| T6 | `now = 2026-07-06T09:00 Europe/London` (BST), cities = `[london, bali]` | `overlap_hours` | `== 7.0` (daily 08:00–09:00Z) — proves DST handling differs from T5 |
| T7 | `now = 2026-01-05T09:00 Europe/London`, cities = `[london, new-york, bali]` | `overlap_hours` | `== 0.0` — adding a city never increases overlap (T4 → T7) |
| T8 | `now` pinned, `selected = []` | render app | `Cities` metric `0`, overlap `0.0 h`, info text `Add at least one city to see clocks and the 24-hour view.`; no clock/row sections |
| T9 | fixed instants | `format_clock`, `format_offset`, `weekday_name` | `16:22:21` for `%H:%M:%S`; offsets: `Europe/London` Jan → `UTC+0`, Jul → `UTC+1`, `America/New_York` Jan → `UTC-5`, `Asia/Kolkata` → `UTC+5:30`; weekday is full English (`Monday`) |
| T10 | `now = 2026-01-05T20:00+00:00`, cities = `[bali]` | row label | `Bali — Tue 2026-01-06 local · green = overlap` (city-local date, not UTC date) |
| T11 | `AppTest.from_file("app.py")`, `selected = [london, bali]` | render | title `Borderless Meeting Planner`; subtitle `Find a window where everybody is inside 09:00-17:00 local time.`; metric labels `Cities` and `Overlapping hours (next 7 days)`; overlap value matches `^\d+\.\d h$`; subheaders `Local clocks` and `24-hour local view`; legend labels `Working hours`, `Common overlap`, `Non-overlap hours` present; caption `2 of 36 cities selected` |
| T12 | `AppTest`, `selected = [london]` | add `new-york` to the multiselect, rerun | caption `1 of 36 cities selected` → `2 of 36 cities selected`; `Cities` metric `1` → `2`; overlap metric still matches `^\d+\.\d h$` |

Complementing the table, UI tests must assert only deterministic strings and
widget values (never the live clock or the real-`now` overlap number);
numeric behavior belongs to pure-logic tests with injected `now`.

## 6. Non-goals

No persistence or URL sharing; no custom working hours or weekday filtering;
no cities beyond the catalog; no i18n (English copy only); no mobile-specific
layout; no backend/ASGI service (Streamlit only).

## 7. Dev commands

- Run: `.venv\Scripts\streamlit run app.py`
- Test: `.venv\Scripts\pytest`
- Install (from scratch): `.venv\Scripts\pip install -r requirements.txt`
  (`tzdata` is required on Windows for `zoneinfo`.)
