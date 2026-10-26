import plotly.express as px
import streamlit as st

from common import core_ids, features, filtered, setup

setup("Daily and seasonal rhythms")
df = filtered()
core = core_ids(df)

prof = features.hour_weekday_profile(df, core)
prof.index = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
fig = px.imshow(
    prof, aspect="auto", color_continuous_scale="Teal", labels={"x": "Hour of day", "y": "", "color": "Trips"}
)
st.subheader("When do people cycle?")
st.plotly_chart(fig, width="stretch")

t = features.totals(df)
t = t[t["counter_id"].isin(core)].dropna(subset=["count"])
daily = features.daily_by_counter(df)
net = features.network_daily(daily, core).dropna()
monthly = net.groupby(net.index.to_period("M")).mean().rename("Avg trips per day").reset_index()
monthly["date"] = monthly["date"].dt.to_timestamp()
st.subheader("Seasonality")
st.plotly_chart(px.bar(monthly, x="date", y="Avg trips per day", labels={"date": ""}), width="stretch")

t = t.assign(
    kind=(t["timestamp"].dt.dayofweek >= 5).map({True: "Weekend", False: "Weekday"}),
    hour=t["timestamp"].dt.hour,
    day=t["timestamp"].dt.normalize(),
)
per_day = t.groupby(["kind", "hour", "day"], observed=True)["count"].sum().reset_index()
hourly = per_day.groupby(["kind", "hour"], observed=True)["count"].mean().reset_index()
st.subheader("Commuter peaks vs weekend leisure")
st.plotly_chart(
    px.line(
        hourly,
        x="hour",
        y="count",
        color="kind",
        labels={"count": "Avg trips per hour", "hour": "Hour", "kind": ""},
    ),
    width="stretch",
)
