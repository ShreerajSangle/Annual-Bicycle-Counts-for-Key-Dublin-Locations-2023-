import plotly.graph_objects as go
import streamlit as st

from common import core_ids, features, hourly, setup
from cycling import forecast

setup("14-day forecast")
df = hourly()
core = core_ids(df)
net = features.network_daily(features.daily_by_counter(df), core)

HORIZON = 14


@st.cache_data(show_spinner="Scoring models...")
def run(series):
    return forecast.rolling_origin_eval(series, horizon=HORIZON), forecast.ets_forecast(series, HORIZON)


scores, fc = run(net)
recent = net.iloc[-90:]
fig = go.Figure()
fig.add_scatter(x=recent.index, y=recent, name="Actual", mode="lines")
fig.add_scatter(
    x=fc.index, y=fc["upper"], mode="lines", line={"width": 0}, showlegend=False, hoverinfo="skip"
)
fig.add_scatter(
    x=fc.index,
    y=fc["lower"],
    fill="tonexty",
    line={"width": 0},
    name="80% interval",
    fillcolor="rgba(15,118,110,0.18)",
    hoverinfo="skip",
)
fig.add_scatter(x=fc.index, y=fc["forecast"], name="Forecast", mode="lines", line={"dash": "dash"})
fig.update_layout(yaxis_title="Trips per day", legend={"orientation": "h", "y": 1.1})
st.plotly_chart(fig, width="stretch")

st.subheader("How good is it, really?")
scores = scores.rename(columns={"model": "Model", "mae": "MAE (trips/day)", "mape": "MAPE %"}).round(1)
st.dataframe(scores, hide_index=True, width="stretch")
st.caption(
    "Scored out-of-sample over several 14-day windows (rolling origin, newest data last) against a "
    "seasonal-naive baseline that repeats last week. A model is only useful if it beats that baseline. "
    "With one year of data it cannot learn yearly seasonality or bank holidays, and weather is not used yet."
)
