"""
Build empirically-grounded distributional incidence scores.
Combines:
  - NMDOT survey data (car dependence, EV ownership, vehicle count by income)
  - NHTS 2022 Mountain Division NM-like subset (VMT, vehicle age, fuel cost by income)

Output: data/incidence_scores.csv (policy × income_group × rural matrix)
"""

import os

import numpy as np
import pandas as pd

NHTS_VEH = "data/nhts2022/vehv2pub.csv"
SURVEY_TEXT = "data/survey/NMDOT project_April 9, 2026_16.21.csv"
USZIPS = "data/uszips.csv"
OUT = "data/incidence_scores.csv"

# Income group mappings
NHTS_INC_MAP = {
    1: "<$35k", 2: "<$35k", 3: "<$35k",
    4: "$35-75k", 5: "$35-75k",
    6: "$75-150k", 7: "$75-150k",
    8: "$150k+", 9: "$150k+",
}
INC_MIDPOINTS = {
    "<$35k": 22500, "$35-75k": 55000,
    "$75-150k": 112500, "$150k+": 200000,
}
INC_ORDER = ["<$35k", "$35-75k", "$75-150k", "$150k+"]

SURVEY_INC_MAP = {
    "Less than $14,999": "<$35k", "$15,000 - $34,999": "<$35k",
    "$35,000 - $49,999": "$35-75k", "$50,000 - $74,999": "$35-75k",
    "$75,000 - $99,999": "$75-150k", "$100,000 - $149,999": "$75-150k",
    "$150,000 - $199,999": "$150k+", "$200,000 and over": "$150k+",
}

NM_METRO_FIPS = {"35001", "35043", "35061", "35057", "35013", "35049"}


def load_nhts_mountain():
    """Load NHTS Mountain Division, NM-like MSAs."""
    print("Loading NHTS Mountain Division...")
    veh = pd.read_csv(NHTS_VEH, low_memory=False)
    # Mountain Division = 8, NM-like MSAs: non-MSA + small + mid
    mtn = veh[(veh["CENSUS_D"] == 8) & (veh["MSASIZE"].isin([1, 2, 4]))].copy()
    mtn["inc_grp"] = mtn["HHFAMINC"].map(NHTS_INC_MAP)
    mtn["rural"] = (mtn["URBRUR"] == 2).astype(int)
    mtn = mtn[(mtn["ANNMILES"] >= 0) & (mtn["VEHAGE"] >= 0)
              & mtn["inc_grp"].notna()].copy()

    # MPG proxy from vehicle age
    def mpg_est(age):
        if age <= 3: return 30
        elif age <= 7: return 27
        elif age <= 12: return 24
        else: return 20

    mtn["mpg_est"] = mtn["VEHAGE"].apply(mpg_est)
    mtn["fuel_gal"] = mtn["ANNMILES"] / mtn["mpg_est"]
    mtn["fuel_cost"] = mtn["fuel_gal"] * 3.50  # $/yr at $3.50/gal
    mtn["income_mid"] = mtn["inc_grp"].map(INC_MIDPOINTS)
    mtn["fuel_pct_income"] = mtn["fuel_cost"] / mtn["income_mid"]

    print(f"  NM-like Mountain vehicles: {len(mtn)}")
    return mtn


def load_survey():
    """Load survey for NM-specific car dependence and EV ownership."""
    print("Loading NM survey...")
    dt = pd.read_csv(SURVEY_TEXT, skiprows=[1, 2], low_memory=False)
    dt["inc_grp"] = dt["Q_D_4"].map(SURVEY_INC_MAP)

    # Census rural
    uszips = pd.read_csv(USZIPS, dtype={"zip": str, "county_fips": str})
    uszips["zip"] = uszips["zip"].str.zfill(5)
    uszips["county_fips"] = uszips["county_fips"].str.zfill(5)
    zip_rural = uszips[["zip", "county_fips"]].drop_duplicates("zip")
    zip_rural["rural"] = (~zip_rural["county_fips"].isin(NM_METRO_FIPS)).astype(int)
    dt["zip_clean"] = dt["Q_D_6"].astype(str).str.extract(r"(\d{5})")[0]
    dt = dt.merge(zip_rural[["zip", "rural"]], left_on="zip_clean",
                  right_on="zip", how="left")

    print(f"  Survey respondents: {len(dt)}")
    return dt


def compute_incidence_measures(nhts, survey):
    """Compute empirical incidence for each policy × group."""
    print("\nComputing empirical incidence measures...")

    measures = {}

    # ── From NHTS (Mountain Division NM-like) ──

    # Fuel expenditure as % of income by income group
    fuel_pct = nhts.groupby("inc_grp")["fuel_pct_income"].mean()
    measures["fuel_pct_income"] = fuel_pct

    # VMT by income × rural
    vmt_by_inc = nhts.groupby("inc_grp")["ANNMILES"].mean()
    vmt_by_rural = nhts.groupby("rural")["ANNMILES"].mean()
    vmt_by_inc_rural = nhts.groupby(["inc_grp", "rural"])["ANNMILES"].mean()
    measures["vmt_by_inc"] = vmt_by_inc

    # Vehicle age by income (proxy for emissions)
    veh_age = nhts.groupby("inc_grp")["VEHAGE"].mean()
    pct_old = nhts.groupby("inc_grp").apply(
        lambda x: (x["VEHAGE"] > 10).mean(), include_groups=False)
    measures["veh_age"] = veh_age
    measures["pct_old_vehicle"] = pct_old

    # ── From survey (NM-specific) ──

    # Car dependence by income
    car_dep = survey.groupby("inc_grp").apply(
        lambda x: (x["Q_D_9"] == "Personal vehicle").mean(), include_groups=False)
    measures["car_dependence"] = car_dep

    # EV ownership by income
    ev_own = survey.groupby("inc_grp").apply(
        lambda x: (x["Q_D_11"] == "I already own or lease an EV").mean(),
        include_groups=False)
    measures["ev_ownership"] = ev_own

    # ICE driver rate (car dependent AND not EV)
    ice_rate = survey.groupby("inc_grp").apply(
        lambda x: ((x["Q_D_9"] == "Personal vehicle") &
                    (x["Q_D_11"] != "I already own or lease an EV")).mean(),
        include_groups=False)
    measures["ice_driver_rate"] = ice_rate

    # Rural rate by income
    rural_rate = survey.groupby("inc_grp")["rural"].mean()
    measures["rural_rate"] = rural_rate

    # Vehicle count by income (among drivers)
    drivers = survey[survey["Q_D_9"] == "Personal vehicle"].copy()
    veh_map = {"1": 1, "2": 2, "3 or more": 3}
    drivers["veh_count"] = drivers["Q_D_9_1"].map(veh_map)
    veh_count = drivers.groupby("inc_grp")["veh_count"].mean()
    measures["veh_count"] = veh_count

    # Print summary
    print("\n" + "=" * 80)
    print("EMPIRICAL INCIDENCE MEASURES BY INCOME GROUP")
    print("=" * 80)
    print(f"\n{'Measure':<30}", end="")
    for g in INC_ORDER:
        print(f" {g:>10}", end="")
    print()
    print("-" * 75)

    labels = [
        ("fuel_pct_income", "Fuel cost / income"),
        ("vmt_by_inc", "Annual VMT (NHTS)"),
        ("veh_age", "Vehicle age (yrs)"),
        ("pct_old_vehicle", "% vehicles >10yr"),
        ("car_dependence", "Car dependence (NM)"),
        ("ev_ownership", "EV ownership (NM)"),
        ("ice_driver_rate", "ICE driver rate (NM)"),
        ("rural_rate", "Rural rate (NM)"),
        ("veh_count", "Mean vehicles (NM)"),
    ]
    for key, label in labels:
        vals = measures[key]
        print(f"{label:<30}", end="")
        for g in INC_ORDER:
            v = vals.get(g, 0)
            if key in ("fuel_pct_income",):
                print(f" {v*100:9.1f}%", end="")
            elif key in ("car_dependence", "ev_ownership", "ice_driver_rate",
                         "rural_rate", "pct_old_vehicle"):
                print(f" {v*100:9.1f}%", end="")
            elif key in ("vmt_by_inc",):
                print(f" {v:9,.0f}", end="")
            else:
                print(f" {v:10.1f}", end="")
        print()

    return measures


def build_policy_incidence(measures):
    """
    For each policy × income group, compute continuous incidence score.
    Score = estimated annual cost (or benefit) as % of income.
    Negative = costs the group, Positive = benefits/exempt.
    """
    print("\n" + "=" * 80)
    print("POLICY INCIDENCE SCORES (annual cost as % of income)")
    print("=" * 80)

    policies = {}

    # Gas price and tax rate assumptions
    gas_price = 3.50
    fuel_tax_increase = 0.05  # +5c/gal
    reg_fee_increase = 25     # +$25/vehicle
    ev_reg_fee = 100          # $100/yr
    ev_kwh_tax = 0.02         # 2c/kWh
    ev_kwh_yr = 3500          # kWh/yr
    mbuf_rate = 0.015         # 1.5c/mi

    for g in INC_ORDER:
        mid = INC_MIDPOINTS[g]
        fuel_pct = measures["fuel_pct_income"].get(g, 0)
        vmt = measures["vmt_by_inc"].get(g, 0)
        veh_age = measures["veh_age"].get(g, 0)
        car_dep = measures["car_dependence"].get(g, 0)
        ev_own = measures["ev_ownership"].get(g, 0)
        ice_rate = measures["ice_driver_rate"].get(g, 0)
        rural = measures["rural_rate"].get(g, 0)
        veh_cnt = measures["veh_count"].get(g, 0)
        pct_old = measures["pct_old_vehicle"].get(g, 0)

        # Fuel gallons from NHTS
        fuel_gal = vmt / (30 - (veh_age - 5) * 0.5)  # rough MPG from age
        fuel_gal = max(fuel_gal, vmt / 35)  # floor MPG at 35

        p = {}

        # 1. Emission-Based Reg Fees: revenue-neutral, older cars pay more
        # Cost proportional to vehicle age; benefit for new/EV
        # Proxy: pct_old_vehicle as share who pay more
        p["Emission-Based Reg. Fees"] = -pct_old * 50 / mid  # ~$50 surcharge for old vehicles

        # 2. Green Bonds: no direct cost; funded from future budgets
        p["Green Bonds"] = 0.0

        # 3. Clean Car Tax Credit: benefit to EV buyers
        # EV owners get $5000 credit; non-owners get nothing
        p["Clean Car Tax Credit"] = ev_own * 5000 / mid  # positive = benefit

        # 4. Carbon Offset Fuel Tax: +5c/gal on ICE drivers
        p["Carbon Offset Fuel Tax"] = -ice_rate * fuel_gal * fuel_tax_increase / mid

        # 5. Infrastructure Bonds: no direct cost (repaid from existing fees)
        p["Infrastructure Bonds"] = 0.0

        # 6. Fuel Tax Increase: +5c/gal on ICE drivers
        p["Fuel Tax Increase"] = -ice_rate * fuel_gal * fuel_tax_increase / mid

        # 7. Increased Reg Fees: +$25 per vehicle
        p["Increased Reg. Fees"] = -car_dep * veh_cnt * reg_fee_increase / mid

        # 8. Weight-Distance Tax: indirect, passed through prices
        # Approximate: 0.5% of household spending on goods, uniform
        p["Weight-Distance Tax"] = -0.005 * 0.2  # ~0.1% of income for all

        # 9. EV Electricity Tax: only EV owners pay
        p["EV Electricity Tax"] = -ev_own * ev_kwh_tax * ev_kwh_yr / mid

        # 10. Express Toll Lanes: voluntary, urban only
        # Assume 5% of urban commuters use, $2/trip × 250 days
        urban_commuter = car_dep * (1 - rural) * 0.05
        p["Express Toll Lanes"] = -urban_commuter * 2 * 250 / mid

        # 11. Delivery Surcharge: $0.28/delivery × ~25/yr
        p["Delivery Surcharge"] = -0.28 * 25 / mid

        # 12. EV Registration Fees: only EV owners
        p["EV Registration Fees"] = -ev_own * ev_reg_fee / mid

        # 13. Mileage-Based User Fee: all drivers, per mile
        p["Mileage-Based User Fee"] = -car_dep * vmt * mbuf_rate / mid

        policies[g] = p

    # Format as table
    pdf = pd.DataFrame(policies).T
    pdf.index.name = "income_group"

    print(f"\n{'Policy':<30}", end="")
    for g in INC_ORDER:
        print(f" {g:>10}", end="")
    print(f" {'Ratio':>8}")
    print("-" * 85)

    for pol in pdf.columns:
        print(f"{pol:<30}", end="")
        vals = []
        for g in INC_ORDER:
            v = pdf.loc[g, pol] * 100
            vals.append(v)
            print(f" {v:+9.3f}%", end="")
        # Ratio: low-income burden / high-income burden
        if vals[-1] != 0:
            ratio = abs(vals[0] / vals[-1])
            print(f" {ratio:7.1f}x", end="")
        else:
            print(f"     ---", end="")
        print()

    # Save
    pdf.to_csv(OUT)
    print(f"\nIncidence scores saved to {OUT}")

    return pdf


def main():
    nhts = load_nhts_mountain()
    survey = load_survey()
    measures = compute_incidence_measures(nhts, survey)
    incidence = build_policy_incidence(measures)

    # Also save the raw measures for the memo
    rows = []
    for key, vals in [
        ("Fuel cost as % income (NHTS)", measures["fuel_pct_income"]),
        ("Annual VMT (NHTS)", measures["vmt_by_inc"]),
        ("Vehicle age years (NHTS)", measures["veh_age"]),
        ("% vehicles >10yr (NHTS)", measures["pct_old_vehicle"]),
        ("Car dependence (survey)", measures["car_dependence"]),
        ("EV ownership (survey)", measures["ev_ownership"]),
        ("ICE driver rate (survey)", measures["ice_driver_rate"]),
        ("Rural rate (survey)", measures["rural_rate"]),
        ("Mean vehicles (survey)", measures["veh_count"]),
    ]:
        row = {"measure": key}
        for g in INC_ORDER:
            row[g] = vals.get(g, 0)
        rows.append(row)
    pd.DataFrame(rows).to_csv("data/incidence_measures_raw.csv", index=False)
    print("Raw measures saved to data/incidence_measures_raw.csv")


if __name__ == "__main__":
    main()
