from datetime import datetime, timezone

from streamlit.testing.v1 import AppTest

from logic import CATALOG_BY_ID, overlap_hours

APP_PATH = "app.py"


def test_zero_overlap_cities_show_warning():
    assert overlap_hours(
        [CATALOG_BY_ID["tokyo"], CATALOG_BY_ID["london"]], datetime.now(timezone.utc)
    ) == 0.0

    at = AppTest.from_file(APP_PATH, default_timeout=30)
    at.run()
    assert not at.exception
    at.sidebar.multiselect[0].set_value(["tokyo", "london"])
    at.run()
    assert not at.exception, at.exception

    assert at.metric[1].value == "0.0 h"
    assert len(at.warning) == 1
    assert at.warning[0].value == "No common 09:00-17:00 window in the next 7 days."
