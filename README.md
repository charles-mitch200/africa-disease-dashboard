# Africa Disease Burden Dashboard

Interactive dashboard of TB, malaria mortality and under-five mortality across 53 African countries,
with a choropleth map, country ranking, peer comparison and CSV download.

**Live app:** add your Streamlit link here

**Tools:** Python, pandas, Plotly, Streamlit

**Data:** WHO Global TB Report 2019 (2000-2018), IHME GBD 2016 malaria deaths (1990-2016), CME Info under-five
mortality (2018 release), via Our World in Data `owid-datasets`. These are historical modelled estimates.

**Data preparation:** merged by country and year, filtered to African countries, and malaria deaths converted
to rates per 100,000 using the WHO TB population estimates.

Run locally: `pip install -r requirements.txt` then `streamlit run app.py`
