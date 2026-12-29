import plotly.graph_objects as go
import streamlit as st

from common import BLUE, COLOURS, choose_counter, choose_year, features, setup, show
from src import clean, windows

setup("Daily and seasonal rhythms")
data = choose_year()
site = choose_counter(data)
series = data.hourly[site]
st.subheader(data.names[site])

st.markdown("**By hour and type of day**")
profile = windows.hourly_profile(data.hourly, clean.load_holidays(), [site]).pivot(
    index="hour", columns="day_type", values=site
)
fig = go.Figure()
for option, colour in COLOURS.items():
    fig.add_scatter(x=profile.index, y=profile[option], name=option, line={"color": colour, "width": 2})
fig.add_vrect(x0=10, x1=16, fillcolor="#f1f1f1", line_width=0, layer="below")
fig.update_layout(hovermode="x unified", yaxis_title="Average passes per hour")
fig.update_xaxes(title="Hour starting (shaded: the 10:00 to 16:00 works window)", dtick=2)
show(fig)

left, right = st.columns(2)
with left:
    st.markdown("**By hour and day of the week**")
    week = features.weekday_hour_profile(series)
    heat = go.Figure(
        go.Heatmap(
            z=week,
            x=week.columns,
            y=week.index,
            colorscale="Blues",
            colorbar={"title": "Passes"},
            hovertemplate="%{y} %{x}:00<br>%{z:.0f} passes<extra></extra>",
        )
    )
    heat.update_yaxes(autorange="reversed")
    heat.update_xaxes(title="Hour starting")
    show(heat)
with right:
    st.markdown("**By month**")
    daily = features.daily_passes(data.hourly[[site]])[site]
    monthly = daily.groupby(daily.index.month).mean()
    bars = go.Figure(go.Bar(x=monthly.index, y=monthly, marker_color=BLUE))
    bars.update_traces(hovertemplate="%{y:,.0f} passes a day<extra></extra>")
    bars.update_layout(yaxis_title="Average passes per day", bargap=0.3)
    bars.update_xaxes(tickvals=list(range(1, 13)), ticktext=list("JFMAMJJASOND"))
    show(bars)
