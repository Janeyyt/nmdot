"""
Build the regression panel from raw survey data.

Reads:
  data/survey/NMDOT project_April 9, 2026_16.21.csv  (text labels)
  data/survey/NMDOT project_April 9, 2026_17.07.csv  (numeric values)
  data/nm_zip.xlsx                                    (NM ZIP reference)
  data/uszips.csv                                     (county FIPS for rural)

Writes:
  data/regression_panel_final.csv

Pipeline:
  1. python scripts/build_regression_panel.py   -> data/regression_panel_final.csv
  2. python scripts/run_regressions.py          -> Paper/tables/tab_*.tex
  3. python scripts/generate_paper_figures.py   -> Paper/Figures/*.pdf
  4. cd Paper && xelatex main && bibtex main && xelatex main && xelatex main
"""

import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd

# ── Paths ─────────────────────────────────────────────────────────────
TEXT_CSV = "data/survey/NMDOT project_April 15, 2026_10.53.csv"
VALUE_CSV = "data/survey/NMDOT project_April 15, 2026_10.52.csv"
NM_ZIP_PATH = "data/nm_zip.xlsx"
USZIPS_CSV = "data/uszips.csv"
OUT_PATH = "data/regression_panel_final.csv"

# ── Policy metadata ──────────────────────────────────────────────────
POLICY_NAMES = {
    1: "Emission-Based Reg. Fees", 2: "Green Bonds",
    3: "Clean Car Tax Credit", 4: "Carbon Offset Fuel Tax",
    5: "Infrastructure Bonds", 6: "Fuel Tax Increase",
    7: "Increased Reg. Fees", 8: "Weight-Distance Tax",
    9: "EV Electricity Tax", 10: "Express Toll Lanes",
    11: "Delivery Surcharge", 12: "EV Registration Fees",
    13: "Mileage-Based User Fee",
}

POLICY_CATEGORY = {
    1: "green", 2: "green", 3: "ev_specific", 4: "green",
    5: "traditional", 6: "traditional", 7: "traditional",
    8: "traditional", 9: "ev_specific", 10: "other",
    11: "other", 12: "ev_specific", 13: "other",
}

# BWS Balanced Incomplete Block Design
BWS_DESIGN = {
    1: [1,2,3,4], 2: [1,5,6,7], 3: [1,8,9,10], 4: [1,11,12,13],
    5: [2,5,8,11], 6: [2,6,9,12], 7: [2,7,10,13], 8: [3,5,9,13],
    9: [3,6,10,11], 10: [3,7,8,12], 11: [4,5,10,12], 12: [4,6,8,13],
    13: [4,7,9,11],
}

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
NM_METRO_FIPS = {"35001", "35043", "35061", "35057", "35013", "35049"}


def classify_race(val):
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


# ======================================================================
# Step 1: Load and clean survey
# ======================================================================
print("Step 1: Loading survey data...")
dt = pd.read_csv(TEXT_CSV, skiprows=[1, 2], low_memory=False)
dv = pd.read_csv(VALUE_CSV, skiprows=[1, 2], low_memory=False)

# Keep finished only
dt = dt[dt["Finished"].astype(bool)].copy()
dv = dv.loc[dt.index].copy()

# ZIP validation
nm_zip = pd.read_excel(NM_ZIP_PATH)
nm_zip["ZIP"] = nm_zip.iloc[:, 0].astype(str).str.zfill(5)
dt["zip_clean"] = dt["Q_D_6"].astype(str).str.extract(r"(\d{5})")[0]
in_ref = dt["zip_clean"].isin(nm_zip["ZIP"])
in_nm_range = dt["zip_clean"].str.match(r"^8[78]", na=False)
dt["zip_in_nm"] = in_ref | in_nm_range

# Attention checks and speeder
bws_ac_pass = (dv["Q_b_AC_1"] == 1) & (dv["Q_b_AC_3"] == 2)
likert_ac_pass = dv["Q_L_AttentionCheck_1"] == 1
dt["attention_pass"] = bws_ac_pass & likert_ac_pass
duration = pd.to_numeric(dt["Duration (in seconds)"], errors="coerce")
dt["speeder"] = duration < (duration.median() / 3)
dt["clean"] = dt["attention_pass"] & ~dt["speeder"]

# Filter to valid sample (keep original index for BWS alignment)
valid_mask = (dt["zip_in_nm"] == True) & (dt["clean"] == True)
dt = dt[valid_mask].copy()
dv = dv[valid_mask].copy()
print(f"  Valid respondents: {len(dt)}")

# Demographics
dt["age_grp"] = dt["Q_D_1"].map(AGE_MAP)
dt["race_simple"] = dt["Q_D_8"].apply(classify_race)
dt["income_grp"] = dt["Q_D_4"].map(INCOME_MAP)
dt["edu_grp"] = dt["Q_D_3"].map(EDU_MAP)
dt["ev_owner"] = (dt["Q_D_11"] == "I already own or lease an EV").astype(int)
dt["aware_tax_rates"] = (dt["Q5"] == "Yes").astype(int)

# Rural classification via county FIPS
uszips = pd.read_csv(USZIPS_CSV, dtype={"zip": str, "county_fips": str})
uszips["zip"] = uszips["zip"].str.zfill(5)
uszips["county_fips"] = uszips["county_fips"].str.zfill(5)
zip_rural = uszips[["zip", "county_fips"]].drop_duplicates("zip")
zip_rural["rural_census"] = (~zip_rural["county_fips"].isin(NM_METRO_FIPS)).astype(int)
dt = dt.merge(zip_rural[["zip", "rural_census"]], left_on="zip_clean",
              right_on="zip", how="left").set_index(dt.index)
dt["rural_census"] = dt["rural_census"].fillna(0).astype(int)


# ======================================================================
# Step 2: Compute BWS scores and Likert
# ======================================================================
print("Step 2: Computing BWS and Likert scores...")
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

likert = {}
for i in range(1, 14):
    likert[i] = pd.to_numeric(dv[f"Q_L_{i}_1"], errors="coerce")


# ======================================================================
# Step 3: Build respondent × policy panel
# ======================================================================
print("Step 3: Building panel...")
rows = []
for policy_id in range(1, 14):
    policy_df = dt[["ResponseId", "Q_D_1", "Q_D_2", "Q_D_7", "Q_D_10",
                     "Q_D_11", "age_grp", "race_simple", "income_grp",
                     "edu_grp", "ev_owner", "aware_tax_rates",
                     "rural_census"]].copy()
    policy_df["policy_id"] = policy_id
    policy_df["policy_name"] = POLICY_NAMES[policy_id]
    policy_df["policy_category"] = POLICY_CATEGORY[policy_id]
    policy_df["bws_score"] = bws_scores.loc[dt.index, policy_id].values
    policy_df["likert"] = likert[policy_id].reindex(dt.index).values
    rows.append(policy_df)

panel = pd.concat(rows, ignore_index=True)
print(f"  Panel: {len(panel)} rows ({panel['ResponseId'].nunique()} × 13)")


# ======================================================================
# Step 4: Assign burden variables
# ======================================================================
print("Step 4: Computing burden variables...")

# ── Income burden (microsimulated, within-policy normalized) ──────────
RAW_INCOME_COSTS = {
    'Fuel Tax Increase':        [0.083, 0.042, 0.021, 0.016],
    'Carbon Offset Fuel Tax':   [0.083, 0.042, 0.021, 0.016],
    'Mileage-Based User Fee':   [0.556, 0.273, 0.160, 0.120],
    'Weight-Distance Tax':      [0.222, 0.091, 0.044, 0.025],
    'Increased Reg. Fees':      [0.111, 0.091, 0.044, 0.025],
    'Emission-Based Reg. Fees': [0.200, 0.009, 0.000, 0.000],
    'Express Toll Lanes':       [0.111, 0.045, 0.022, 0.013],
    'Delivery Surcharge':       [0.031, 0.013, 0.006, 0.004],
    'Infrastructure Bonds':     [0, 0, 0, 0],
    'Green Bonds':              [0, 0, 0, 0],
    'Clean Car Tax Credit':     [0, 0, 0, 0],
    'EV Electricity Tax':       [0, 0, 0, 0],
    'EV Registration Fees':     [0, 0, 0, 0],
}
INC_ORDER = ['<$35k', '$35-75k', '$75-150k', '$150k+']

INCOME_BURDEN = {}
for pol, costs in RAW_INCOME_COSTS.items():
    mn, mx = min(costs), max(costs)
    if mx == mn:
        INCOME_BURDEN[pol] = {g: 0.0 for g in INC_ORDER}
    else:
        norm = [round(2 * (c - mn) / (mx - mn) - 1, 4) for c in costs]
        INCOME_BURDEN[pol] = dict(zip(INC_ORDER, norm))

panel['socio_burden'] = panel.apply(
    lambda r: INCOME_BURDEN.get(r['policy_name'], {}).get(r['income_grp'], 0.0),
    axis=1)

# ── Rural burden (relative: +1/-1) ───────────────────────────────────
# Rural burden: derived from raw $/yr costs (urban, rural)
# +1 if rural costs more, -1 if urban costs more, 0 if no difference
RURAL_BURDEN = {
    'Fuel Tax Increase': 1,        # urban=12, rural=15
    'Carbon Offset Fuel Tax': 1,   # urban=12, rural=15
    'Mileage-Based User Fee': 1,   # urban=91, rural=110
    'Emission-Based Reg. Fees': 1, # urban=3, rural=11
    'Delivery Surcharge': -1,      # urban=9, rural=5 (urban gets more deliveries)
    'Express Toll Lanes': -1,      # urban=25, rural=0
    'Increased Reg. Fees': 0,      # no geographic difference
    'Weight-Distance Tax': 0,      # no geographic difference
    'Infrastructure Bonds': 0,
    'Green Bonds': 0,
    'Clean Car Tax Credit': 0,
    'EV Electricity Tax': 0,
    'EV Registration Fees': 0,
}

def get_rural_burden(row):
    direction = RURAL_BURDEN.get(row['policy_name'], 0)
    if direction == 0:
        return 0
    return direction if row['rural_census'] == 1 else -direction

panel['rural_burden'] = panel.apply(get_rural_burden, axis=1)

# ── EV burden (3-group: owner, intender, no-EV) ──────────────────────
def classify_ev(q_d_11, ev_owner):
    if ev_owner == 1:
        return 'owner'
    if q_d_11 in ['Yes, within the next 5 years',
                   'Yes, but not within the next 5 years']:
        return 'intender'
    return 'no_ev'

panel['ev_group'] = panel.apply(
    lambda r: classify_ev(r['Q_D_11'], r['ev_owner']), axis=1)

# EV burden: derived from raw dollar costs, normalized to [-1,+1]
# Raw costs ($/yr): owner, intender, no_ev
# Then normalized: 2*(x - min)/(max - min) - 1
EV_RAW = {
    'EV Registration Fees':     (100, 50, 0),
    'EV Electricity Tax':       (69, 35, 0),
    'Fuel Tax Increase':        (0, 9, 19),
    'Carbon Offset Fuel Tax':   (0, 9, 19),
    'Emission-Based Reg. Fees': (0, 23, 45),
    'Clean Car Tax Credit':     (0, -3000, 0),
}
EV_BURDEN = {}
for pol, (o, i, n) in EV_RAW.items():
    vals = [o, i, n]
    mn, mx = min(vals), max(vals)
    if mx == mn:
        EV_BURDEN[pol] = {'owner': 0, 'intender': 0, 'no_ev': 0}
    else:
        norm = [round(2*(v-mn)/(mx-mn)-1, 4) for v in vals]
        EV_BURDEN[pol] = {'owner': norm[0], 'intender': norm[1], 'no_ev': norm[2]}
# Policies with no EV differential
for pol in ['Mileage-Based User Fee', 'Increased Reg. Fees', 'Weight-Distance Tax',
            'Express Toll Lanes', 'Delivery Surcharge', 'Infrastructure Bonds', 'Green Bonds']:
    EV_BURDEN[pol] = {'owner': 0, 'intender': 0, 'no_ev': 0}

panel['ev_burden'] = panel.apply(
    lambda r: EV_BURDEN.get(r['policy_name'], {}).get(r['ev_group'], 0.0),
    axis=1)

# Drop temporary column
panel = panel.drop(columns=['ev_group'])


# ======================================================================
# Step 5: Save
# ======================================================================
panel.to_csv(OUT_PATH, index=False)
print(f"\nSaved: {OUT_PATH}")
print(f"  {len(panel)} rows, {panel['ResponseId'].nunique()} respondents")
print(f"  Columns: {list(panel.columns)}")

# ── Verification ──────────────────────────────────────────────────────
print('\n=== Verification ===')
for pol in ['Fuel Tax Increase', 'Mileage-Based User Fee', 'Clean Car Tax Credit']:
    sub = panel[panel['policy_name'] == pol]
    print(f'\n{pol}:')
    print(f'  Income burden <$35k = {sub[sub["income_grp"]=="<$35k"]["socio_burden"].iloc[0]:.2f}')
    print(f'  Rural burden (rural) = {sub[sub["rural_census"]==1]["rural_burden"].iloc[0]}')
    ev_o = sub[sub['ev_owner']==1]['ev_burden'].iloc[0] if (sub['ev_owner']==1).any() else 'N/A'
    print(f'  EV burden (owner) = {ev_o}')
