# Data Cleaning Log

**Project:** Reservoir Characterisation & Production Analytics
**Dataset:** `reservoir_production_raw.csv`
**Tools:** Microsoft Excel (inspection), Power BI Power Query (cleaning)

> **Disclaimer:** The dataset is synthetic and was created for educational analysis. It is not a validated reservoir simulation, history match, reserves estimate or engineering design basis.

## 1. Dataset overview

| Item | Raw file | Cleaned file |
|---|---|---|
| Records | 291 | 288 |
| Columns | 17 | 17 |
| Wells | 12 hypothetical wells (W-01 to W-12) | 12 |
| Period | 24 months per well (Jan 2024 to Dec 2025) | 24 months per well |

The expected size is 12 wells x 24 months = 288 records.

## 2. Issues found and actions taken

| # | Issue | Where | Action | Reason |
|---|---|---|---|---|
| 1 | Exact duplicate rows (3) | W-01 (30 Apr 2025), W-04 (28 Feb 2025), W-10 (31 Aug 2025) | Removed | A well can only have one record per month. Duplicates would double-count that month's production in totals. |
| 2 | Inconsistent capitalisation in Well_ID | `w-03`, 30 Apr 2025 | Converted to uppercase (`W-03`) | Without the fix, this row would be treated as a different well and left out of W-03's totals. |
| 3 | Hidden leading space in Well_ID | ` W-07`, 31 Jul 2025 | Trimmed (`W-07`) | Same reason as issue 2. |
| 4 | Unit inconsistency in Porosity_pct | W-11, 31 Oct 2025, value `0.225` | Replaced with `22.5` | Value was entered as a fraction instead of a percentage. All other W-11 rows show 22.5, and the column scale is 9 to 26. |
| 5 | Blank values in Pressure_psi (5) | W-10 (31 Mar 2024), W-08 (30 Jun 2024), W-11 (31 Dec 2024), W-08 (30 Nov 2025), W-12 (31 Dec 2025) | Left blank | The rest of each row (rates, monthly and cumulative oil) is valid, so deleting would remove good data and break the monthly sequence. No estimates were inserted, to avoid presenting estimated values as measurements. |

## 3. Order of steps in Power Query

1. Promoted headers and set data types
2. Trimmed text in `Well_ID`
3. Converted `Well_ID` to uppercase
4. Replaced `0.225` with `22.5` in `Porosity_pct`
5. Removed duplicates (after the Well_ID fix, so cleaned IDs are compared)

Duplicates are removed last so that rows differing only by text formatting are recognised as duplicates.

## 4. Validation after cleaning

- Row count: **288**
- Distinct `Well_ID` values: **12**
- Porosity range: roughly 9% to 26% (no fraction-scale values remain)
- `Pressure_psi`: 98% valid, 2% empty (5 blanks out of 288)

## 5. Notes for analysis

- Calculations that use pressure (for example, pressure drop = Pi - Pressure) will return blank for the 5 missing months. This is expected.
- The raw CSV is kept unchanged in the repository so every cleaning step can be repeated.
