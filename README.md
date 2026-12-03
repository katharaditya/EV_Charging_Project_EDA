# ⚡ EV Charging Sessions in India — Streamlit Dashboard

Interactive version of the EDA notebook: same cleaning, same analyses, organised into pages.

## Run it (3 steps)
1. Put your real dataset **`eda_ev_charging_dataset.csv`** in this folder (next to `app.py`) — or skip this and upload it from the sidebar.
2. Install packages:  `pip install -r requirements.txt`
3. Start the app:  `streamlit run app.py`   → opens at http://localhost:8501

## Files
| File | What it does |
|---|---|
| `app.py` | The frontend: pages, filters, charts (Streamlit + Plotly) |
| `data_utils.py` | The "backend": loads the CSV and cleans it exactly like the notebook |
| `make_sample_data.py` | Makes fake test data in `data/` (only for trying the app without the real CSV) |
| `.streamlit/config.toml` | Dark theme + upload limit |

## Pages
- **Overview** – KPIs, monthly trend, status donut, top cities, vehicles, hourly demand
- **Data Quality** – duplicates, missing values, invalid values, IQR outliers, class balance
- **Univariate** – numerical (histogram + box, log scale, clip tail), categorical, time
- **Bivariate** – the 10 notebook analyses + a custom explorer (pick any 2 variables)
- **Multivariate** – the 8 notebook analyses + a custom 3-variable explorer
- **Pivot Tables** – 10 ready-made pivots + a build-your-own pivot, CSV download
- **Insights** – live insights from current filters + the notebook's conclusions

Sidebar filters (year, region, city, vehicle, charger, status) update every page.

## Cleaning steps (identical to the notebook)
Convert `session_date` → drop duplicates → median for numeric NaNs / mode for categorical NaNs →
`end_soc_percent > 100` and negative `energy_consumed_kWh` become NaN, then median → add year/month/day/quarter columns.
