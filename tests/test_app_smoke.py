"""Every dashboard page must open, in every year."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit", reason="needs app/requirements.txt")

from streamlit.testing.v1 import AppTest  # noqa: E402

APP = Path(__file__).resolve().parents[1] / "app"
PAGES = [APP / "Overview.py", *sorted((APP / "pages").glob("*.py"))]
COUNTERS = ["james_larkin_rd", "pebble_beach", "griffith_clare", "grove_road", "richmond_in", "richmond_out"]


@pytest.mark.parametrize("year", [2022, 2023, 2024, 2025])
@pytest.mark.parametrize("path", PAGES, ids=lambda p: p.stem)
def test_page_opens(path, year):
    page = AppTest.from_file(str(path), default_timeout=90)
    page.session_state["chosen_year"] = year
    page.run()
    assert not page.exception
    assert page.title


@pytest.mark.parametrize("counter", COUNTERS)
def test_works_timing_opens_for_every_counter(counter):
    page = AppTest.from_file(str(APP / "pages/1_Works_timing.py"), default_timeout=90)
    page.session_state["chosen_counter"] = counter
    page.run()
    assert not page.exception
    assert "None" not in [metric.value for metric in page.metric]
