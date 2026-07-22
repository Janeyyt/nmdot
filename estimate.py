"""
Estimate clean tech exposure effects on transportation policy preferences.
Uses respondent × policy panel from build_analysis_data.py.

Models:
  1. Baseline: BWS ~ policy FE + demographics
  2. Self-reported exposure: + EV ownership × policy category
  3. Area-level exposure: + station density × policy category
  4. Combined: self-reported + area-level
  5. Full flexibility: exposure × each policy dummy
  6. Likert robustness: ordered logit / OLS on Likert ratings
  7. Falsification: exposure should not predict "traditional" policies

Output: output/regression tables + coefficient plots
"""

import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

warnings.filterwarnings("ignore")

PANEL_PATH = "data/analysis_panel.csv"
OUT = "output"

import os
os.makedirs(OUT, exist_ok=True)

POLICY_NAMES = {
    1: "Emission-Based Reg. Fees", 2: "Green Bonds",
    3: "Clean Car Tax Credit", 4: "Carbon Offset Fuel Tax",
    5: "Infrastructure Bonds", 6: "Fuel Tax Increase",
    7: "Increased Reg. Fees", 8: "Weight-Distance Tax",
    9: "EV Electricity Tax", 10: "Express Toll Lanes",
    11: "Delivery Surcharge", 12: "EV Registration Fees",
    13: "Mileage-Based User Fee",
}


def load_panel():
    """Load panel and prepare variables."""
    print("Loading panel data...")
    df = pd.read_csv(PANEL_PATH, low_memory=False)

    # Create policy dummies
    for pid in range(1, 14):
        df[f"policy_{pid}"] = (df["policy_id"] == pid).astype(int)

    # Recode categoricals for regression
    df["female"] = (df["Q_D_2"] == "Female").astype(int)
    df["hispanic"] = (df["Q_D_7"] == "Hispanic, Latino, or Spanish Origin").astype(int)
    df["democrat"] = (df["Q_D_10"] == "Democrat").astype(int)
    df["republican"] = (df["Q_D_10"] == "Republican").astype(int)
    df["children"] = (df["Q_D_5"] == "Yes").astype(int) if "Q_D_5" in df.columns else 0

    # Age dummies (base: 55+)
    df["age_18_34"] = (df["age_grp"] == "18-34").astype(int)
    df["age_35_54"] = (df["age_grp"] == "35-54").astype(int)

    # Education dummies (base: HS or less)
    df["edu_some_college"] = (df["edu_grp"] == "Some college").astype(int)
    df["edu_bachelors"] = (df["edu_grp"] == "Bachelor's").astype(int)
    df["edu_graduate"] = (df["edu_grp"] == "Graduate").astype(int)

    # Income dummies (base: <$35k)
    df["inc_35_75"] = (df["income_grp"] == "$35-75k").astype(int)
    df["inc_75_150"] = (df["income_grp"] == "$75-150k").astype(int)
    df["inc_150plus"] = (df["income_grp"] == "$150k+").astype(int)

    # Log transform station count (add 1 to handle zeros)
    df["log_station_10mi"] = np.log1p(df["station_count_10mi"])

    print(f"  Panel: {len(df)} rows, {df['ResponseId'].nunique()} respondents")
    return df


def run_ols_clustered(df, formula, cluster_var="ResponseId"):
    """Run OLS with clustered standard errors."""
    model = smf.ols(formula, data=df).fit(
        cov_type="cluster",
        cov_kwds={"groups": df[cluster_var]},
    )
    return model


def format_coef(val, se, stars):
    """Format coefficient for table display."""
    return f"{val:.3f}{stars}", f"({se:.3f})"


def get_stars(pval):
    if pval < 0.01:
        return "***"
    elif pval < 0.05:
        return "**"
    elif pval < 0.10:
        return "*"
    return ""


# ====================================================================
# MODEL 1: Baseline — policy FE + demographics only
# ====================================================================
def model_baseline(df):
    """BWS score ~ policy FE + demographics."""
    print("\n--- Model 1: Baseline (demographics only) ---")
    policy_dummies = " + ".join([f"policy_{i}" for i in range(1, 13)])
    formula = (
        f"bws_score ~ {policy_dummies} + "
        "female + hispanic + democrat + republican + "
        "age_18_34 + age_35_54 + "
        "edu_some_college + edu_bachelors + edu_graduate + "
        "inc_35_75 + inc_75_150 + inc_150plus + children"
    )
    m = run_ols_clustered(df, formula)
    print(f"  R² = {m.rsquared:.4f}, N = {m.nobs:.0f}")
    return m


# ====================================================================
# MODEL 2: Self-reported EV exposure × policy category
# ====================================================================
def model_self_reported(df):
    """BWS score ~ policy FE + demographics + EV ownership × category."""
    print("\n--- Model 2: Self-reported EV exposure ---")
    policy_dummies = " + ".join([f"policy_{i}" for i in range(1, 13)])
    formula = (
        f"bws_score ~ {policy_dummies} + "
        "female + hispanic + democrat + republican + "
        "age_18_34 + age_35_54 + "
        "edu_some_college + edu_bachelors + edu_graduate + "
        "inc_35_75 + inc_75_150 + inc_150plus + children + "
        "ev_owner + ev_owner_x_ev_policy + ev_owner_x_green"
    )
    m = run_ols_clustered(df, formula)
    print(f"  R² = {m.rsquared:.4f}")
    for v in ["ev_owner", "ev_owner_x_ev_policy", "ev_owner_x_green"]:
        if v in m.params:
            print(f"  {v:30s}  coef={m.params[v]:+.3f}  "
                  f"se={m.bse[v]:.3f}  p={m.pvalues[v]:.3f}")
    return m


# ====================================================================
# MODEL 3: Area-level exposure × policy category
# ====================================================================
def model_area_level(df):
    """BWS score ~ policy FE + demographics + station/solar × category."""
    print("\n--- Model 3: Area-level exposure ---")
    policy_dummies = " + ".join([f"policy_{i}" for i in range(1, 13)])
    formula = (
        f"bws_score ~ {policy_dummies} + "
        "female + hispanic + democrat + republican + "
        "age_18_34 + age_35_54 + "
        "edu_some_college + edu_bachelors + edu_graduate + "
        "inc_35_75 + inc_75_150 + inc_150plus + children + "
        "station_count_10mi_z + station_z_x_ev_policy + station_z_x_green + "
        "solar_penetration_z + solar_z_x_ev_policy + solar_z_x_green"
    )
    m = run_ols_clustered(df, formula)
    print(f"  R² = {m.rsquared:.4f}")
    for v in ["station_count_10mi_z", "station_z_x_ev_policy",
              "station_z_x_green", "solar_penetration_z",
              "solar_z_x_ev_policy", "solar_z_x_green"]:
        if v in m.params:
            print(f"  {v:30s}  coef={m.params[v]:+.3f}  "
                  f"se={m.bse[v]:.3f}  p={m.pvalues[v]:.3f}")
    return m


# ====================================================================
# MODEL 4: Combined self-reported + area-level
# ====================================================================
def model_combined(df):
    """Full model with both self-reported and area-level exposure."""
    print("\n--- Model 4: Combined exposure ---")
    policy_dummies = " + ".join([f"policy_{i}" for i in range(1, 13)])
    formula = (
        f"bws_score ~ {policy_dummies} + "
        "female + hispanic + democrat + republican + "
        "age_18_34 + age_35_54 + "
        "edu_some_college + edu_bachelors + edu_graduate + "
        "inc_35_75 + inc_75_150 + inc_150plus + children + "
        "ev_owner + ev_owner_x_ev_policy + ev_owner_x_green + "
        "station_count_10mi_z + station_z_x_ev_policy + station_z_x_green + "
        "solar_penetration_z + solar_z_x_ev_policy + solar_z_x_green"
    )
    m = run_ols_clustered(df, formula)
    print(f"  R² = {m.rsquared:.4f}")
    key_vars = ["ev_owner", "ev_owner_x_ev_policy", "ev_owner_x_green",
                "station_count_10mi_z", "station_z_x_ev_policy",
                "station_z_x_green", "solar_penetration_z",
                "solar_z_x_ev_policy", "solar_z_x_green"]
    for v in key_vars:
        if v in m.params:
            stars = get_stars(m.pvalues[v])
            print(f"  {v:30s}  coef={m.params[v]:+.3f}  "
                  f"se={m.bse[v]:.3f}  p={m.pvalues[v]:.3f} {stars}")
    return m


# ====================================================================
# MODEL 5: Fully flexible — exposure × each policy
# ====================================================================
def model_flexible(df):
    """EV ownership interacted with each policy dummy (omit policy_13 as base)."""
    print("\n--- Model 5: Fully flexible (EV owner × each policy) ---")
    policy_dummies = " + ".join([f"policy_{i}" for i in range(1, 13)])
    # Omit one interaction (policy 13 = Mileage-Based User Fee as base)
    interactions = " + ".join(
        [f"ev_owner:policy_{i}" for i in range(1, 13)])
    formula = (
        f"bws_score ~ {policy_dummies} + "
        "female + hispanic + democrat + republican + "
        "age_18_34 + age_35_54 + "
        "edu_some_college + edu_bachelors + edu_graduate + "
        "inc_35_75 + inc_75_150 + inc_150plus + children + "
        f"ev_owner + {interactions}"
    )
    m = run_ols_clustered(df, formula)
    print(f"  R² = {m.rsquared:.4f}")

    # Extract interaction coefficients (policy 13 is base = 0)
    ci = m.conf_int()
    interact_coefs = []
    for pid in range(1, 14):
        var = f"ev_owner:policy_{pid}"
        if var in m.params:
            interact_coefs.append({
                "policy_id": pid,
                "policy": POLICY_NAMES[pid],
                "coef": m.params[var],
                "se": m.bse[var],
                "pval": m.pvalues[var],
                "ci_lo": ci.loc[var, 0],
                "ci_hi": ci.loc[var, 1],
            })
        else:
            # Base category (policy 13)
            interact_coefs.append({
                "policy_id": pid,
                "policy": POLICY_NAMES[pid],
                "coef": 0.0, "se": 0.0, "pval": 1.0,
                "ci_lo": 0.0, "ci_hi": 0.0,
            })
    idf = pd.DataFrame(interact_coefs)
    idf = idf.sort_values("coef", ascending=True)
    print("\n  EV Owner × Policy interactions:")
    for _, r in idf.iterrows():
        stars = get_stars(r["pval"])
        print(f"    {r['policy']:30s}  {r['coef']:+.3f} ({r['se']:.3f}) {stars}")

    return m, idf


# ====================================================================
# MODEL 6: Likert robustness
# ====================================================================
def model_likert(df):
    """OLS on Likert ratings as robustness check."""
    print("\n--- Model 6: Likert robustness ---")
    policy_dummies = " + ".join([f"policy_{i}" for i in range(1, 13)])
    formula = (
        f"likert ~ {policy_dummies} + "
        "female + hispanic + democrat + republican + "
        "age_18_34 + age_35_54 + "
        "edu_some_college + edu_bachelors + edu_graduate + "
        "inc_35_75 + inc_75_150 + inc_150plus + children + "
        "ev_owner + ev_owner_x_ev_policy + ev_owner_x_green + "
        "station_count_10mi_z + station_z_x_ev_policy + station_z_x_green + "
        "solar_penetration_z + solar_z_x_ev_policy + solar_z_x_green"
    )
    m = run_ols_clustered(df, formula)
    print(f"  R² = {m.rsquared:.4f}")
    key_vars = ["ev_owner", "ev_owner_x_ev_policy", "ev_owner_x_green",
                "station_count_10mi_z", "station_z_x_ev_policy",
                "station_z_x_green"]
    for v in key_vars:
        if v in m.params:
            stars = get_stars(m.pvalues[v])
            print(f"  {v:30s}  coef={m.params[v]:+.3f}  "
                  f"se={m.bse[v]:.3f}  p={m.pvalues[v]:.3f} {stars}")
    return m


# ====================================================================
# FIGURES
# ====================================================================
def plot_flexible_interactions(idf):
    """Coefficient plot: EV owner × each policy."""
    from build_analysis_data import POLICY_CATEGORY

    fig, ax = plt.subplots(figsize=(10, 7))

    cat_colors = {"ev_specific": "#2166ac", "green": "#4dac26",
                  "traditional": "#b2182b", "other": "#999999"}
    colors = [cat_colors[POLICY_CATEGORY[r["policy_id"]]] for _, r in idf.iterrows()]

    y = range(len(idf))
    ax.errorbar(idf["coef"], y, xerr=[idf["coef"] - idf["ci_lo"],
                idf["ci_hi"] - idf["coef"]], fmt="o", color="black",
                ecolor="gray", capsize=3, markersize=6)
    for i, (_, r) in enumerate(idf.iterrows()):
        ax.scatter(r["coef"], i, color=cat_colors[POLICY_CATEGORY[r["policy_id"]]],
                   s=80, zorder=5)

    ax.set_yticks(y)
    ax.set_yticklabels(idf["policy"], fontsize=10)
    ax.axvline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_xlabel("EV Owner Effect on BWS Score (relative to non-owners)",
                  fontsize=11)

    # Legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#2166ac",
               markersize=8, label="EV-specific"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#4dac26",
               markersize=8, label="Green-framed"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#b2182b",
               markersize=8, label="Traditional"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#999999",
               markersize=8, label="Other"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_ev_owner_interactions.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)
    print("  Interaction plot saved")


def plot_exposure_gradient(df):
    """Show how BWS scores vary with station density for EV-specific vs traditional."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    for ax, cat, title in [(axes[0], "ev_specific", "EV-Specific Policies"),
                           (axes[1], "traditional", "Traditional Policies")]:
        sub = df[df["policy_category"] == cat].copy()
        # Bin station count into quartiles
        sub["station_q"] = pd.qcut(sub["station_count_10mi"], q=4,
                                    labels=["Q1 (few)", "Q2", "Q3", "Q4 (many)"],
                                    duplicates="drop")
        means = sub.groupby("station_q")["bws_score"].mean()
        ses = sub.groupby("station_q")["bws_score"].sem()

        bars = ax.bar(range(len(means)), means, yerr=ses * 1.96,
                      color="steelblue", edgecolor="white", capsize=4)
        ax.set_xticks(range(len(means)))
        ax.set_xticklabels(means.index, fontsize=9)
        ax.set_xlabel("Charging Station Density (quartiles)")
        ax.set_ylabel("Mean BWS Score")
        ax.set_title(title, fontweight="bold")
        ax.axhline(0, color="black", linewidth=0.8, linestyle="--")

    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_station_gradient.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)
    print("  Station gradient plot saved")


# ====================================================================
# REGRESSION TABLE
# ====================================================================
def make_regression_table(models, model_names):
    """Build a summary table of key coefficients across models."""
    key_vars = [
        ("ev_owner", "EV Owner"),
        ("ev_owner_x_ev_policy", "EV Owner × EV-Specific"),
        ("ev_owner_x_green", "EV Owner × Green"),
        ("station_count_10mi_z", "Station Density (z)"),
        ("station_z_x_ev_policy", "Station (z) × EV-Specific"),
        ("station_z_x_green", "Station (z) × Green"),
        ("solar_penetration_z", "Solar Penetration (z)"),
        ("solar_z_x_ev_policy", "Solar (z) × EV-Specific"),
        ("solar_z_x_green", "Solar (z) × Green"),
    ]

    rows = []
    for var_name, label in key_vars:
        row = {"Variable": label}
        for model, mname in zip(models, model_names):
            if var_name in model.params:
                stars = get_stars(model.pvalues[var_name])
                row[f"{mname}_coef"] = f"{model.params[var_name]:.3f}{stars}"
                row[f"{mname}_se"] = f"({model.bse[var_name]:.3f})"
            else:
                row[f"{mname}_coef"] = ""
                row[f"{mname}_se"] = ""
        rows.append(row)

    # Add N and R²
    rows.append({"Variable": "N"})
    rows.append({"Variable": "R²"})
    for model, mname in zip(models, model_names):
        rows[-2][f"{mname}_coef"] = f"{model.nobs:.0f}"
        rows[-2][f"{mname}_se"] = ""
        rows[-1][f"{mname}_coef"] = f"{model.rsquared:.4f}"
        rows[-1][f"{mname}_se"] = ""

    tdf = pd.DataFrame(rows)
    tdf.to_csv(f"{OUT}/regression_table.csv", index=False)
    print("\nRegression table saved to output/regression_table.csv")
    return tdf


# ====================================================================
# MAIN
# ====================================================================
def main():
    print("=" * 70)
    print("Estimation: Clean Tech Exposure → Policy Preferences")
    print("=" * 70)

    df = load_panel()

    # Drop rows with missing exposure data
    df_clean = df.dropna(subset=["station_count_10mi_z", "solar_penetration_z",
                                  "ev_owner", "bws_score"]).copy()
    print(f"  Analysis sample: {len(df_clean)} obs "
          f"({df_clean['ResponseId'].nunique()} respondents)")

    # Run models
    m1 = model_baseline(df_clean)
    m2 = model_self_reported(df_clean)
    m3 = model_area_level(df_clean)
    m4 = model_combined(df_clean)
    m5, interact_df = model_flexible(df_clean)
    m6 = model_likert(df_clean)

    # Regression table
    make_regression_table(
        [m1, m2, m3, m4, m6],
        ["(1) Base", "(2) Self-rep", "(3) Area", "(4) Combined", "(5) Likert"],
    )

    # Figures
    print("\nGenerating figures...")
    plot_flexible_interactions(interact_df)
    plot_exposure_gradient(df_clean)

    # Save interaction coefficients
    interact_df.to_csv(f"{OUT}/ev_owner_policy_interactions.csv", index=False)

    print("\n" + "=" * 70)
    print("ESTIMATION COMPLETE")
    print("=" * 70)
    print(f"\nKey results (Model 4 — Combined):")
    for v in ["ev_owner_x_ev_policy", "ev_owner_x_green",
              "station_z_x_ev_policy", "solar_z_x_ev_policy"]:
        if v in m4.params:
            stars = get_stars(m4.pvalues[v])
            print(f"  {v:30s}  {m4.params[v]:+.3f} ({m4.bse[v]:.3f}) {stars}")


if __name__ == "__main__":
    main()
