import plotly.graph_objects as go
import streamlit as st

from common import BLUE, choose_counter, choose_year, features, setup, show

setup("Dublin cycle counts")
data = choose_year()
site = choose_counter(data)
daily = features.daily_passes(data.hourly[[site]])[site]
weekend = daily.index.day_of_week >= 5
weekday_mean, weekend_mean = daily[~weekend].mean(), daily[weekend].mean()
hours = features.weekday_hour_profile(data.hourly[site])

st.subheader(f"{data.names[site]}, {daily.index[0].year}")
a, b, c = st.columns(3)
a.metric("Average weekday", f"{weekday_mean:,.0f} passes")
b.metric("Average weekend day", f"{weekend_mean:,.0f} passes")
b.caption(f"{weekend_mean / weekday_mean - 1:+.0%} compared with a weekday")
c.metric("Busiest weekday hour", f"{hours.loc['Mon':'Fri'].mean().idxmax():02d}:00")

fig = go.Figure()
fig.add_scatter(x=daily.index, y=daily, name="Each day", line={"color": "#b9d5f5", "width": 1})
fig.add_scatter(
    x=daily.index,
    y=daily.rolling(7, min_periods=4).mean(),
    name="7-day average",
    line={"color": BLUE, "width": 2},
)
fig.update_layout(yaxis_title="Passes per day", hovermode="x unified")
show(fig)
st.caption(
    f"{len(data.accepted)} of {len(data.table)} counters passed the quality checks this year, so only those can "
    "be chosen. Counters are not added together, because one cyclist can pass several of them."
)
st.page_link("pages/1_Works_timing.py", label="When should works happen here?", icon="🚧")
