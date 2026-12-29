import plotly.graph_objects as go
import streamlit as st

from common import BLUE, choose_counter, choose_year, features, setup, show
from src import forecast

setup("Two-week forecast test")
data = choose_year()
site = choose_counter(data)
daily = features.daily_passes(data.hourly[[site]])[site]


@st.cache_data(show_spinner="Scoring the forecast...")
def run(series):
    return forecast.score(series), forecast.ets_forecast(series)


scores, ahead = run(daily)
baseline, model = scores["repeat_last_week"], scores["weekly_model"]
st.subheader(data.names[site])
a, b, c = st.columns(3)
a.metric("Error, repeating last week", f"{baseline:,.0f} passes a day")
b.metric("Error, weekly model", f"{model:,.0f} passes a day")
c.metric("Verdict", "Model is better" if model < baseline else "Baseline is better")

recent = daily.iloc[-60:]
fig = go.Figure()
fig.add_scatter(
    x=ahead.index, y=ahead["upper"], mode="lines", line={"width": 0}, showlegend=False, hoverinfo="skip"
)
fig.add_scatter(
    x=ahead.index,
    y=ahead["lower"].clip(lower=0),
    mode="lines",
    fill="tonexty",
    line={"width": 0},
    name="80% interval",
    fillcolor="rgba(37,125,224,0.15)",
    hoverinfo="skip",
)
fig.add_scatter(x=recent.index, y=recent, name="Counted", mode="lines", line={"color": "#191919", "width": 2})
fig.add_scatter(
    x=ahead.index,
    y=ahead["forecast"],
    name="Forecast",
    mode="lines",
    line={"color": BLUE, "width": 2, "dash": "dash"},
)
fig.update_layout(yaxis_title="Passes per day")
show(fig)
st.caption(
    "This tests a method; it is not a live forecast, and the works-timing advice does not use it. Errors are averages "
    "over the last eight two-week periods of the year, each predicted using earlier days only. The model does not "
    "know about public holidays or weather."
)
