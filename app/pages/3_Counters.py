import plotly.graph_objects as go
import streamlit as st

from common import BLUE, ORANGE, choose_year, features, setup, show

setup("Counter comparison")
data = choose_year()
table = data.table.copy()
table["per_day"] = features.daily_passes(data.hourly).mean()
usable = table[table["status"] != "rejected"].sort_values("per_day")

fig = go.Figure()
for status, colour, label in [("accepted", BLUE, "Accepted"), ("part-year", ORANGE, "Part of the year only")]:
    rows = usable[usable["status"] == status]
    fig.add_bar(x=rows["per_day"], y=rows["site_name"], orientation="h", name=label, marker_color=colour)
fig.update_traces(texttemplate="%{x:,.0f}", textposition="outside", cliponaxis=False, hoverinfo="skip")
fig.update_layout(xaxis_title="Average passes on days with complete data", bargap=0.35, height=460)
fig.update_yaxes(categoryorder="array", categoryarray=list(usable["site_name"]))
show(fig)
st.caption(
    "Do not compare a part-year counter with the others: its average covers different months. "
    "Rejected counters are left out of the chart."
)
st.table(
    table[["site_name", "status", "reason", "usable_hours_pct"]]
    .assign(usable_hours_pct=table["usable_hours_pct"].map("{:.0f}%".format))
    .rename(
        columns={
            "site_name": "Counter",
            "status": "Status",
            "reason": "Why",
            "usable_hours_pct": "Usable hours",
        }
    )
    .set_index("Counter")
)
