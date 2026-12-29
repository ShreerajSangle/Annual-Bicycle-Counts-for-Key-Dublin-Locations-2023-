import plotly.graph_objects as go
import streamlit as st

from common import choose_year, features, setup, show

setup("Data health")
st.write(
    "Counters go offline for roadworks and repairs. A missing hour is **not** zero cyclists, so it is left out, "
    "not filled in. A whole day of zeros is treated as a fault."
)
data = choose_year()
share = features.usable_share_by_month(data.hourly)
fig = go.Figure(
    go.Heatmap(
        z=100 * share.T,
        x=[f"{m:%b}" for m in share.index],
        y=[data.names[s] for s in share],
        zmin=0,
        zmax=100,
        colorscale="Blues",
        xgap=2,
        ygap=2,
        colorbar={"title": "Usable %"},
        hovertemplate="%{y}, %{x}<br>%{z:.0f}% of hours usable<extra></extra>",
    )
)
fig.update_yaxes(autorange="reversed")
fig.update_layout(height=480)
show(fig)
st.caption("Dark: reporting. Pale: offline, or reporting nothing but zeros.")
