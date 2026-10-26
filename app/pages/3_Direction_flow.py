import plotly.express as px
import streamlit as st

from common import filtered, setup

setup("Direction of travel")
df = filtered()

OPTIONS = {
    "Richmond St: inbound vs outbound": (
        "total",
        [("richmond_inbound", "total", "Inbound"), ("richmond_outbound", "total", "Outbound")],
    ),
    "Grove Road: in vs out": ("direction", [("grove_road", "in", "In"), ("grove_road", "out", "Out")]),
    "Clontarf James Larkin Rd: west vs east": (
        "direction",
        [("clontarf_james_larkin", "west", "West"), ("clontarf_james_larkin", "east", "East")],
    ),
    "Clontarf Pebble Beach: west vs east": (
        "direction",
        [("clontarf_pebble_beach", "west", "West"), ("clontarf_pebble_beach", "east", "East")],
    ),
}
choice = st.selectbox("Corridor", list(OPTIONS))
level, series = OPTIONS[choice]
day_type = st.radio("Days", ["Weekdays", "Weekends"], horizontal=True)

d = df[df["level"] == level].dropna(subset=["count"])
d = d[(d["timestamp"].dt.dayofweek < 5) == (day_type == "Weekdays")]
frames, totals = [], {}
for cid, direction, label in series:
    x = d[(d["counter_id"] == cid) & (d["direction"] == direction)].copy()
    totals[label] = x["count"].sum()
    x["hour"] = x["timestamp"].dt.hour
    x = x.groupby("hour")["count"].mean().reset_index()
    x["Direction"] = label
    frames.append(x)
import pandas as pd

plot = pd.concat(frames)
st.plotly_chart(
    px.line(
        plot, x="hour", y="count", color="Direction", labels={"count": "Avg trips per hour", "hour": "Hour"}
    ),
    width="stretch",
)
a, b = list(totals.items())
st.markdown(
    f"Over the selected period: **{a[0]} {a[1]:,.0f}** vs **{b[0]} {b[1]:,.0f}** "
    f"({a[1] / b[1] - 1:+.0%} for {a[0].lower()}). The hourly shape shows the tidal commute flow."
)
