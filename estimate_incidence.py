"""
Distributional Incidence vs. Public Acceptance Analysis
========================================================
For each policy, score who bears disproportionate cost along income,
rural/urban, and EV ownership dimensions. Then test whether respondents
support policies aligned with their economic self-interest.

Uses: data/analysis_panel.csv, data/respondent_exposure.csv
Output: output/ tables and figures
"""

import os
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")

PANEL_PATH = "data/analysis_panel.csv"
RESP_PATH = "data/respondent_exposure.csv"
OUT = "output"
os.makedirs(OUT, exist_ok=True)

# ── Policy metadata from survey DOCX ──────────────────────────────────
POLICIES = {
    1:  {"name": "Emission-Based Reg. Fees",
         "short": "Emission Reg.",
         "desc": "Adjust registration fees based on emissions, incentivizing cleaner vehicles while increasing costs for higher-emission cars.",
         # Incidence scores: -1 = group bears disproportionate cost,
         #                    0 = neutral/proportional,
         #                   +1 = group benefits or is exempt
         # Income: low-income own older high-emission cars → pay more
         "inc_low_income": -0.5,
         # Rural: older fleet, higher emissions
         "inc_rural": -0.5,
         # EV owners: zero emissions → lowest fee
         "inc_ev_owner": +1.0,
         "category": "green"},
    2:  {"name": "Green Bonds",
         "short": "Green Bonds",
         "desc": "Issue bonds repaid from future NMDOT budgets to fund electric buses or bike-sharing.",
         "inc_low_income": 0.0,   # deferred cost
         "inc_rural": -0.5,       # funds urban services
         "inc_ev_owner": 0.0,
         "category": "green"},
    3:  {"name": "Clean Car Tax Credit",
         "short": "Clean Car Credit",
         "desc": "Tax credits for electric and clean vehicles, making them more affordable.",
         "inc_low_income": -0.5,  # benefit goes to those who can buy new cars
         "inc_rural": -0.25,      # EV infrastructure urban-concentrated
         "inc_ev_owner": +1.0,    # direct financial benefit
         "category": "ev_specific"},
    4:  {"name": "Carbon Offset Fuel Tax",
         "short": "Carbon Fuel Tax",
         "desc": "Increase fuel taxes to fund renewable energy and reforestation, not road maintenance.",
         "inc_low_income": -1.0,  # regressive flat per-gallon tax
         "inc_rural": -1.0,       # more driving + revenue doesn't fund roads
         "inc_ev_owner": +1.0,    # exempt (no fuel purchase)
         "category": "green"},
    5:  {"name": "Infrastructure Bonds",
         "short": "Infra. Bonds",
         "desc": "Bonds for road repairs, bridges, highway expansions, repaid over 20 years from existing user fees.",
         "inc_low_income": 0.0,   # no new cost
         "inc_rural": +0.5,       # funds roads/bridges benefiting rural
         "inc_ev_owner": 0.0,
         "category": "traditional"},
    6:  {"name": "Fuel Tax Increase",
         "short": "Fuel Tax",
         "desc": "Raise gasoline and diesel taxes for road and bridge improvements.",
         "inc_low_income": -1.0,  # regressive
         "inc_rural": -0.75,      # more driving, no transit alternatives
         "inc_ev_owner": +1.0,    # exempt
         "category": "traditional"},
    7:  {"name": "Increased Reg. Fees",
         "short": "Inc. Reg. Fees",
         "desc": "Increase registration fees, fairly distributing costs among all vehicle owners.",
         "inc_low_income": -0.75, # flat fee = regressive
         "inc_rural": 0.0,        # same fee regardless
         "inc_ev_owner": 0.0,     # same as everyone
         "category": "traditional"},
    8:  {"name": "Weight-Distance Tax",
         "short": "Weight-Dist.",
         "desc": "Increase taxes on heavy-duty trucks to ensure proportional contribution to road maintenance.",
         "inc_low_income": -0.25, # indirect pass-through via prices
         "inc_rural": -0.25,      # depend on trucked goods
         "inc_ev_owner": 0.0,     # not affected
         "category": "traditional"},
    9:  {"name": "EV Electricity Tax",
         "short": "EV Elec. Tax",
         "desc": "Tax on EV electricity use so EV users contribute to infrastructure.",
         "inc_low_income": +0.5,  # progressive (EV owners are high-income)
         "inc_rural": 0.0,
         "inc_ev_owner": -1.0,    # direct cost on EV owners
         "category": "ev_specific"},
    10: {"name": "Express Toll Lanes",
         "short": "Toll Lanes",
         "desc": "Toll lanes for faster travel, generating revenue and managing congestion.",
         "inc_low_income": -0.25, # voluntary but 'Lexus lanes' concern
         "inc_rural": +0.25,      # no rural burden, urban highways only
         "inc_ev_owner": 0.0,
         "category": "other"},
    11: {"name": "Delivery Surcharge",
         "short": "Delivery Fee",
         "desc": "Retail delivery fee addressing delivery vehicles' impact on infrastructure.",
         "inc_low_income": -0.25, # per-delivery fee, mildly regressive
         "inc_rural": 0.0,        # ambiguous direction
         "inc_ev_owner": 0.0,
         "category": "other"},
    12: {"name": "EV Registration Fees",
         "short": "EV Reg. Fees",
         "desc": "Additional registration fees for EVs to compensate for fuel tax losses.",
         "inc_low_income": +0.5,  # progressive (EV owners high-income)
         "inc_rural": 0.0,
         "inc_ev_owner": -1.0,    # direct cost on EV owners
         "category": "ev_specific"},
    13: {"name": "Mileage-Based User Fee",
         "short": "Mileage Fee",
         "desc": "Per-mile charge linking road use directly to revenue generation.",
         "inc_low_income": -0.5,  # proportional to use, but rural low-income drive most
         "inc_rural": -1.0,       # rural NM drives 2-3x urban VMT
         "inc_ev_owner": -0.5,    # EVs would now pay (closes free-rider gap)
         "category": "other"},
}


def load_data():
    """Load panel and create group indicators."""
    print("Loading data...")
    panel = pd.read_csv(PANEL_PATH, low_memory=False)
    resp = pd.read_csv(RESP_PATH, low_memory=False)

    # Income groups
    panel["low_income"] = panel["income_grp"].isin(["<$35k"]).astype(int)
    panel["high_income"] = panel["income_grp"].isin(["$75-150k", "$150k+"]).astype(int)

    # Rural/urban from Census metro/nonmetro classification (USDA RUCC)
    if "rural_census" in panel.columns:
        panel["rural"] = panel["rural_census"].fillna(0).astype(int)
    elif "rural_census" in resp.columns:
        rc = resp.set_index("ResponseId")["rural_census"]
        panel["rural"] = panel["ResponseId"].map(rc).fillna(0).astype(int)
    else:
        panel["rural"] = 0

    # Demographics for controls
    panel["female"] = (panel["Q_D_2"] == "Female").astype(int)
    panel["hispanic"] = (panel["Q_D_7"] == "Hispanic, Latino, or Spanish Origin").astype(int)
    panel["democrat"] = (panel["Q_D_10"] == "Democrat").astype(int)
    panel["republican"] = (panel["Q_D_10"] == "Republican").astype(int)
    panel["age_18_34"] = (panel["age_grp"] == "18-34").astype(int)
    panel["age_35_54"] = (panel["age_grp"] == "35-54").astype(int)
    panel["edu_bachelors_plus"] = panel["edu_grp"].isin(
        ["Bachelor's", "Graduate"]).astype(int)

    # Attach incidence scores to each row
    panel["inc_low_income"] = panel["policy_id"].map(
        {k: v["inc_low_income"] for k, v in POLICIES.items()})
    panel["inc_rural"] = panel["policy_id"].map(
        {k: v["inc_rural"] for k, v in POLICIES.items()})
    panel["inc_ev_owner"] = panel["policy_id"].map(
        {k: v["inc_ev_owner"] for k, v in POLICIES.items()})

    # Compute personal incidence: how much does this policy cost ME?
    # Positive = costs me more; negative = I benefit or am exempt
    panel["personal_burden"] = (
        panel["low_income"] * (-panel["inc_low_income"]) +  # flip sign: inc_low_income<0 means costs them
        panel["rural"] * (-panel["inc_rural"]) +
        panel["ev_owner"] * (-panel["inc_ev_owner"])
    )

    print(f"  Panel: {len(panel)} rows, {panel['ResponseId'].nunique()} respondents")
    print(f"  Low income: {panel.groupby('ResponseId')['low_income'].first().mean()*100:.1f}%")
    print(f"  Rural: {panel.groupby('ResponseId')['rural'].first().mean()*100:.1f}%")
    print(f"  EV owner: {panel.groupby('ResponseId')['ev_owner'].first().mean()*100:.1f}%")
    return panel


# ====================================================================
# 1. DESCRIPTIVE: Incidence × Acceptance Table
# ====================================================================
def incidence_acceptance_table(panel):
    """For each policy, show incidence scores alongside acceptance measures."""
    print("\n--- Incidence × Acceptance Table ---")
    rows = []
    for pid in range(1, 14):
        p = POLICIES[pid]
        sub = panel[panel["policy_id"] == pid]
        rows.append({
            "Policy": p["short"],
            "Category": p["category"],
            "Inc: Low-Income": p["inc_low_income"],
            "Inc: Rural": p["inc_rural"],
            "Inc: EV Owner": p["inc_ev_owner"],
            "BWS Score": round(sub["bws_score"].mean(), 2),
            "Likert Mean": round(sub["likert"].mean(), 2),
            "Support %": round((sub["likert"] >= 4).mean() * 100, 1),
        })
    tdf = pd.DataFrame(rows)
    tdf = tdf.sort_values("BWS Score", ascending=False)
    tdf.to_csv(f"{OUT}/incidence_acceptance_table.csv", index=False)
    print(tdf.to_string(index=False))
    return tdf


# ====================================================================
# 2. GROUP-LEVEL: Do affected groups oppose costly policies?
# ====================================================================
def group_acceptance_comparison(panel):
    """Compare BWS scores between affected vs unaffected groups for each policy."""
    print("\n--- Group Acceptance Comparison ---")

    comparisons = [
        ("low_income", "high_income", "Low vs High Income"),
        ("rural", None, "Rural vs Urban"),
        ("ev_owner", None, "EV Owner vs Non-Owner"),
    ]

    all_results = []
    for group_col, contrast_col, label in comparisons:
        print(f"\n  {label}:")
        for pid in range(1, 14):
            p = POLICIES[pid]
            sub = panel[panel["policy_id"] == pid]

            g1 = sub[sub[group_col] == 1]["bws_score"]
            if contrast_col:
                g0 = sub[sub[contrast_col] == 1]["bws_score"]
                g0_label = contrast_col
            else:
                g0 = sub[sub[group_col] == 0]["bws_score"]
                g0_label = f"non-{group_col}"

            diff = g1.mean() - g0.mean()
            from scipy.stats import ttest_ind
            t, pval = ttest_ind(g1, g0, nan_policy="omit")
            stars = "***" if pval < 0.01 else "**" if pval < 0.05 else "*" if pval < 0.1 else ""

            # Expected direction based on incidence
            inc_key = f"inc_{group_col}"
            expected = POLICIES[pid].get(inc_key, 0)
            # If incidence is negative (costs the group), we expect lower support (diff < 0)
            aligned = "YES" if (expected < 0 and diff < 0) or (expected > 0 and diff > 0) or expected == 0 else "NO"

            all_results.append({
                "Comparison": label, "Policy": p["short"],
                "Incidence": expected,
                "Group Mean": round(g1.mean(), 3),
                "Contrast Mean": round(g0.mean(), 3),
                "Diff": round(diff, 3),
                "t": round(t, 3), "p": round(pval, 3),
                "Self-Interest Aligned": aligned,
            })

            if abs(diff) > 0.15 or pval < 0.1:
                print(f"    {p['short']:20s}  inc={expected:+.2f}  "
                      f"diff={diff:+.3f}  t={t:+.2f}{stars:3s}  "
                      f"aligned={aligned}")

    rdf = pd.DataFrame(all_results)
    rdf.to_csv(f"{OUT}/group_acceptance_comparison.csv", index=False)
    return rdf


# ====================================================================
# 3. REGRESSION: Self-interest alignment
# ====================================================================
def self_interest_regression(panel):
    """Test whether personal burden predicts lower support."""
    print("\n--- Self-Interest Regressions ---")
    policy_dummies = " + ".join([f"C(policy_id, Treatment({pid}))"
                                  for pid in [1]])
    # Simpler: use policy_id as categorical
    # Race dummies (base: White)
    panel["race_black"] = (panel["race_simple"] == "Black").astype(int)
    panel["race_asian"] = (panel["race_simple"] == "Asian").astype(int)
    panel["race_aian"] = (panel["race_simple"] == "AI/AN").astype(int)
    panel["race_multi"] = (panel["race_simple"] == "Multiracial").astype(int)
    panel["race_other"] = (panel["race_simple"] == "Other").astype(int)

    controls = ("female + hispanic + democrat + republican + "
                "age_18_34 + age_35_54 + edu_bachelors_plus + "
                "race_black + race_asian + race_aian + race_multi + race_other")

    results = {}

    # Model 1: Personal burden → BWS
    print("\n  Model 1: BWS ~ personal_burden + policy FE + controls")
    m1 = smf.ols(
        f"bws_score ~ personal_burden + C(policy_id) + {controls}",
        data=panel.dropna(subset=["personal_burden", "bws_score"])
    ).fit(cov_type="cluster", cov_kwds={"groups": panel.dropna(
        subset=["personal_burden", "bws_score"])["ResponseId"]})
    b = m1.params["personal_burden"]
    se = m1.bse["personal_burden"]
    p = m1.pvalues["personal_burden"]
    stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""
    print(f"    personal_burden: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}")
    print(f"    R² = {m1.rsquared:.4f}")
    results["M1_bws"] = m1

    # Model 2: Separate channels
    print("\n  Model 2: BWS ~ income_burden + rural_burden + ev_burden + FE + controls")
    panel["income_burden"] = panel["low_income"] * (-panel["inc_low_income"])
    panel["rural_burden"] = panel["rural"] * (-panel["inc_rural"])
    panel["ev_burden"] = panel["ev_owner"] * (-panel["inc_ev_owner"])

    m2 = smf.ols(
        f"bws_score ~ income_burden + rural_burden + ev_burden + "
        f"C(policy_id) + {controls}",
        data=panel.dropna(subset=["income_burden", "bws_score"])
    ).fit(cov_type="cluster", cov_kwds={"groups": panel.dropna(
        subset=["income_burden", "bws_score"])["ResponseId"]})
    for v in ["income_burden", "rural_burden", "ev_burden"]:
        b = m2.params[v]
        se = m2.bse[v]
        p = m2.pvalues[v]
        stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""
        print(f"    {v:20s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}")
    print(f"    R² = {m2.rsquared:.4f}")
    results["M2_channels"] = m2

    # Model 3: Likert robustness
    print("\n  Model 3: Likert ~ personal_burden + policy FE + controls")
    m3 = smf.ols(
        f"likert ~ personal_burden + C(policy_id) + {controls}",
        data=panel.dropna(subset=["personal_burden", "likert"])
    ).fit(cov_type="cluster", cov_kwds={"groups": panel.dropna(
        subset=["personal_burden", "likert"])["ResponseId"]})
    b = m3.params["personal_burden"]
    se = m3.bse["personal_burden"]
    p = m3.pvalues["personal_burden"]
    stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""
    print(f"    personal_burden: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}")
    print(f"    R² = {m3.rsquared:.4f}")
    results["M3_likert"] = m3

    # Model 4: Heterogeneous self-interest by awareness
    print("\n  Model 4: Does awareness strengthen self-interest?")
    panel["aware_rates"] = panel["aware_tax_rates"] if "aware_tax_rates" in panel.columns else 0
    panel["burden_x_aware"] = panel["personal_burden"] * panel["aware_rates"]
    m4 = smf.ols(
        f"bws_score ~ personal_burden + burden_x_aware + aware_rates + "
        f"C(policy_id) + {controls}",
        data=panel.dropna(subset=["personal_burden", "bws_score", "aware_rates"])
    ).fit(cov_type="cluster", cov_kwds={"groups": panel.dropna(
        subset=["personal_burden", "bws_score", "aware_rates"])["ResponseId"]})
    for v in ["personal_burden", "burden_x_aware", "aware_rates"]:
        if v in m4.params:
            b = m4.params[v]
            se = m4.bse[v]
            p = m4.pvalues[v]
            stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""
            print(f"    {v:20s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}")
    print(f"    R² = {m4.rsquared:.4f}")
    results["M4_awareness"] = m4

    # Model 5: Heterogeneous by party
    print("\n  Model 5: Does party moderate self-interest?")
    panel["burden_x_dem"] = panel["personal_burden"] * panel["democrat"]
    panel["burden_x_rep"] = panel["personal_burden"] * panel["republican"]
    m5 = smf.ols(
        f"bws_score ~ personal_burden + burden_x_dem + burden_x_rep + "
        f"democrat + republican + C(policy_id) + "
        f"female + hispanic + age_18_34 + age_35_54 + edu_bachelors_plus",
        data=panel.dropna(subset=["personal_burden", "bws_score"])
    ).fit(cov_type="cluster", cov_kwds={"groups": panel.dropna(
        subset=["personal_burden", "bws_score"])["ResponseId"]})
    for v in ["personal_burden", "burden_x_dem", "burden_x_rep"]:
        if v in m5.params:
            b = m5.params[v]
            se = m5.bse[v]
            p = m5.pvalues[v]
            stars = "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""
            print(f"    {v:20s}: {b:+.4f} ({se:.4f}) p={p:.4f} {stars}")
    print(f"    R² = {m5.rsquared:.4f}")
    results["M5_party"] = m5

    return results


# ====================================================================
# 4. FIGURES
# ====================================================================
def plot_incidence_vs_acceptance(panel):
    """Scatter: incidence score vs. mean BWS, colored by policy category."""
    print("\n--- Generating figures ---")

    cat_colors = {"ev_specific": "#2166ac", "green": "#4dac26",
                  "traditional": "#b2182b", "other": "#999999"}

    # ── Figure A: Low-income incidence vs. low-income BWS ──
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    for ax, (group_col, inc_key, title) in zip(axes, [
        ("low_income", "inc_low_income", "Low-Income Respondents"),
        ("rural", "inc_rural", "Rural Respondents"),
        ("ev_owner", "inc_ev_owner", "EV Owners"),
    ]):
        for pid in range(1, 14):
            p = POLICIES[pid]
            sub = panel[(panel["policy_id"] == pid) & (panel[group_col] == 1)]
            x = p[inc_key]
            y = sub["bws_score"].mean()
            ax.scatter(x, y, s=100, color=cat_colors[p["category"]],
                       zorder=5, edgecolors="white", linewidth=0.5)
            ax.annotate(p["short"], (x, y), fontsize=7,
                        textcoords="offset points", xytext=(5, 5))

        ax.axhline(0, color="black", linewidth=0.5, linestyle="--")
        ax.axvline(0, color="black", linewidth=0.5, linestyle="--")
        ax.set_xlabel("Incidence Score\n(-1 = costs group more, +1 = benefits group)",
                      fontsize=9)
        ax.set_ylabel("Mean BWS Score (group members only)", fontsize=9)
        ax.set_title(title, fontweight="bold")

        # Fit line
        xs, ys = [], []
        for pid in range(1, 14):
            p = POLICIES[pid]
            sub = panel[(panel["policy_id"] == pid) & (panel[group_col] == 1)]
            xs.append(p[inc_key])
            ys.append(sub["bws_score"].mean())
        z = np.polyfit(xs, ys, 1)
        xline = np.linspace(min(xs) - 0.1, max(xs) + 0.1, 100)
        ax.plot(xline, np.polyval(z, xline), color="gray", linestyle="--",
                alpha=0.5)
        corr = np.corrcoef(xs, ys)[0, 1]
        ax.text(0.05, 0.95, f"r = {corr:.2f}", transform=ax.transAxes,
                fontsize=10, va="top")

    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
               markersize=8, label=l)
        for l, c in [("EV-specific", "#2166ac"), ("Green", "#4dac26"),
                     ("Traditional", "#b2182b"), ("Other", "#999999")]
    ]
    axes[2].legend(handles=legend_elements, loc="lower right", fontsize=8)

    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_incidence_vs_acceptance.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)
    print("  Incidence vs acceptance scatter saved")

    # ── Figure B: Revenue-Acceptance-Equity frontier ──
    revenue_estimates = {
        1: 0, 2: 0, 3: -20,  # credit = revenue cost
        4: 34, 5: 300, 6: 34, 7: 45, 8: 22,
        9: 2, 10: 20, 11: 10, 12: 2, 13: 400,
    }
    # Revenue notes: fuel tax +5c=$34M, reg fee +$25=$45M, WDT +20%=$22M,
    # bonds=~$300M one-time (annualized ~$15M/yr but shown as capacity),
    # mileage 1.5c/mi=$400M, EV fees are tiny with 15k EVs

    # Equity score: average of absolute incidence scores (lower = more equitable)
    equity = {}
    for pid in range(1, 14):
        p = POLICIES[pid]
        equity[pid] = 1 - np.mean([abs(p["inc_low_income"]),
                                    abs(p["inc_rural"]),
                                    abs(p["inc_ev_owner"])])

    fig, ax = plt.subplots(figsize=(12, 8))
    for pid in range(1, 14):
        p = POLICIES[pid]
        sub = panel[panel["policy_id"] == pid]
        x = revenue_estimates[pid]
        y = sub["bws_score"].mean()
        eq = equity[pid]
        size = eq * 300 + 50  # larger = more equitable

        ax.scatter(x, y, s=size, color=cat_colors[p["category"]],
                   alpha=0.7, edgecolors="black", linewidth=0.5, zorder=5)
        ax.annotate(p["short"], (x, y), fontsize=8,
                    textcoords="offset points", xytext=(8, 5))

    ax.axhline(0, color="black", linewidth=0.5, linestyle="--")
    ax.set_xlabel("Estimated Annual Revenue ($M)", fontsize=11)
    ax.set_ylabel("Mean BWS Score (Public Acceptance)", fontsize=11)
    ax.set_title("Revenue-Acceptance Frontier\n(bubble size = equity score)",
                 fontweight="bold")

    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
               markersize=8, label=l)
        for l, c in [("EV-specific", "#2166ac"), ("Green", "#4dac26"),
                     ("Traditional", "#b2182b"), ("Other", "#999999")]
    ]
    ax.legend(handles=legend_elements, loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_revenue_acceptance_frontier.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)
    print("  Revenue-acceptance frontier saved")

    # ── Figure C: Self-interest alignment by group ──
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))

    for ax, (group_col, group_label) in zip(axes, [
        ("low_income", "Low Income (<$35k)"),
        ("rural", "Rural"),
        ("ev_owner", "EV Owner"),
    ]):
        # For each policy, show group mean vs non-group mean
        policies_sorted = []
        for pid in range(1, 14):
            sub = panel[panel["policy_id"] == pid]
            g1 = sub[sub[group_col] == 1]["bws_score"].mean()
            g0 = sub[sub[group_col] == 0]["bws_score"].mean()
            policies_sorted.append({
                "pid": pid, "name": POLICIES[pid]["short"],
                "group": g1, "other": g0, "diff": g1 - g0,
            })
        pdf = pd.DataFrame(policies_sorted).sort_values("diff")

        y = range(len(pdf))
        ax.barh(y, pdf["diff"], color=["#b2182b" if d < 0 else "#2166ac"
                for d in pdf["diff"]], edgecolor="white")
        ax.set_yticks(y)
        ax.set_yticklabels(pdf["name"], fontsize=9)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel(f"BWS Difference ({group_label} - Others)")
        ax.set_title(group_label, fontweight="bold")

    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_self_interest_by_group.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)
    print("  Self-interest by group saved")


# ====================================================================
# MAIN
# ====================================================================
def main():
    print("=" * 70)
    print("Distributional Incidence vs. Public Acceptance")
    print("=" * 70)

    panel = load_data()

    # 1. Descriptive table
    inc_table = incidence_acceptance_table(panel)

    # 2. Group comparisons
    comp_df = group_acceptance_comparison(panel)

    # 3. Self-interest regressions
    reg_results = self_interest_regression(panel)

    # 4. Figures
    plot_incidence_vs_acceptance(panel)

    # Summary
    print("\n" + "=" * 70)
    print("KEY FINDINGS")
    print("=" * 70)

    # Count aligned vs misaligned
    aligned = comp_df[comp_df["Incidence"] != 0]
    n_aligned = (aligned["Self-Interest Aligned"] == "YES").sum()
    n_total = len(aligned)
    print(f"\nSelf-interest alignment: {n_aligned}/{n_total} "
          f"({n_aligned/n_total*100:.0f}%) of policy-group pairs "
          f"show expected direction")

    # Significant results
    sig = comp_df[(comp_df["p"] < 0.1) & (comp_df["Incidence"] != 0)]
    if len(sig) > 0:
        print(f"\nStatistically significant (p<0.1):")
        for _, r in sig.iterrows():
            print(f"  {r['Comparison']:25s}  {r['Policy']:20s}  "
                  f"diff={r['Diff']:+.3f}  p={r['p']:.3f}  "
                  f"aligned={r['Self-Interest Aligned']}")

    print(f"\nAll outputs saved to {OUT}/")
    print("=" * 70)


if __name__ == "__main__":
    main()
