from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app"
FILES = [APP / "Overview.py", *sorted((APP / "pages").glob("*.py"))]


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_page_renders_without_error(path):
    at = AppTest.from_file(str(path), default_timeout=90).run()
    assert not at.exception
