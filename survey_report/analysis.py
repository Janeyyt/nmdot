"""
NMDOT Transportation Policy Survey — Full Analysis
====================================================
Aligned with report sections:
  1. Introduction: data loading, cleaning, validation, quota compliance
  2. Sample demographics
  3. Geographic distribution (ZIP-based choropleth)
  4. Awareness & current knowledge (Q4-Q8)
  5. BWS analysis (Q_b_1 – Q_b_13)
  6. Likert policy support (Q_L_1 – Q_L_13)
  7. Heterogeneity by demographics (BWS bars + Likert heatmaps)
  8. Survey quality & follow-up (Q_F_1 – Q_F_4)
  9. Sentiment analysis (Q_F_5 open-ended)

All tables/figures saved to output/
"""

import re
import warnings
from collections import Counter

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from textblob import TextBlob

warnings.filterwarnings("ignore", category=FutureWarning)

# ── Paths ──────────────────────────────────────────────────────────────
TEXT_CSV = "data/survey/NMDOT project_April 9, 2026_16.21.csv"
VALUE_CSV = "data/survey/NMDOT project_April 9, 2026_17.07.csv"
NM_ZIP_PATH = "data/nm_zip.xlsx"
TRACT_SHP = "data/tl_2025_35_tract/tl_2025_35_tract.shp"
ZCTA_SHP = "data/tl_2020_us_zcta520/tl_2020_us_zcta520.shp"
OUT = "output"

# ── Policy labels ──────────────────────────────────────────────────────
POLICY_NAMES = {
    1: "Emission-Based Reg. Fees",
    2: "Green Bonds",
    3: "Clean Car Tax Credit",
    4: "Carbon Offset Fuel Tax",
    5: "Infrastructure Bonds",
    6: "Fuel Tax Increase",
    7: "Increased Reg. Fees",
    8: "Weight-Distance Tax",
    9: "EV Electricity Tax",
    10: "Express Toll Lanes",
    11: "Delivery Surcharge",
    12: "EV Registration Fees",
    13: "Mileage-Based User Fee",
}

# BWS BIBD: which policy indices appear in each choice set
BWS_DESIGN = {
    1:  [1, 2, 3, 4],    2:  [1, 5, 6, 7],
    3:  [1, 8, 9, 10],   4:  [1, 11, 12, 13],
    5:  [2, 5, 8, 11],   6:  [2, 6, 9, 12],
    7:  [2, 7, 10, 13],  8:  [3, 5, 9, 13],
    9:  [3, 6, 10, 11],  10: [3, 7, 8, 12],
    11: [4, 5, 10, 12],  12: [4, 6, 8, 13],
    13: [4, 7, 9, 11],
}

# ── Derived variable mappings ──────────────────────────────────────────
AGE_MAP = {
    "18-24": "18-34", "25-34": "18-34",
    "35-44": "35-54", "45-54": "35-54",
    "55-64": "55+", "65-74": "55+", "75 years and over": "55+",
}
INCOME_MAP = {
    "Less than $14,999": "<$35k", "$15,000 - $34,999": "<$35k",
    "$35,000 - $49,999": "$35-75k", "$50,000 - $74,999": "$35-75k",
    "$75,000 - $99,999": "$75-150k", "$100,000 - $149,999": "$75-150k",
    "$150,000 - $199,999": "$150k+", "$200,000 and over": "$150k+",
}
EDU_MAP = {
    "Less than high school": "HS or less",
    "High school graduate or equivalent": "HS or less",
    "Some college, no degree": "Some college",
    "Associate degree": "Some college",
    "Bachelor's degree": "Bachelor's",
    "Graduate or professional degree": "Graduate",
}


def classify_race(val):
    """Map multi-select race to simplified categories."""
    if pd.isna(val) or val == "Prefer not to answer":
        return None
    val = str(val)
    if "," in val:
        return "Multiracial"
    if "White" in val:
        return "White"
    if "Black" in val:
        return "Black"
    if "Asian" in val:
        return "Asian"
    if "American Indian" in val or "Alaska Native" in val:
        return "AI/AN"
    return "Other"


# ====================================================================
# 1. LOAD, CLEAN & VALIDATE (Report Section 1)
# ====================================================================
def load_and_clean():
    """Load both CSV versions, apply quality filters, create derived variables."""
    dt = pd.read_csv(TEXT_CSV, skiprows=[1, 2], low_memory=False)
    dv = pd.read_csv(VALUE_CSV, skiprows=[1, 2], low_memory=False)
    print(f"Raw responses: {len(dt)}")

    # Keep only finished
    n_unfinished = (~dt["Finished"].astype(bool)).sum()
    dt = dt[dt["Finished"].astype(bool)].copy()
    dv = dv.loc[dt.index].copy()
    print(f"  Dropped {n_unfinished} unfinished -> {len(dt)} remain")

    # Duplicates
    dup_flag = dt["Q_RelevantIDDuplicate"].notna()
    print(f"  Flagged duplicates: {dup_flag.sum()}")

    # Attention checks
    bws_ac_pass = (dv["Q_b_AC_1"] == 1) & (dv["Q_b_AC_3"] == 2)
    likert_ac_pass = dv["Q_L_AttentionCheck_1"] == 1
    ac_fail = ~(bws_ac_pass & likert_ac_pass)
    print(f"  Attention check failures: {ac_fail.sum()} "
          f"(BWS: {(~bws_ac_pass).sum()}, Likert: {(~likert_ac_pass).sum()})")
    dt["attention_pass"] = ~ac_fail
    dv["attention_pass"] = ~ac_fail

    # ZIP validation (reference list + NM prefix range 87xxx/88xxx)
    nm_zip = pd.read_excel(NM_ZIP_PATH)
    nm_zip["ZIP"] = nm_zip.iloc[:, 0].astype(str).str.zfill(5)
    dt["zip_clean"] = dt["Q_D_6"].astype(str).str.extract(r"(\d{5})")[0]
    in_ref = dt["zip_clean"].isin(nm_zip["ZIP"])
    in_nm_range = dt["zip_clean"].str.match(r"^8[78]", na=False)
    dt["zip_in_nm"] = in_ref | in_nm_range
    print(f"  NM ZIPs (reference list): {in_ref.sum()}")
    print(f"  NM ZIPs (87/88 range, missing from reference): "
          f"{(in_nm_range & ~in_ref).sum()}")
    print(f"  Non-NM ZIP codes: "
          f"{(~dt['zip_in_nm'] & dt['zip_clean'].notna()).sum()}")

    # Speeder check
    duration = pd.to_numeric(dt["Duration (in seconds)"], errors="coerce")
    median_dur = duration.median()
    dt["speeder"] = duration < (median_dur / 3)
    print(f"  Speeders (<{median_dur/3:.0f}s = 1/3 median): "
          f"{dt['speeder'].sum()}")

    # Clean sample flag
    dt["clean"] = dt["attention_pass"] & ~dt["speeder"]
    dv["clean"] = dt["clean"]
    print(f"\n  Clean sample: {dt['clean'].sum()} / {len(dt)}")

    # Derived demographic variables
    dt["age_grp"] = dt["Q_D_1"].map(AGE_MAP)
    dt["race_simple"] = dt["Q_D_8"].apply(classify_race)
    dt["income_grp"] = dt["Q_D_4"].map(INCOME_MAP)
    dt["edu_grp"] = dt["Q_D_3"].map(EDU_MAP)

    return dt, dv


def quota_compliance(dt):
    """Compute quota compliance table (Report Section 1.4)."""
    rows = []

    # Age
    dist = dt["age_grp"].value_counts(normalize=True) * 100
    for g, t in {"18-34": 30, "35-54": 32, "55+": 38}.items():
        o = dist.get(g, 0)
        rows.append(("Age", g, t, round(o, 1), round(o - t, 1),
                      "OK" if abs(o - t) <= 10 else "OUT"))

    # Gender
    for g, t in [("Male", 48), ("Female", 52)]:
        o = dt["Q_D_2"].value_counts(normalize=True).get(g, 0) * 100
        rows.append(("Gender", g, t, round(o, 1), round(o - t, 1),
                      "OK" if abs(o - t) <= 10 else "OUT"))

    # Children
    for g, (lo, hi) in [("Yes", (30, 35)), ("No", (65, 70))]:
        o = dt["Q_D_5"].value_counts(normalize=True).get(g, 0) * 100
        rows.append(("Children", g, f"{lo}-{hi}", round(o, 1), "",
                      "OK" if lo - 10 <= o <= hi + 10 else "OUT"))

    # Ethnicity
    ev = dt[dt["Q_D_7"] != "Prefer not to answer"]["Q_D_7"]
    ed = ev.value_counts(normalize=True) * 100
    for g, t in [("Hispanic, Latino, or Spanish Origin", 48),
                 ("Not Hispanic, Latino, or Spanish Origin", 52)]:
        short = "Hispanic" if "Hispanic, Lat" in g else "Non-Hispanic"
        o = ed.get(g, 0)
        rows.append(("Ethnicity (soft)", short, t, round(o, 1),
                      round(o - t, 1), "OK" if abs(o - t) <= 10 else "OUT"))

    # Income
    for g, lo, hi in [
        ("Less than $14,999", 10, 14), ("$15,000 - $34,999", 20, 25),
        ("$35,000 - $49,999", 10, 15), ("$50,000 - $74,999", 15, 20),
        ("$75,000 - $99,999", 10, 15), ("$100,000 - $149,999", 10, 15),
        ("$150,000 - $199,999", 5, 10), ("$200,000 and over", 5, 10),
    ]:
        o = dt["Q_D_4"].value_counts(normalize=True).get(g, 0) * 100
        rows.append(("Income (soft)", g, f"{lo}-{hi}", round(o, 1), "",
                      "OK" if lo - 10 <= o <= hi + 10 else "OUT"))

    qdf = pd.DataFrame(rows, columns=["Quota", "Category", "Target %",
                                        "Observed %", "Deviation (pp)", "Status"])
    qdf.to_csv(f"{OUT}/quota_compliance.csv", index=False)
    print("\nQuota compliance saved")
    return qdf


# ====================================================================
# 2. SAMPLE DEMOGRAPHICS (Report Section 2)
# ====================================================================
def demographics_summary(dt):
    """Frequency tables and bar charts for all demographic variables."""
    demo_vars = {
        "Q_D_1": "Age Group", "Q_D_2": "Gender", "Q_D_3": "Education",
        "Q_D_4": "Household Income", "Q_D_5": "Children in Household",
        "Q_D_7": "Ethnicity", "Q_D_8": "Race",
        "Q_D_9": "Primary Transportation", "Q_D_10": "Political Party",
        "Q_D_11": "EV Ownership/Plans",
    }

    all_tables = []
    for col, label in demo_vars.items():
        vc = dt[col].value_counts()
        pct = dt[col].value_counts(normalize=True) * 100
        all_tables.append(pd.DataFrame({
            "Variable": label, "Category": vc.index,
            "Count": vc.values, "Percent": pct.values.round(1),
        }))
    demo_df = pd.concat(all_tables, ignore_index=True)
    demo_df.to_csv(f"{OUT}/demographics_summary.csv", index=False)

    # 2-column bar chart layout (9 panels)
    plot_vars = [
        ("Q_D_1", "Age Group"), ("Q_D_2", "Gender"),
        ("Q_D_3", "Education"), ("Q_D_4", "Household Income"),
        ("Q_D_5", "Children in Household"), ("Q_D_7", "Ethnicity"),
        ("Q_D_9", "Primary Transportation"), ("Q_D_10", "Political Party"),
        ("Q_D_11", "EV Ownership/Plans"),
    ]
    n_plots = len(plot_vars)
    n_rows = (n_plots + 1) // 2
    fig, axes = plt.subplots(n_rows, 2, figsize=(16, n_rows * 3.5))

    for i, (col, title) in enumerate(plot_vars):
        ax = axes.flat[i]
        vc = dt[col].value_counts()
        vc.index = [str(v)[:35] for v in vc.index]
        vc.plot.barh(ax=ax, color="steelblue", edgecolor="white")
        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.set_xlabel("Count")
        total = vc.sum()
        for j, (_, cnt) in enumerate(vc.items()):
            ax.text(cnt + total * 0.01, j, f"{cnt/total*100:.1f}%",
                    va="center", fontsize=9)

    for i in range(n_plots, n_rows * 2):
        axes.flat[i].set_visible(False)

    fig.tight_layout(h_pad=3.0, w_pad=3.0)
    fig.savefig(f"{OUT}/fig_demographics.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("\nDemographics saved")
    return demo_df


# ====================================================================
# 3. GEOGRAPHIC DISTRIBUTION (Report Section 3)
# ====================================================================
def geospatial_analysis(dt):
    """ZIP-based choropleth map of response density."""
    print("\nLoading shapefiles...")
    tract = gpd.read_file(TRACT_SHP)
    zcta = gpd.read_file(ZCTA_SHP)
    zcta = zcta[zcta["ZCTA5CE20"].str.match(r"^8[78]")].copy()
    zcta = zcta.to_crs(tract.crs)
    print(f"  NM ZCTAs loaded: {len(zcta)}")

    zip_counts = (
        dt[dt["zip_in_nm"]].groupby("zip_clean").size()
        .reset_index(name="n_responses")
    )
    zip_counts.rename(columns={"zip_clean": "ZCTA5CE20"}, inplace=True)

    zcta_merged = zcta.merge(zip_counts, on="ZCTA5CE20", how="left")
    zcta_merged["n_responses"] = zcta_merged["n_responses"].fillna(0).astype(int)

    print(f"  Matched: {zip_counts['n_responses'].sum()}/{len(dt)} across "
          f"{(zcta_merged['n_responses'] > 0).sum()} ZIPs")

    # Choropleth
    fig, ax = plt.subplots(figsize=(10, 12))
    tract.boundary.plot(ax=ax, linewidth=0.2, color="lightgray")
    zcta_merged[zcta_merged["n_responses"] == 0].plot(
        ax=ax, color="#f0f0f0", edgecolor="lightgray", linewidth=0.2)
    zcta_merged[zcta_merged["n_responses"] > 0].plot(
        ax=ax, column="n_responses", cmap="Blues", edgecolor="gray",
        linewidth=0.3, legend=True,
        legend_kwds={"label": "Number of Responses", "shrink": 0.5})
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_response_map.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # Tract-level counts via ZCTA centroid spatial join
    zcta_pts = zcta_merged[zcta_merged["n_responses"] > 0].copy()
    zcta_pts["geometry"] = zcta_pts.geometry.centroid
    tract_join = gpd.sjoin(
        zcta_pts, tract[["GEOID", "NAMELSAD", "geometry"]],
        how="left", predicate="within")
    tract_join.groupby("GEOID")["n_responses"].sum().reset_index().to_csv(
        f"{OUT}/responses_by_tract.csv", index=False)

    print("  Geographic analysis saved")
    return zcta_merged


# ====================================================================
# 4. AWARENESS & CURRENT KNOWLEDGE (Report Section 4)
# ====================================================================
def awareness_analysis(dt):
    """Summarize Q4-Q8: awareness questions and road condition rating."""
    q8 = pd.to_numeric(dt["Q8_1"], errors="coerce")

    # Save CSV
    rows = []
    for q_col, label in [("Q4", "Aware of primary funding sources"),
                          ("Q5", "Aware of NM tax rates"),
                          ("Q6", "Open to new funding methods"),
                          ("Q7", "Aware of alternative methods")]:
        pcts = dt[q_col].value_counts(normalize=True) * 100
        for k, v in pcts.items():
            rows.append({"Question": label, "Response": k, "Value": f"{v:.1f}%"})
    rows.append({"Question": "Road condition rating", "Response": "Mean",
                 "Value": round(q8.mean(), 2)})
    rows.append({"Question": "Road condition rating", "Response": "Median",
                 "Value": round(q8.median(), 2)})
    adf = pd.DataFrame(rows)
    adf.to_csv(f"{OUT}/awareness_summary.csv", index=False)

    # Figure: awareness bars + Q8 histogram
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    yn_data = []
    for q_col, label in [("Q4", "Aware of\nfunding sources"),
                          ("Q5", "Aware of\nNM tax rates"),
                          ("Q6", "Open to new\nfunding methods"),
                          ("Q7", "Aware of\nalternatives")]:
        yn_data.append({"Question": label,
                        "Yes %": (dt[q_col] == "Yes").mean() * 100})
    yndf = pd.DataFrame(yn_data)
    bars = axes[0].barh(yndf["Question"], yndf["Yes %"],
                        color="steelblue", edgecolor="white")
    axes[0].set_xlim(0, 100)
    axes[0].set_xlabel("% Yes")
    axes[0].set_title("Awareness Questions", fontweight="bold")
    for bar, pct in zip(bars, yndf["Yes %"]):
        axes[0].text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                     f"{pct:.1f}%", va="center", fontsize=9)

    axes[1].hist(q8.dropna(), bins=range(1, 12), color="steelblue",
                 edgecolor="white", align="left")
    axes[1].axvline(q8.mean(), color="red", linestyle="--",
                    label=f"Mean={q8.mean():.1f}")
    axes[1].set_xlabel("Rating (1=Very Poor, 10=Excellent)")
    axes[1].set_ylabel("Count")
    axes[1].set_title("Road Condition Rating (Q8)", fontweight="bold")
    axes[1].set_xticks(range(1, 11))
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_awareness.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("\nAwareness analysis saved")
    return adf


# ====================================================================
# 5. BWS ANALYSIS (Report Section 5)
# ====================================================================
def bws_analysis(dv):
    """Compute BWS scores: count(best) - count(worst) per respondent-policy."""
    n = len(dv)
    best_count = pd.DataFrame(0, index=dv.index, columns=range(1, 14))
    worst_count = pd.DataFrame(0, index=dv.index, columns=range(1, 14))

    for set_num, policies in BWS_DESIGN.items():
        for item_pos, policy_id in enumerate(policies, 1):
            col = f"Q_b_{set_num}_{item_pos}"
            if col not in dv.columns:
                continue
            vals = pd.to_numeric(dv[col], errors="coerce")
            best_count[policy_id] += (vals == 1).astype(int)
            worst_count[policy_id] += (vals == 2).astype(int)

    bws_scores = best_count - worst_count

    agg = pd.DataFrame({
        "Policy": [POLICY_NAMES[i] for i in range(1, 14)],
        "Mean BWS Score": [bws_scores[i].mean() for i in range(1, 14)],
        "Std Dev": [bws_scores[i].std() for i in range(1, 14)],
        "Best Count": [best_count[i].sum() for i in range(1, 14)],
        "Worst Count": [worst_count[i].sum() for i in range(1, 14)],
        "Best %": [best_count[i].sum() / (n * 4) * 100 for i in range(1, 14)],
        "Worst %": [worst_count[i].sum() / (n * 4) * 100 for i in range(1, 14)],
    }).sort_values("Mean BWS Score", ascending=False).reset_index(drop=True)
    agg.to_csv(f"{OUT}/bws_scores.csv", index=False)

    # Bar chart
    fig, ax = plt.subplots(figsize=(10, 7))
    colors = ["#2166ac" if s > 0 else "#b2182b" for s in agg["Mean BWS Score"]]
    bars = ax.barh(range(len(agg)), agg["Mean BWS Score"],
                   color=colors, edgecolor="white")
    ax.set_yticks(range(len(agg)))
    ax.set_yticklabels(agg["Policy"], fontsize=10)
    ax.set_xlabel("Mean BWS Score (Best - Worst)", fontsize=11)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.invert_yaxis()
    for i, (bar, val) in enumerate(zip(bars, agg["Mean BWS Score"])):
        offset = 0.02 if val >= 0 else -0.02
        ha = "left" if val >= 0 else "right"
        ax.text(val + offset, i, f"{val:.2f}", va="center", ha=ha, fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_bws_scores.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("\nBWS analysis saved")
    return bws_scores, agg


# ====================================================================
# 6. LIKERT POLICY SUPPORT (Report Section 6)
# ====================================================================
def likert_analysis(dv):
    """Analyze Q_L_1 through Q_L_13 Likert ratings."""
    likert_cols = [f"Q_L_{i}_1" for i in range(1, 14)]
    likert_data = dv[likert_cols].apply(pd.to_numeric, errors="coerce")
    likert_data.columns = [POLICY_NAMES[i] for i in range(1, 14)]

    summary = likert_data.describe().T
    summary["Support %"] = (
        (likert_data >= 4).sum() / likert_data.notna().sum() * 100).values
    summary["Oppose %"] = (
        (likert_data <= 2).sum() / likert_data.notna().sum() * 100).values
    summary = summary.sort_values("mean", ascending=False)
    summary.to_csv(f"{OUT}/likert_summary.csv")

    # Diverging stacked bar chart
    fig, ax = plt.subplots(figsize=(12, 7))
    policies_sorted = summary.index.tolist()
    likert_labels = ["Strongly oppose", "Oppose", "Neutral",
                     "Support", "Strongly support"]
    colors_div = ["#b2182b", "#ef8a62", "#f7f7f7", "#67a9cf", "#2166ac"]

    pct_data = []
    for pol in policies_sorted:
        col_data = likert_data[pol].dropna()
        total = len(col_data)
        pct_data.append([(col_data == v).sum() / total * 100
                         for v in range(1, 6)])
    pct_arr = np.array(pct_data)
    y_pos = np.arange(len(policies_sorted))
    half_neutral = pct_arr[:, 2] / 2

    ax.barh(y_pos, pct_arr[:, 1], left=-(half_neutral + pct_arr[:, 1]),
            color=colors_div[1], edgecolor="white", linewidth=0.5,
            label=likert_labels[1])
    ax.barh(y_pos, pct_arr[:, 0],
            left=-(half_neutral + pct_arr[:, 1] + pct_arr[:, 0]),
            color=colors_div[0], edgecolor="white", linewidth=0.5,
            label=likert_labels[0])
    ax.barh(y_pos, pct_arr[:, 2], left=-half_neutral,
            color=colors_div[2], edgecolor="white", linewidth=0.5,
            label=likert_labels[2])
    ax.barh(y_pos, pct_arr[:, 3], left=half_neutral,
            color=colors_div[3], edgecolor="white", linewidth=0.5,
            label=likert_labels[3])
    ax.barh(y_pos, pct_arr[:, 4], left=half_neutral + pct_arr[:, 3],
            color=colors_div[4], edgecolor="white", linewidth=0.5,
            label=likert_labels[4])

    ax.set_yticks(y_pos)
    ax.set_yticklabels(policies_sorted, fontsize=10)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("<- Oppose (%)          Support (%) ->", fontsize=11)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend([handles[i] for i in [1, 0, 2, 3, 4]],
              [labels[i] for i in [1, 0, 2, 3, 4]],
              loc="lower right", fontsize=9, ncol=5)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_likert_diverging.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Likert analysis saved")
    return likert_data, summary


# ====================================================================
# 7. HETEROGENEITY BY DEMOGRAPHICS (Report Section 7)
# ====================================================================
def heterogeneity_analysis(dt, bws_scores, likert_data):
    """BWS grouped bar charts + Likert heatmaps for each demographic."""
    bws_mean = bws_scores.copy()
    bws_mean.columns = [POLICY_NAMES[i] for i in range(1, 14)]

    demo_groups = [
        ("Q_D_7", "Ethnicity"),
        ("race_simple", "Race"),
        ("age_grp", "Age Group"),
        ("edu_grp", "Education"),
        ("income_grp", "Income"),
        ("Q_D_10", "Political Party"),
    ]

    for col, label in demo_groups:
        groups = dt[col].dropna()

        # BWS grouped bar chart
        bws_by = bws_mean.loc[groups.index].copy()
        bws_by["group"] = groups.values
        ct_bws = bws_by.groupby("group").mean().round(2)
        ct_bws.to_csv(f"{OUT}/crosstab_bws_by_{col}.csv")

        n_groups = len(ct_bws)
        fig, ax = plt.subplots(figsize=(14, 7))
        x = np.arange(13)
        width = 0.8 / n_groups
        group_names = ct_bws.index.tolist()
        colors_bar = plt.cm.Set2(np.linspace(0, 1, n_groups))
        for i, (grp, color) in enumerate(zip(group_names, colors_bar)):
            ax.bar(x + i * width, ct_bws.loc[grp].values, width,
                   label=grp, color=color, edgecolor="white")
        ax.set_xticks(x + width * (n_groups - 1) / 2)
        ax.set_xticklabels([POLICY_NAMES[j] for j in range(1, 14)],
                           rotation=45, ha="right", fontsize=9)
        ax.set_ylabel("Mean BWS Score")
        ax.set_title(f"Mean BWS Score by {label}", fontweight="bold")
        ax.axhline(0, color="black", linewidth=0.8)
        ax.legend(fontsize=9, loc="best")
        fig.tight_layout()
        fig.savefig(f"{OUT}/fig_bws_bar_by_{col}.png",
                    dpi=200, bbox_inches="tight")
        plt.close(fig)

        # Likert heatmap
        lik_by = likert_data.loc[groups.index].copy()
        lik_by["group"] = groups.values
        ct_lik = lik_by.groupby("group").mean().round(2)
        ct_lik.to_csv(f"{OUT}/crosstab_likert_by_{col}.csv")

        fig_h = max(4, n_groups * 0.9 + 2)
        fig, ax = plt.subplots(figsize=(14, fig_h))
        sns.heatmap(ct_lik, annot=True, fmt=".2f", cmap="RdBu",
                    center=3, linewidths=0.5, ax=ax,
                    cbar_kws={"label": "Mean Support (1-5)"})
        ax.set_title(f"Mean Likert Support by {label}", fontweight="bold")
        ax.set_ylabel("")
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha="right")
        ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=10)
        fig.tight_layout()
        fig.savefig(f"{OUT}/fig_heatmap_likert_by_{col}.png",
                    dpi=200, bbox_inches="tight")
        plt.close(fig)

    print("Heterogeneity analysis saved")


# ====================================================================
# 8. SURVEY QUALITY & FOLLOW-UP (Report Section 8)
# ====================================================================
def followup_analysis(dv):
    """Analyze Q_F_1 through Q_F_4."""
    fu_vars = {
        "Q_F_1_1": "Confidence in answers",
        "Q_F_2_1": "Clarity of statements",
        "Q_F_3_1": "Likelihood to support if real",
        "Q_F_4_1": "Satisfaction with NMDOT",
    }
    rows = []
    for col, label in fu_vars.items():
        vals = pd.to_numeric(dv[col], errors="coerce")
        rows.append({"Question": label, "Mean": round(vals.mean(), 2),
                     "Median": vals.median(), "Std": round(vals.std(), 2),
                     "N": vals.notna().sum()})
    fudf = pd.DataFrame(rows)
    fudf.to_csv(f"{OUT}/followup_summary.csv", index=False)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, (col, label) in zip(axes.flat, fu_vars.items()):
        vals = pd.to_numeric(dv[col], errors="coerce").dropna()
        vals.value_counts().sort_index().plot.bar(
            ax=ax, color="steelblue", edgecolor="white")
        ax.set_title(label, fontsize=11, fontweight="bold")
        ax.set_xlabel("Rating (1-5)")
        ax.set_ylabel("Count")
        ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_followup.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Follow-up analysis saved")
    return fudf


# ====================================================================
# 9. SENTIMENT ANALYSIS (Report Section 9)
# ====================================================================
def sentiment_analysis(dt):
    """Sentiment analysis of Q_F_5 open-ended feedback."""
    responses = dt["Q_F_5"].dropna()
    skip = {"none", "n/a", "na", "no", ".", "none.", "no comment",
            "no comments", "nothing", "nope", "none at this time"}
    substantive = responses[
        ~responses.str.strip().str.lower().isin(skip)
        & (responses.str.len() > 5)
    ]
    print(f"\nSentiment: {len(substantive)} substantive "
          f"(of {len(responses)} non-empty)")

    sentiments = []
    for text in substantive:
        blob = TextBlob(str(text))
        sentiments.append({
            "text": str(text)[:300],
            "polarity": round(blob.sentiment.polarity, 3),
            "subjectivity": round(blob.sentiment.subjectivity, 3),
        })
    sent_df = pd.DataFrame(sentiments)
    sent_df["sentiment"] = pd.cut(
        sent_df["polarity"], bins=[-1.01, -0.1, 0.1, 1.01],
        labels=["Negative", "Neutral", "Positive"])
    dist = sent_df["sentiment"].value_counts()

    print(f"  Positive: {dist.get('Positive', 0)} "
          f"({dist.get('Positive', 0)/len(sent_df)*100:.1f}%)")
    print(f"  Neutral:  {dist.get('Neutral', 0)} "
          f"({dist.get('Neutral', 0)/len(sent_df)*100:.1f}%)")
    print(f"  Negative: {dist.get('Negative', 0)} "
          f"({dist.get('Negative', 0)/len(sent_df)*100:.1f}%)")

    sent_df.to_csv(f"{OUT}/sentiment_qf5.csv", index=False)
    pd.DataFrame({
        "Metric": ["Total open-ended responses", "Substantive responses",
                    "Positive", "Neutral", "Negative",
                    "Mean polarity", "Mean subjectivity"],
        "Value": [len(responses), len(sent_df),
                  dist.get("Positive", 0), dist.get("Neutral", 0),
                  dist.get("Negative", 0),
                  f"{sent_df['polarity'].mean():.3f}",
                  f"{sent_df['subjectivity'].mean():.3f}"],
    }).to_csv(f"{OUT}/sentiment_summary.csv", index=False)

    # Sentiment figure (pie + histogram + scatter)
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    colors_pie = ["#2166ac", "#f7f7f7", "#b2182b"]
    counts = [dist.get(s, 0) for s in ["Positive", "Neutral", "Negative"]]
    axes[0].pie(counts, labels=["Positive", "Neutral", "Negative"],
                colors=colors_pie, autopct="%1.1f%%", startangle=90,
                textprops={"fontsize": 10})
    axes[0].set_title("Sentiment Distribution", fontweight="bold")

    axes[1].hist(sent_df["polarity"], bins=30, color="steelblue",
                 edgecolor="white")
    axes[1].axvline(0, color="black", linewidth=0.8, linestyle="--")
    axes[1].axvline(sent_df["polarity"].mean(), color="red", linestyle="--",
                    label=f"Mean={sent_df['polarity'].mean():.3f}")
    axes[1].set_xlabel("Polarity (-1 = negative, +1 = positive)")
    axes[1].set_ylabel("Count")
    axes[1].set_title("Polarity Distribution", fontweight="bold")
    axes[1].legend()

    colors_sc = sent_df["sentiment"].map(
        {"Positive": "#2166ac", "Neutral": "#999999", "Negative": "#b2182b"})
    axes[2].scatter(sent_df["polarity"], sent_df["subjectivity"],
                    c=colors_sc, alpha=0.5, s=20)
    axes[2].set_xlabel("Polarity")
    axes[2].set_ylabel("Subjectivity")
    axes[2].set_title("Polarity vs. Subjectivity", fontweight="bold")
    axes[2].axvline(0, color="black", linewidth=0.5, linestyle="--")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_sentiment.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # Top positive/negative
    sent_df.nlargest(10, "polarity")[["text", "polarity"]].to_csv(
        f"{OUT}/sentiment_top_positive.csv", index=False)
    sent_df.nsmallest(10, "polarity")[["text", "polarity"]].to_csv(
        f"{OUT}/sentiment_top_negative.csv", index=False)

    # Word frequency
    stopwords = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to",
        "for", "of", "with", "by", "is", "are", "was", "were", "be",
        "been", "being", "have", "has", "had", "do", "does", "did",
        "will", "would", "could", "should", "may", "might", "shall",
        "can", "it", "its", "this", "that", "these", "those", "i",
        "you", "we", "they", "he", "she", "my", "your", "our", "their",
        "me", "us", "him", "her", "not", "no", "if", "so", "as",
        "from", "about", "more", "all", "also", "than", "very",
        "just", "there", "them", "what", "which", "who", "how",
        "when", "where", "am", "need", "like", "think", "make",
    }
    words = []
    for text in substantive:
        tokens = re.findall(r"[a-z]+", str(text).lower())
        words.extend([w for w in tokens if w not in stopwords and len(w) > 2])
    wf_df = pd.DataFrame(Counter(words).most_common(30),
                          columns=["Word", "Count"])
    wf_df.to_csv(f"{OUT}/sentiment_word_freq.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(range(len(wf_df)), wf_df["Count"].values,
            color="steelblue", edgecolor="white")
    ax.set_yticks(range(len(wf_df)))
    ax.set_yticklabels(wf_df["Word"].values, fontsize=9)
    ax.set_xlabel("Frequency")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_word_freq.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("  Sentiment analysis saved")


# ====================================================================
# MAIN
# ====================================================================
def main():
    print("=" * 70)
    print("NMDOT Transportation Policy Survey — Full Analysis")
    print("=" * 70)

    # Section 1: Load, clean, validate
    dt, dv = load_and_clean()
    quota_compliance(dt)

    # Section 2: Sample demographics
    demographics_summary(dt)

    # Section 3: Geographic distribution
    geospatial_analysis(dt)

    # Section 4: Awareness
    awareness_analysis(dt)

    # Section 5: BWS
    bws_scores, bws_agg = bws_analysis(dv)

    # Section 6: Likert
    likert_data, likert_summary = likert_analysis(dv)

    # Section 7: Heterogeneity
    heterogeneity_analysis(dt, bws_scores, likert_data)

    # Section 8: Follow-up
    followup_analysis(dv)

    # Section 9: Sentiment
    sentiment_analysis(dt)

    # Summary
    print("\n" + "=" * 70)
    print("KEY FINDINGS")
    print("=" * 70)
    print(f"\nSample: {len(dt)} responses ({dt['clean'].sum()} clean)")
    print(f"  Valid NM ZIP: {dt['zip_in_nm'].sum()}")

    print("\nTop 3 (BWS):")
    for _, r in bws_agg.head(3).iterrows():
        print(f"  {r['Policy']:30s}  {r['Mean BWS Score']:+.2f}")
    print("Bottom 3 (BWS):")
    for _, r in bws_agg.tail(3).iterrows():
        print(f"  {r['Policy']:30s}  {r['Mean BWS Score']:+.2f}")

    q8 = pd.to_numeric(dt["Q8_1"], errors="coerce")
    print(f"\nRoad condition: mean={q8.mean():.1f}, median={q8.median():.0f}")
    print(f"Open to new funding: {(dt['Q6']=='Yes').mean()*100:.1f}%")
    print(f"\nAll outputs saved to {OUT}/")
    print("=" * 70)


if __name__ == "__main__":
    main()
