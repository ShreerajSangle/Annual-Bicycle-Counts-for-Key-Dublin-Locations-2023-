import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from common import COLOURS, ROOT, remembered, setup, show
from src import years

setup("When should works happen?")
OUT = ROOT / "outputs"
base = pd.read_csv(OUT / "timing_table.csv")
checks = pd.read_csv(OUT / "year_check.csv", keep_default_na=False, na_values={"weekday_passes": ""})
standing = pd.read_csv(OUT / "year_standing.csv").set_index("site_id")["standing"]
advice = years.consistent_advice(base, checks).set_index("site_id")
names = base.set_index("site_id")["site_name"]

site = remembered("Counter", list(names.index), "chosen_counter", "grove_road", names.get)
row = advice.loc[site]
st.write(
    "Daytime works between 10:00 and 16:00, compared by how many cyclists would pass. "
    "Public holidays are left out."
)
st.subheader(names[site])
a, b, c = st.columns(3)
a.metric("Quietest in every year tested", row["quietest_every_year"] or "None")
b.metric("Clearly busier every year", row["busier_every_year"] or "None")
c.metric("Evidence", standing[site], help="Firm: the 2023 advice was identical in at least two other years.")

tested = checks[(checks["site_id"] == site) & (checks["label"] != years.NOT_TESTABLE)]
found = pd.concat([base[base["site_id"] == site].assign(year=2023), tested]).sort_values("year")
fig = go.Figure()
for option, colour in COLOURS.items():
    values = found[f"{option.lower()}_passes"].astype(float)
    fig.add_bar(
        x=found["year"].astype(str),
        y=values,
        name=option,
        marker_color=colour,
        text=values.round(),
        textposition="outside",
    )
fig.update_traces(texttemplate="%{text:.0f}", hovertemplate="%{y:.0f} passes", cliponaxis=False)
fig.update_layout(
    barmode="group", bargap=0.35, bargroupgap=0.06, yaxis_title="Average passes, 10:00 to 16:00"
)
fig.update_xaxes(type="category")
show(fig)

missing = checks[(checks["site_id"] == site) & (checks["label"] == years.NOT_TESTABLE)]
for gap in missing.itertuples():
    st.caption(f"{gap.year} could not be tested: {gap.reason[0].lower() + gap.reason[1:]}.")
st.info(
    "**No counter on your route?** This data cannot say which day is quietest. Of the three blanket rules, "
    "weekdays had the smallest worst case at the counters tested.",
    icon="ℹ️",
)
st.caption(
    "“Clearly busier” means the quietest option would cut passes by at least 10%, and the gap is unlikely to be chance. "
    "Exposure counts passes, not people, delay or danger. Permitted working hours are not covered."
)
