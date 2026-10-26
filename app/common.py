"""Shared loaders, filters and style for the Streamlit pages."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.io as pio
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cycling import features
from cycling.config import load_counters
from cycling.pipeline import load_hourly

ACCENT = "#0F766E"
pio.templates["cycling"] = pio.templates["plotly_white"].update(
    layout={"colorway": [ACCENT, "#D97706", "#475569", "#B91C1C", "#7C3AED"], "font": {"size": 13}}
)
pio.templates.default = "cycling"

ATTRIBUTION = "Contains data from Dublin City Council, licensed CC BY 4.0."


def setup(title: str) -> None:
    st.set_page_config(page_title=f"{title} | Dublin Cycling", page_icon="🚲", layout="wide")
    st.title(title)


@st.cache_data(ttl=3600, show_spinner="Loading data...")
def hourly() -> pd.DataFrame:
    return load_hourly()


@st.cache_data
def labels() -> dict[str, str]:
    return {c["id"]: c["label"] for c in load_counters()}


def data_through() -> str:
    return hourly()["timestamp"].max().strftime("%d %b %Y")


def filtered() -> pd.DataFrame:
    """Hourly data restricted by the sidebar date range."""
    df = hourly()
    lo, hi = df["timestamp"].min().date(), df["timestamp"].max().date()
    with st.sidebar:
        rng = st.date_input("Date range", (lo, hi), min_value=lo, max_value=hi)
        st.caption(f"{ATTRIBUTION}\n\nData through: {data_through()}")
    if isinstance(rng, tuple) and len(rng) == 2:
        lo, hi = rng
    return df[(df["timestamp"].dt.date >= lo) & (df["timestamp"].dt.date <= hi)]


def core_ids(df: pd.DataFrame) -> list[str]:
    return features.core_counters(hourly())
