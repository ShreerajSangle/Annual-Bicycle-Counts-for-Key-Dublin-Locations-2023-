"""Shared loading, sidebar choices and chart style for the dashboard pages."""

import sys
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import clean, features  # noqa: E402

# The same colours as the charts in the brief.
COLOURS = {"Weekday": "#257de0", "Saturday": "#f47230", "Sunday": "#00b894"}
BLUE, ORANGE = "#257de0", "#f47230"
YEARS = sorted(clean.RAW_FILES)

pio.templates["cycling"] = go.layout.Template(
    layout={
        "colorway": [BLUE, ORANGE],
        "font": {"size": 14, "color": "#191919"},
        "margin": {"t": 40, "l": 10, "r": 10, "b": 10},
        "legend": {"orientation": "h", "y": 1.12, "title": {"text": ""}},
        "xaxis": {"gridcolor": "#e4e4e4", "zeroline": False, "automargin": True, "title": {"standoff": 12}},
        "yaxis": {
            "gridcolor": "#e4e4e4",
            "zeroline": False,
            "rangemode": "tozero",
            "automargin": True,
            "title": {"standoff": 12},
        },
        "plot_bgcolor": "white",
        "paper_bgcolor": "white",
    }
)
pio.templates.default = "cycling"


def setup(title):
    st.set_page_config(page_title=f"{title} | Dublin cycle counts", page_icon="🚲", layout="wide")
    st.title(title)
    st.sidebar.caption(
        "Contains data from Dublin City Council and the National Transport Authority, CC BY 4.0. "
        "An independent project, not an official service."
    )


@st.cache_data(show_spinner="Loading counts...")
def load(year):
    return features.load_year(year)


def remembered(label, options, key, default, names=str):
    """A sidebar choice that is kept when the reader moves to another page."""
    current = st.session_state.get(key, default)
    index = options.index(current) if current in options else 0
    choice = st.sidebar.selectbox(label, options, index=index, format_func=names)
    st.session_state[key] = choice
    return choice


def choose_year():
    return load(remembered("Year", YEARS, "chosen_year", clean.BASE_YEAR))


def choose_counter(data, options=None):
    options = data.accepted if options is None else options
    return remembered("Counter", options, "chosen_counter", "grove_road", data.names.get)


def show(fig):
    st.plotly_chart(fig, width="stretch", theme=None)
