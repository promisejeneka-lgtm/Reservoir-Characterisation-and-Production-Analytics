# Reservoir Characterisation & Production Analytics

An educational data analytics project that links reservoir properties (porosity, permeability, fluid saturation, pressure) to production performance across 12 hypothetical oil wells.

> **Disclaimer:** The dataset is synthetic. This project is for educational analysis only. It is not a validated reservoir simulation, history match, reserves estimate or engineering design basis. Forecasts are illustrative curve fits.

## Tools
Microsoft Excel, Power Query, Power BI, DAX, Python (pandas, NumPy, SciPy, Matplotlib)

## Dataset
- 12 hypothetical wells, 24 months each (Jan 2024 to Dec 2025), 288 records after cleaning
- 17 columns: porosity, permeability, Sw / Sg / So, initial and monthly pressure, oil / water / gas rates, monthly and cumulative oil, water cut, assumed OOIP
- Raw file: 291 records. See `data_cleaning_log.md` for the 5 issues found and fixed.

## Workflow
1. Understand each column and its engineering meaning (`data_dictionary.csv`)
2. Inspect and clean in Excel and Power Query (`data_cleaning_log.md`)
3. Engineering calculations in DAX (`dax_measures.txt`): pressure drop, pressure depletion %, recovery factor, GOR, endpoint rate decline %, water cut
4. Interactive Power BI dashboard (6 pages: Home, Executive Overview, Reservoir Properties, Pressure & Depletion, Production Analytics, and a drill-through Well Details page)
5. Python analysis (`reservoir_analysis.py`): correlations, Arps hyperbolic decline fits, 12-month forecast
6. Documentation and publication on GitHub

## Dashboard pages
| Page | What it shows |
|---|---|
| 00 Home | Project introduction, dataset summary, navigation |
| 01 Executive Overview | Cumulative oil, recovery factor, pressure, water cut, field production trend, well ranking |
| 02 Reservoir Properties | Porosity, permeability, fluid saturation, permeability vs initial oil rate, property summary |
| 03 Pressure & Depletion | Initial vs latest pressure, depletion by well, pressure vs cumulative oil |
| 04 Production Analytics | Oil and water rates (STB/d), gas rate (Mscf/d) in its own chart, water cut trend, GOR trend, well comparison |
| 05 Well Details | Hidden drill-through page for one well (properties, pressure, production trends) |

Design: dark petroleum theme (navy `#142B35`, teal `#203F46`). Oil is gold, gas copper, water blue, pressure sage, porosity sand and permeability lavender. Screenshots are in `screenshots/`.

## Repository contents
| File | Purpose |
|---|---|
| `reservoir_production_raw.csv` | Original synthetic dataset (unchanged) |
| `reservoir_production_clean.csv` | Cleaned dataset (288 records) |
| `data_dictionary.csv` | Column names, units, meaning |
| `data_cleaning_log.md` | Issues found and actions taken |
| `dax_measures.txt` | Power BI calculated columns and measures |
| `reservoir_analysis.py` | Python analysis script |
| `well_summary.csv` | Well-level summary used to cross-check the Power BI measures |
| `decline_fit_parameters.csv`, `forecast_12_months.csv`, `decline_forecast.png` | Illustrative Arps decline fits and 12-month forecast (not validated, not reserves) |
| `*.png` | Charts from the Python analysis |
| `Reservoir_Deep_Earth_Theme.json` | Power BI theme (colours, fonts, panel style) |
| `images/` | Header banner, logo and navigation icons used in the report (AI-generated artwork) |
| `screenshots/` | Dashboard page screenshots |
| `Reservoir_Characterisation_Production_Analytics.pbix` | Power BI report (add yours) |

## Key observations (synthetic data)
- Permeability (log scale) is strongly related to the initial oil rate across the 12 wells (RÂ² about 0.93). This relationship was built into the synthetic data, so it demonstrates the method rather than a field discovery.
- Oil rates decline by roughly 60 to 75% over 24 months in every well, while recovery factors stay low (about 1.9 to 3.3% of OOIP).
- Reservoir pressure declines by about 7 to 12% of initial pressure over 24 months, with water cut rising in all wells.
- At field level, total oil rate falls from about 5,063 STB/d in Month 1 to about 1,678 STB/d in Month 24, while water cut rises from about 5% to about 56%.

## Power BI notes
- Dashboard decline (Rate Decline %) is an endpoint comparison of Month 1 vs Month 24. The Arps fits in the Python script are separate and illustrative.
- Latest pressure uses each well's last non-blank reading. Five pressure readings are missing across four wells (W-08 twice, W-10, W-11, W-12).
- Use `Overall GOR scf/STB` for GOR cards and trends, and average (not sum) saturation, porosity and permeability in charts.
- Field rate measures (`Avg Field Oil/Gas/Water Rate`) give the field total in a monthly chart and the 24-month average in a card, so rates are never summed across months.
- Missing pressure readings are shown as gaps in the pressure trend and are not filled in.
  
## Validation

Power BI results were cross-checked against an independent Python calculation:

- Cumulative oil, recovery factor and rate decline for all 12 wells matched between Power BI and `well_summary.csv` (within rounding).
- Final-month water cut matched the Python values.
- Saturation check: Sw + Sg + So = 100% for all 288 records.
- A hand calculation for W-05 (recovery factor about 3.34%) agreed with both.
  
## Limitations
- Synthetic data with simplified relationships; no real geology, fluid properties or well interference.
- 12 wells is too few for statistical conclusions.
- Decline curves and the 12-month forecast are illustrative. They are fitted to rate history only and are not reserves estimates.
