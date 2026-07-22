"""
Dynamic Revenue Projection Model (10-year NPV)
================================================
Projects annual revenue for each of 13 policies from 2025-2035,
accounting for declining gasoline consumption, growing EV fleet,
and bond amortization. Outputs 10-year NPV for apples-to-apples
comparison on the revenue-acceptance frontier.

NM-specific parameters from NMDOT, FHWA, NM Legislature (FY2025).
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = "output"
os.makedirs(OUT, exist_ok=True)

# ── Base Year Parameters (2025) ────────────────────────────────────────
BASE_YEAR = 2025
HORIZON = 10  # project through 2035
DISCOUNT_RATE = 0.05  # 5% real discount rate

# Fleet & consumption
GAS_GALLONS_2025 = 680e6        # gallons/yr (from $6.8M per 1¢)
DIESEL_GALLONS_2025 = 640e6     # gallons/yr
REGISTERED_VEHICLES_2025 = 1.783e6
VMT_2025 = 26.8e9              # vehicle miles traveled
EV_FLEET_2025 = 15_000          # BEV + PHEV

# Growth/decline rates
# NOTE: EIA data shows NM gas consumption NOT yet declining (recovered
# to 2017 levels post-COVID). Decline driven by EV displacement +
# modest efficiency gains, not a secular trend yet.
FUEL_EFFICIENCY_GAIN = 0.01     # 1%/yr from MPG improvement alone
                                # (EV displacement handled separately)
EV_GROWTH_RATE = 0.30           # 30%/yr fleet growth (between current
                                # 50%+ sales growth and logistic slowdown)
EV_FLEET_CAP = 250_000          # logistic ceiling (~14% of fleet)
VMT_GROWTH = 0.005              # 0.5%/yr VMT growth (population + sprawl)
VEHICLE_REG_GROWTH = 0.005      # 0.5%/yr

# Bond parameters (from survey: "repaid over 20 years")
BOND_RATE = 0.05                # 5% coupon (AA-rated state bonds)
BOND_TERM = 20                  # years

# Toll lane parameters
# I-25 ABQ AADT ~204,000 (NMDOT); Big I interchange ~400,000 combined
# NM has ZERO existing toll infrastructure — no feasibility studies exist
TOLL_AADT_I25 = 204_000         # I-25 through ABQ (NMDOT/Legislature)
TOLL_AADT_I40 = 160_000         # I-40 through ABQ (estimated)
TOLL_AADT_TOTAL = TOLL_AADT_I25 + TOLL_AADT_I40  # ~364,000
TOLL_CAPTURE_RATE = 0.05        # 5% capture (conservative — no toll culture in NM)
TOLL_PRICE = 2.00               # $2 per trip
TOLL_OPERATING_DAYS = 365

# Delivery surcharge
DELIVERIES_PER_CAPITA = 25      # ~25 deliveries/person/yr (national avg)
NM_POPULATION = 2.12e6
DELIVERY_GROWTH = 0.03          # 3%/yr e-commerce growth

# EV electricity consumption
EV_KWH_PER_YEAR = 3_500        # avg kWh/yr per EV


def ev_fleet_path(years):
    """Logistic EV fleet growth with ceiling."""
    fleet = np.zeros(len(years))
    fleet[0] = EV_FLEET_2025
    for i in range(1, len(years)):
        growth = fleet[i-1] * EV_GROWTH_RATE * (1 - fleet[i-1] / EV_FLEET_CAP)
        fleet[i] = fleet[i-1] + growth
    return fleet


def gas_consumption_path(years, ev_fleet):
    """Gasoline consumption declining with efficiency gains + EV displacement."""
    gas = np.zeros(len(years))
    gas[0] = GAS_GALLONS_2025
    for i in range(1, len(years)):
        # Efficiency improvement reduces consumption
        efficiency_effect = gas[i-1] * (1 - FUEL_EFFICIENCY_GAIN)
        # Additional EV displacement: new EVs replace ~12,000 mi/yr at 25 MPG = 480 gal/yr
        new_evs = ev_fleet[i] - ev_fleet[i-1]
        ev_displacement = new_evs * 480  # gallons displaced per new EV
        gas[i] = max(efficiency_effect - ev_displacement, gas[0] * 0.3)  # floor at 30%
    return gas


def bond_annual_payment(principal, rate, term):
    """Fixed annual debt service (level payment amortization)."""
    if rate == 0:
        return principal / term
    return principal * rate / (1 - (1 + rate) ** (-term))


def npv(cashflows, rate):
    """Net present value of annual cashflows."""
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cashflows))


def project_revenues():
    """Build 10-year revenue projections for all 13 policies."""
    years = np.arange(BASE_YEAR, BASE_YEAR + HORIZON + 1)
    n = len(years)

    # Common paths
    ev_fleet = ev_fleet_path(years)
    gas_gal = gas_consumption_path(years, ev_fleet)
    vmt = VMT_2025 * (1 + VMT_GROWTH) ** np.arange(n)
    vehicles = REGISTERED_VEHICLES_2025 * (1 + VEHICLE_REG_GROWTH) ** np.arange(n)
    deliveries = NM_POPULATION * DELIVERIES_PER_CAPITA * (1 + DELIVERY_GROWTH) ** np.arange(n)

    print("=" * 70)
    print("Fleet & Consumption Projections")
    print("=" * 70)
    print(f"{'Year':>6} {'Gas (M gal)':>12} {'EV Fleet':>10} {'VMT (B)':>10} {'Vehicles (M)':>13}")
    for i in [0, 2, 5, 10]:
        print(f"{years[i]:6d} {gas_gal[i]/1e6:12.0f} {ev_fleet[i]:10,.0f} "
              f"{vmt[i]/1e9:10.1f} {vehicles[i]/1e6:13.3f}")

    # ── Revenue projections by policy ──
    policies = {}

    # 1. Emission-Based Reg Fees: revenue-neutral redesign
    policies[1] = {
        "name": "Emission-Based Reg. Fees",
        "annual": np.zeros(n),  # revenue-neutral
        "assumption": "Revenue-neutral: redistributes existing fees, no net new revenue",
    }

    # 2. Green Bonds: $250M issuance, annualized debt service
    bond_principal_green = 250e6
    annual_ds_green = bond_annual_payment(bond_principal_green, BOND_RATE, BOND_TERM)
    policies[2] = {
        "name": "Green Bonds",
        "annual": np.full(n, annual_ds_green),  # annual spending power = debt service
        "assumption": f"${bond_principal_green/1e6:.0f}M issuance at {BOND_RATE*100:.0f}% over {BOND_TERM}yr → ${annual_ds_green/1e6:.1f}M/yr debt service",
    }

    # 3. Clean Car Tax Credit: revenue COST
    credit_per_ev = 5000
    # Cost = credit × new EV sales per year (approx = fleet growth)
    new_ev_sales = np.diff(ev_fleet, prepend=ev_fleet[0] / (1 + EV_GROWTH_RATE))
    policies[3] = {
        "name": "Clean Car Tax Credit",
        "annual": -new_ev_sales * credit_per_ev,
        "assumption": f"${credit_per_ev:,} credit × new EV sales/yr. Revenue COST that grows with adoption.",
    }

    # 4. Carbon Offset Fuel Tax: +5¢/gal, revenue to environmental projects
    rate_carbon = 0.05
    policies[4] = {
        "name": "Carbon Offset Fuel Tax",
        "annual": gas_gal * rate_carbon,
        "assumption": f"+{rate_carbon*100:.0f}¢/gal × declining gasoline consumption. Revenue does NOT fund roads.",
    }

    # 5. Infrastructure Bonds: $300M, repaid from existing user fees
    bond_principal_infra = 300e6
    annual_ds_infra = bond_annual_payment(bond_principal_infra, BOND_RATE, BOND_TERM)
    policies[5] = {
        "name": "Infrastructure Bonds",
        "annual": np.full(n, annual_ds_infra),
        "assumption": f"${bond_principal_infra/1e6:.0f}M issuance at {BOND_RATE*100:.0f}% over {BOND_TERM}yr → ${annual_ds_infra/1e6:.1f}M/yr debt service from existing fees",
    }

    # 6. Fuel Tax Increase: +5¢/gal
    rate_fuel = 0.05
    policies[6] = {
        "name": "Fuel Tax Increase",
        "annual": gas_gal * rate_fuel,
        "assumption": f"+{rate_fuel*100:.0f}¢/gal × declining gasoline consumption. Funds roads.",
    }

    # 7. Increased Reg Fees: +$25/vehicle
    fee_increase = 25
    policies[7] = {
        "name": "Increased Reg. Fees",
        "annual": vehicles * fee_increase,
        "assumption": f"+${fee_increase}/vehicle × growing vehicle base. Stable, EV-proof.",
    }

    # 8. Weight-Distance Tax: +20% on current $108.3M
    wdt_base = 108.3e6
    wdt_increase = 0.20
    # WDT grows slowly with freight VMT
    freight_growth = 1.01  # 1%/yr
    policies[8] = {
        "name": "Weight-Distance Tax",
        "annual": wdt_base * wdt_increase * freight_growth ** np.arange(n),
        "assumption": f"+{wdt_increase*100:.0f}% on ${wdt_base/1e6:.1f}M base, 1%/yr freight growth",
    }

    # 9. EV Electricity Tax: 2¢/kWh
    ev_tax_rate = 0.02  # $/kWh
    policies[9] = {
        "name": "EV Electricity Tax",
        "annual": ev_fleet * EV_KWH_PER_YEAR * ev_tax_rate,
        "assumption": f"{ev_tax_rate*100:.0f}¢/kWh × {EV_KWH_PER_YEAR:,} kWh/yr × growing EV fleet",
    }

    # 10. Express Toll Lanes: I-25 + I-40 ABQ
    toll_annual = (TOLL_AADT_TOTAL * TOLL_CAPTURE_RATE * TOLL_PRICE
                   * TOLL_OPERATING_DAYS)
    # Grows with traffic
    traffic_growth = 1.01
    policies[10] = {
        "name": "Express Toll Lanes",
        "annual": toll_annual * traffic_growth ** np.arange(n),
        "assumption": f"{TOLL_AADT_TOTAL:,} AADT × {TOLL_CAPTURE_RATE*100:.0f}% capture × ${TOLL_PRICE:.2f}/trip, I-25 + I-40 ABQ",
    }

    # 11. Delivery Surcharge: $0.28/delivery
    surcharge = 0.28
    policies[11] = {
        "name": "Delivery Surcharge",
        "annual": deliveries * surcharge,
        "assumption": f"${surcharge}/delivery × {DELIVERIES_PER_CAPITA} deliveries/capita × {DELIVERY_GROWTH*100:.0f}%/yr growth",
    }

    # 12. EV Registration Fees: $120/yr BEV, simplified to $100 avg
    ev_reg_fee = 100
    policies[12] = {
        "name": "EV Registration Fees",
        "annual": ev_fleet * ev_reg_fee,
        "assumption": f"${ev_reg_fee}/yr average × growing EV fleet",
    }

    # 13. Mileage-Based User Fee: 1.5¢/mi
    mbuf_rate = 0.015
    policies[13] = {
        "name": "Mileage-Based User Fee",
        "annual": vmt * mbuf_rate,
        "assumption": f"{mbuf_rate*100:.1f}¢/mi × total VMT (grows with population)",
    }

    return years, policies, ev_fleet, gas_gal


def compute_npvs(years, policies):
    """Compute 10-year NPV for each policy."""
    results = []
    print("\n" + "=" * 90)
    print(f"{'Policy':<30} {'Year 1 ($M)':>12} {'Year 5 ($M)':>12} {'Year 10 ($M)':>13} {'10yr NPV ($M)':>14}")
    print("-" * 90)

    for pid in range(1, 14):
        p = policies[pid]
        annual = p["annual"]
        npv_val = npv(annual, DISCOUNT_RATE)
        results.append({
            "policy_id": pid,
            "name": p["name"],
            "year_1": annual[0] / 1e6,
            "year_5": annual[5] / 1e6 if len(annual) > 5 else 0,
            "year_10": annual[10] / 1e6 if len(annual) > 10 else 0,
            "npv_10yr": npv_val / 1e6,
            "assumption": p["assumption"],
            "trajectory": "declining" if annual[-1] < annual[0] * 0.9 else
                          "growing" if annual[-1] > annual[0] * 1.1 else "stable",
        })
        print(f"{p['name']:<30} {annual[0]/1e6:12.1f} {annual[5]/1e6:12.1f} "
              f"{annual[10]/1e6:13.1f} {npv_val/1e6:14.1f}")

    return pd.DataFrame(results).sort_values("npv_10yr", ascending=False)


def plot_trajectories(years, policies):
    """Plot annual revenue paths for all policies."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # Group by trajectory type
    groups = {
        "Declining (fuel-based)": [4, 6],
        "Growing (EV-based)": [3, 9, 12],
        "Stable": [5, 2, 7, 8, 10, 11, 13],
        "Selected comparison": [6, 9, 12, 13, 7],
    }

    colors = plt.cm.tab10(np.linspace(0, 1, 14))

    for ax, (title, pids) in zip(axes.flat, groups.items()):
        for pid in pids:
            p = policies[pid]
            ax.plot(years, p["annual"] / 1e6, label=p["name"],
                    linewidth=2, color=colors[pid-1])
        ax.set_xlabel("Year")
        ax.set_ylabel("Annual Revenue ($M)")
        ax.set_title(title, fontweight="bold")
        ax.legend(fontsize=8, loc="best")
        ax.axhline(0, color="black", linewidth=0.5)
        ax.set_xlim(years[0], years[-1])

    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_revenue_trajectories.png", dpi=200,
                bbox_inches="tight")
    plt.close(fig)
    print("\nTrajectory plot saved")


def plot_npv_frontier(npv_df):
    """Revenue-acceptance frontier using 10-year NPV."""
    # Load acceptance data
    panel = pd.read_csv("data/analysis_panel.csv", low_memory=False)

    cat_colors = {"ev_specific": "#2166ac", "green": "#4dac26",
                  "traditional": "#b2182b", "other": "#999999"}
    categories = {
        1: "green", 2: "green", 3: "ev_specific", 4: "green",
        5: "traditional", 6: "traditional", 7: "traditional",
        8: "traditional", 9: "ev_specific", 10: "other",
        11: "other", 12: "ev_specific", 13: "other",
    }

    fig, ax = plt.subplots(figsize=(12, 8))

    for _, r in npv_df.iterrows():
        pid = r["policy_id"]
        sub = panel[panel["policy_id"] == pid]
        bws = sub["bws_score"].mean()
        npv_val = r["npv_10yr"]
        cat = categories[pid]
        traj = r["trajectory"]

        marker = "^" if traj == "growing" else "v" if traj == "declining" else "o"
        ax.scatter(npv_val, bws, s=120, color=cat_colors[cat],
                   marker=marker, edgecolors="black", linewidth=0.5, zorder=5)
        ax.annotate(r["name"], (npv_val, bws), fontsize=8,
                    textcoords="offset points", xytext=(8, 5))

    ax.axhline(0, color="black", linewidth=0.5, linestyle="--")
    ax.axvline(0, color="black", linewidth=0.5, linestyle="--")
    ax.set_xlabel("10-Year NPV of Revenue ($M, 5% discount rate)", fontsize=11)
    ax.set_ylabel("Mean BWS Score (Public Acceptance)", fontsize=11)
    ax.set_title("Revenue-Acceptance Frontier (10-Year NPV)", fontweight="bold")

    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=c,
               markersize=8, label=l)
        for l, c in [("EV-specific", "#2166ac"), ("Green", "#4dac26"),
                     ("Traditional", "#b2182b"), ("Other", "#999999")]
    ] + [
        Line2D([0], [0], marker="^", color="w", markerfacecolor="gray",
               markersize=8, label="Growing revenue"),
        Line2D([0], [0], marker="v", color="w", markerfacecolor="gray",
               markersize=8, label="Declining revenue"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="gray",
               markersize=8, label="Stable revenue"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", fontsize=8)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig_npv_frontier.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("NPV frontier plot saved")


def portfolio_analysis(npv_df):
    """Find policy portfolios that close a target funding gap."""
    panel = pd.read_csv("data/analysis_panel.csv", low_memory=False)

    # Target: $100M/yr gap (inflation erosion + EV displacement)
    TARGET_NPV = 100 * 8.11  # $100M/yr × 10yr annuity factor at 5% ≈ $811M NPV
    print(f"\n{'='*70}")
    print(f"Portfolio Analysis: Close ${TARGET_NPV/10:.0f}M/yr gap (NPV ${TARGET_NPV:.0f}M)")
    print(f"{'='*70}")

    # Get acceptance for each policy
    accept = {}
    for pid in range(1, 14):
        sub = panel[panel["policy_id"] == pid]
        accept[pid] = {
            "bws": sub["bws_score"].mean(),
            "support_pct": (sub["likert"] >= 4).mean() * 100,
        }

    # Enumerate 2-3 policy portfolios
    from itertools import combinations
    npv_dict = dict(zip(npv_df["policy_id"], npv_df["npv_10yr"]))

    portfolios = []
    for size in [2, 3]:
        for combo in combinations(range(1, 14), size):
            total_npv = sum(npv_dict.get(p, 0) for p in combo)
            if total_npv < TARGET_NPV * 0.8:  # within 80% of target
                continue
            min_support = min(accept[p]["support_pct"] for p in combo)
            avg_bws = np.mean([accept[p]["bws"] for p in combo])
            names = [npv_df[npv_df["policy_id"]==p]["name"].iloc[0] for p in combo]

            portfolios.append({
                "policies": " + ".join(names),
                "policy_ids": combo,
                "n_policies": size,
                "total_npv": total_npv,
                "min_support_pct": min_support,
                "avg_bws": avg_bws,
            })

    if portfolios:
        pdf = pd.DataFrame(portfolios)
        # Best portfolios: maximize min support
        pdf = pdf.sort_values("min_support_pct", ascending=False)
        pdf.to_csv(f"{OUT}/policy_portfolios.csv", index=False)

        print(f"\nTop 10 portfolios by minimum support %:")
        print(f"{'Portfolio':<65} {'NPV($M)':>8} {'MinSupp%':>9} {'AvgBWS':>7}")
        print("-" * 95)
        for _, r in pdf.head(10).iterrows():
            print(f"{r['policies']:<65} {r['total_npv']:8.0f} "
                  f"{r['min_support_pct']:8.1f}% {r['avg_bws']:+7.2f}")
    else:
        print("  No portfolios meet the revenue target.")


def main():
    print("=" * 70)
    print("Dynamic Revenue Projection Model (10-Year NPV)")
    print("=" * 70)

    years, policies, ev_fleet, gas_gal = project_revenues()
    npv_df = compute_npvs(years, policies)
    npv_df.to_csv(f"{OUT}/revenue_npv_projections.csv", index=False)

    print("\n\nRevenue trajectories:")
    for _, r in npv_df.iterrows():
        print(f"  {r['name']:<30} {r['trajectory']:>10}  "
              f"Y1=${r['year_1']:.1f}M → Y10=${r['year_10']:.1f}M  "
              f"NPV=${r['npv_10yr']:.0f}M")

    plot_trajectories(years, policies)
    plot_npv_frontier(npv_df)
    portfolio_analysis(npv_df)

    print(f"\nAll outputs saved to {OUT}/")


if __name__ == "__main__":
    main()
