import plotly.express as px
import streamlit as st

from common import features, filtered, labels, setup

setup("Counter comparison")
df = filtered()
names = labels()
s = features.counter_summary(df)
s["Counter"] = s["counter_id"].astype(str).map(names)
s = s.sort_values("total", ascending=False)
s["Status"] = s.apply(
    lambda r: (
        "No data"
        if r["reported_hours"] == 0
        else "Reports zero only"
        if r["total"] == 0
        else "Partial"
        if r["coverage"] < 0.95
        else "OK"
    ),
    axis=1,
)

st.plotly_chart(
    px.bar(
        s,
        x="total",
        y="Counter",
        color="Status",
        orientation="h",
        labels={"total": "Trips counted", "Counter": ""},
        color_discrete_map={
            "OK": "#0F766E",
            "Partial": "#D97706",
            "Reports zero only": "#94A3B8",
            "No data": "#CBD5E1",
        },
    ),
    width="stretch",
)
st.dataframe(
    s[["Counter", "Status", "total", "coverage", "last_reported"]].rename(
        columns={"total": "Trips", "coverage": "Coverage", "last_reported": "Last reported"}
    ),
    hide_index=True,
    column_config={"Coverage": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1)},
    width="stretch",
)
st.caption("A map view needs counter coordinates from the DCC location file; it is not added yet.")
