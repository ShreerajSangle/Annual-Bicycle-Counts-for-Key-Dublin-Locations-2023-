import plotly.express as px
import streamlit as st

from common import filtered, labels, setup

setup("Data health")
st.write(
    "Counters go offline for roadworks and repairs. A missing hour is **not** a zero, so it is tracked here "
    "and excluded from totals instead of being filled with 0."
)
df = filtered()
names = labels()
t = df[df["level"] == "total"].copy()
t["month"] = t["timestamp"].dt.to_period("M").dt.to_timestamp()
cov = (
    t.groupby(["counter_id", "month"], observed=True)["count"].apply(lambda s: s.notna().mean()).reset_index()
)
cov["Counter"] = cov["counter_id"].astype(str).map(names)
grid = cov.pivot(index="Counter", columns="month", values="count")
grid.columns = [c.strftime("%b %Y") for c in grid.columns]
st.plotly_chart(
    px.imshow(
        grid,
        aspect="auto",
        zmin=0,
        zmax=1,
        color_continuous_scale="Teal",
        labels={"color": "Share of hours reported"},
    ),
    width="stretch",
)
st.caption(
    "Dark = reporting; pale = offline. Counters that report only zeros (Drumcondra Outbound, North Strand N/B) "
    "show full coverage here but are flagged on the Counters page."
)
