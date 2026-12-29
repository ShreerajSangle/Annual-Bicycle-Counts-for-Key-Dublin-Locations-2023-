import plotly.graph_objects as go
import streamlit as st

from common import BLUE, ORANGE, choose_year, remembered, setup, show

setup("Direction of travel")
data = choose_year()

# Richmond Street has a separate counter for each direction. The others record both.
pairs = {}
if {"richmond_in", "richmond_out"} <= set(data.accepted):
    pairs["richmond"] = {"Inbound": data.hourly["richmond_in"], "Outbound": data.hourly["richmond_out"]}
for site in data.accepted:
    if site.startswith("richmond"):
        continue
    labels = [direction for s, direction in data.directions.columns if s == site]
    if len(labels) == 2:
        pairs[site] = {label: data.directions[(site, label)] for label in labels}

names = data.names | {"richmond": "Richmond St, inbound and outbound"}
choice = remembered("Location", list(pairs), "chosen_pair", "richmond", names.get)
kind = st.radio("Days", ["Weekdays", "Weekends"], horizontal=True)
st.subheader(names[choice])

fig, averages = go.Figure(), {}
for (label, series), colour in zip(pairs[choice].items(), [BLUE, ORANGE]):
    weekend = series.index.day_of_week >= 5
    series = series[weekend] if kind == "Weekends" else series[~weekend]
    hourly = series.groupby(series.index.hour).mean()
    averages[label] = hourly.sum()
    fig.add_scatter(x=hourly.index, y=hourly, name=label, line={"color": colour, "width": 2})
fig.update_layout(hovermode="x unified", yaxis_title="Average passes per hour")
fig.update_xaxes(title="Hour starting", dtick=2)
show(fig)
(first, x), (second, y) = averages.items()
st.write(f"Average on {kind.lower()}: **{first} {x:,.0f}**, **{second} {y:,.0f}** passes.")
if data.hourly.index[0].year == 2022:
    st.caption(
        "The 2022 file does not name Richmond Street's directions. They were inferred from the weekday peaks."
    )
st.caption("Counters that record only one direction are not listed.")
