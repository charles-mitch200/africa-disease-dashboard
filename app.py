import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Africa Disease Burden Dashboard", layout="wide")

# column: (label, unit, higher_is_better)
INDICATORS = {
    "tb_incidence": ("TB incidence", "new cases per 100,000", False),
    "tb_mortality": ("TB mortality (incl. HIV-positive)", "deaths per 100,000", False),
    "tb_treatment_coverage": ("TB treatment coverage", "% of estimated cases", True),
    "hiv_in_tb": ("HIV among new TB cases", "%", False),
    "malaria_mortality": ("Malaria mortality", "deaths per 100,000", False),
    "child_mortality": ("Under-five mortality", "deaths per 1,000 live births", False),
}


@st.cache_data
def load_data():
    return pd.read_csv("data.csv")


df = load_data()
countries = sorted(df.country.unique())

st.title("Africa Disease Burden Dashboard")
st.caption("TB, malaria and child mortality trends. Historical estimates: the latest year differs by indicator.")

key = st.sidebar.selectbox("Indicator", list(INDICATORS), format_func=lambda k: INDICATORS[k][0])
label, unit, higher_better = INDICATORS[key]
data = df.dropna(subset=[key])
first, last = int(data.year.min()), int(data.year.max())
year = st.sidebar.slider("Year", first, last, last, key=f"year_{key}")
focus = st.sidebar.selectbox("Focus country", countries, index=countries.index("Kenya"))
peers = st.sidebar.multiselect("Compare with", [c for c in countries if c != focus],
                               default=[c for c in ["Uganda", "Tanzania", "Ethiopia", "Rwanda"] if c != focus])

now = data[data.year == year]
row = now[now.country == focus]
st.subheader(f"{label}, {year} ({unit})")

a, b, c = st.columns(3)
if row.empty:
    a.metric(focus, "No data")
else:
    value = row[key].iloc[0]
    base = data[(data.country == focus) & (data.year == first)][key]
    change = None
    if len(base) and base.iloc[0] != 0 and year > first:
        change = f"{(value / base.iloc[0] - 1) * 100:+.0f}% since {first}"
    a.metric(focus, f"{value:,.1f}", change, delta_color="normal" if higher_better else "inverse")
    rank = int(now[key].rank(ascending=False, method="min")[row.index[0]])
    c.metric("Rank (1 = highest)", f"{rank} of {len(now)}")
b.metric("African median", f"{now[key].median():,.1f}")

left, right = st.columns([3, 2])
scale = "Blues" if higher_better else "OrRd"
fig_map = px.choropleth(now, locations="iso_code", color=key, hover_name="country",
                        color_continuous_scale=scale, labels={key: unit, "iso_code": "ISO code"})
fig_map.update_geos(scope="africa", showframe=False)
fig_map.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0), coloraxis_colorbar_title_text="")
left.markdown("**Geographic distribution**")
left.plotly_chart(fig_map)

top = now.nlargest(10, key).sort_values(key)
fig_bar = px.bar(top, x=key, y="country", orientation="h", labels={key: unit, "country": ""})
fig_bar.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0))
right.markdown("**10 highest values**")
right.plotly_chart(fig_bar)

st.markdown("**Trend over time**")
trend = data[data.country.isin([focus] + peers)]
fig_line = px.line(trend, x="year", y=key, color="country", markers=True,
                   labels={key: unit, "year": "Year", "country": ""})
st.plotly_chart(fig_line)

st.download_button("Download this indicator (CSV)",
                   data[["country", "iso_code", "year", key]].to_csv(index=False),
                   file_name=f"{key}.csv", mime="text/csv")

with st.expander("Data sources and limitations"):
    st.markdown("""
- TB: WHO Global Tuberculosis Report 2019 estimates (2000-2018).
- Malaria deaths: IHME Global Burden of Disease 2016 (1990-2016). Rates here are deaths divided by the WHO TB file's population, so they start in 2000.
- Under-five mortality: CME Info, 2018 release (shown from 1990 to 2017).
- All obtained from the Our World in Data `owid-datasets` repository.
- These are modelled estimates with uncertainty that is not shown here. Newer releases exist and should be used for current policy decisions.
""")
