import plotly.express as px
import streamlit as st

from common import core_ids, features, filtered, labels, setup

setup("Dublin cycling at a glance")
df = filtered()
core = core_ids(df)
names = labels()

daily = features.daily_by_counter(df)
net = features.network_daily(daily, core)
summary = features.counter_summary(df)
core_sum = summary[summary["counter_id"].isin(core)].sort_values("total", ascending=False)

total = int(net.sum())
top = core_sum.iloc[0]
weekday_avg = net[net.index.dayofweek < 5].mean()
weekend_avg = net[net.index.dayofweek >= 5].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Cycle trips counted", f"{total:,}", help="Sum of the always-reporting counters, one count per cyclist."
)
c2.metric(
    "Busiest counter", names[top["counter_id"]], f"{top['total'] / core_sum['total'].sum():.0%} of trips"
)
c3.metric("Avg weekday", f"{weekday_avg:,.0f}")
c4.metric("Avg weekend day", f"{weekend_avg:,.0f}", f"{weekend_avg / weekday_avg - 1:.0%} vs weekday")

st.caption(
    f"Based on {len(core)} counters that reported almost every hour. "
    "Counters that were offline are excluded, not counted as zero (see Data health)."
)

fig = px.line(
    net.reset_index(), x="date", y="network_total", labels={"date": "", "network_total": "Trips per day"}
)
fig.add_scatter(x=net.index, y=net.rolling(7, min_periods=4).mean(), name="7-day average", line={"width": 3})
fig.update_layout(legend={"orientation": "h", "y": 1.1}, margin={"t": 30})
st.plotly_chart(fig, width="stretch")

peak = features.hour_weekday_profile(df, core)
by_hour = peak.sum()
h1, h2 = by_hour.nlargest(2).index
st.markdown(
    f"**Takeaway:** volume peaks at **{h1:02d}:00** and **{h2:02d}:00**, the commute hours. "
    f"A weekend day sees about **{abs(weekend_avg / weekday_avg - 1):.0%} fewer** trips than a weekday."
)
