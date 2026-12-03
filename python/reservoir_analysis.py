"""
Reservoir Characterisation & Production Analytics
Python analysis: cleaning, engineering calculations, correlations, decline-curve fitting and forecast.

DATA DISCLAIMER: the dataset is synthetic and for educational analysis only.
It is not a validated reservoir simulation, history match, reserves estimate or design basis.
Forecasts below are illustrative curve fits, not reserves.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

RAW = "reservoir_production_raw.csv"
OUT = "."

# ---------- 1. Load and clean (same steps as Power Query) ----------
df = pd.read_csv(RAW)
df["Well_ID"] = df["Well_ID"].str.strip().str.upper()
df.loc[df["Porosity_pct"] < 1, "Porosity_pct"] *= 100          # fraction -> percent
df = df.drop_duplicates().reset_index(drop=True)
df["Production_Date"] = pd.to_datetime(df["Production_Date"])
assert len(df) == 288 and df["Well_ID"].nunique() == 12, "unexpected size after cleaning"
df.to_csv(f"{OUT}/reservoir_production_clean.csv", index=False)

# ---------- 2. Engineering calculations ----------
df["Pressure_Drop_psi"] = df["Pi_psi"] - df["Pressure_psi"]                 # NaN where pressure is blank
df["Pressure_Depletion_pct"] = df["Pressure_Drop_psi"] / df["Pi_psi"] * 100
df["Recovery_Factor_pct"] = df["Cum_Oil_STB"] / df["OOIP_STB"] * 100
df["GOR_scf_STB"] = df["Gas_rate_Mscfd"] * 1000 / df["Oil_rate_STBd"]
df["Sat_Check"] = df["Sw_pct"] + df["Sg_pct"] + df["So_pct"]                 # should be 100
print("Saturation check (min, max):",
      round(df["Sat_Check"].min(), 1),
      round(df["Sat_Check"].max(), 1))

# ---------- 3. One row per well ----------
first = df[df["Month_No"] == 1].set_index("Well_ID")
last = df[df["Month_No"] == 24].set_index("Well_ID")
wells = pd.DataFrame({
    "Porosity_pct": first["Porosity_pct"],
    "Permeability_mD": first["Permeability_mD"],
    "Sw_pct": first["Sw_pct"],
    "So_pct": first["So_pct"],
    "OOIP_STB": first["OOIP_STB"],
    "Initial_Oil_Rate": first["Oil_rate_STBd"],
    "Final_Oil_Rate": last["Oil_rate_STBd"],
    "Cum_Oil_STB": last["Cum_Oil_STB"],
    "Recovery_Factor_pct": last["Recovery_Factor_pct"],
    "Final_Water_Cut_pct": last["Water_cut_pct"],
})
wells["Rate_Decline_pct"] = (1 - wells["Final_Oil_Rate"] / wells["Initial_Oil_Rate"]) * 100
wells["Max_Pressure_Depletion_pct"] = df.groupby("Well_ID")["Pressure_Depletion_pct"].max()
wells["Log10_Perm"] = np.log10(wells["Permeability_mD"])
wells.round(2).to_csv(f"{OUT}/well_summary.csv")
print("\nWell summary:\n", wells.round(1).to_string())

# ---------- 4. Correlations (n = 12 wells: indicative only) ----------
cols = ["Porosity_pct", "Log10_Perm", "Sw_pct", "Initial_Oil_Rate", "Cum_Oil_STB",
        "Recovery_Factor_pct", "Max_Pressure_Depletion_pct", "Final_Water_Cut_pct"]
corr = wells[cols].corr()
print("\nCorrelation with Cum_Oil_STB:\n", corr["Cum_Oil_STB"].round(2).to_string())

fig, ax = plt.subplots(figsize=(7, 6))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols, rotation=60, ha="right", fontsize=8)
ax.set_yticks(range(len(cols))); ax.set_yticklabels(cols, fontsize=8)
for i in range(len(cols)):
    for j in range(len(cols)):
        ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7)
fig.colorbar(im, fraction=0.04)
ax.set_title("Well-level correlations (12 synthetic wells)")
fig.tight_layout(); fig.savefig(f"{OUT}/correlation_heatmap.png", dpi=150); plt.close(fig)

# Permeability vs initial oil rate (log scale on permeability)
slope, intercept = np.polyfit(wells["Log10_Perm"], wells["Initial_Oil_Rate"], 1)
pred = slope * wells["Log10_Perm"] + intercept
r2 = 1 - ((wells["Initial_Oil_Rate"] - pred) ** 2).sum() / ((wells["Initial_Oil_Rate"] - wells["Initial_Oil_Rate"].mean()) ** 2).sum()
print(f"\nInitial oil rate vs log10(k): slope={slope:.1f}, R2={r2:.2f}")
fig, ax = plt.subplots(figsize=(6, 4.5))
ax.scatter(wells["Permeability_mD"], wells["Initial_Oil_Rate"])
for w, r in wells.iterrows():
    ax.annotate(w, (r["Permeability_mD"], r["Initial_Oil_Rate"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
xs = np.linspace(wells["Log10_Perm"].min(), wells["Log10_Perm"].max(), 50)
ax.plot(10 ** xs, slope * xs + intercept, "--", color="grey", label=f"trend (R² = {r2:.2f})")
ax.set_xscale("log"); ax.set_xlabel("Permeability (mD, log scale)"); ax.set_ylabel("Month-1 oil rate (STB/d)")
ax.set_title("Permeability vs initial oil rate"); ax.legend()
fig.tight_layout(); fig.savefig(f"{OUT}/perm_vs_initial_rate.png", dpi=150); plt.close(fig)

# ---------- 5. Decline-curve fit and 12-month forecast (Arps hyperbolic) ----------
def arps(t, qi, di, b):
    return qi / (1 + b * di * t) ** (1 / b)

fc_rows, fits = [], []
fig, axes = plt.subplots(3, 4, figsize=(14, 8), sharex=True)
for ax, (w, g) in zip(axes.ravel(), df.groupby("Well_ID")):
    t = g["Month_No"].values - 0.5
    q = g["Oil_rate_STBd"].values
    p, _ = curve_fit(arps, t, q, p0=[q[0], 0.06, 0.5], bounds=([0, 0.001, 0.05], [5000, 0.5, 1.5]), maxfev=20000)
    resid = q - arps(t, *p)
    r2w = 1 - (resid ** 2).sum() / ((q - q.mean()) ** 2).sum()
    fits.append({"Well_ID": w, "qi": p[0], "Di_per_month": p[1], "b": p[2], "R2": r2w})
    tf = np.arange(24, 36) + 0.5
    qf = arps(tf, *p)
    last_cum = g["Cum_Oil_STB"].iloc[-1]
    days = pd.date_range("2026-01-31", periods=12, freq="ME").day.values
    cum_f = last_cum + np.cumsum(qf * days)
    for m, (a, b_, c) in enumerate(zip(qf, cum_f, days), start=25):
        fc_rows.append({"Well_ID": w, "Month_No": m, "Forecast_Oil_Rate_STBd": a, "Forecast_Cum_Oil_STB": b_})
    ax.plot(g["Month_No"], q, "o", ms=3, label="actual")
    ax.plot(np.arange(1, 37), arps(np.arange(1, 37) - 0.5, *p), "-", lw=1, label="fit / forecast")
    ax.axvline(24.5, color="grey", ls=":")
    ax.set_title(f"{w}  (R²={r2w:.2f})", fontsize=9)
axes[0, 0].legend(fontsize=7)
fig.supxlabel("Month"); fig.supylabel("Oil rate (STB/d)")
fig.suptitle("Hyperbolic decline fits and 12-month forecast (synthetic data, illustrative)")
fig.tight_layout(); fig.savefig(f"{OUT}/decline_forecast.png", dpi=150); plt.close(fig)

pd.DataFrame(fits).round(4).to_csv(f"{OUT}/decline_fit_parameters.csv", index=False)
fc = pd.DataFrame(fc_rows).round(1)
fc.to_csv(f"{OUT}/forecast_12_months.csv", index=False)
print("\nDecline fit parameters:\n", pd.DataFrame(fits).round(3).to_string(index=False))
print("\nForecast cum oil at month 36 (first 3 wells):\n", fc[fc["Month_No"] == 36].head(3).to_string(index=False))

# ---------- 6. Pressure vs recovery ----------
fig, ax = plt.subplots(figsize=(6, 4.5))
for w, g in df.groupby("Well_ID"):
    ax.plot(g["Recovery_Factor_pct"], g["Pressure_psi"] / g["Pi_psi"] * 100, lw=1, label=w)
ax.set_xlabel("Recovery factor (% of OOIP)"); ax.set_ylabel("Pressure as % of initial")
ax.set_title("Pressure decline with recovery"); ax.legend(fontsize=6, ncol=3)
fig.tight_layout(); fig.savefig(f"{OUT}/pressure_vs_recovery.png", dpi=150); plt.close(fig)
print("\nDone.")
