"""
Build linked analysis dataset for clean tech exposure paper.
Merges survey data with:
  - AFDC EV charging station data (distance/count measures)
  - LBNL Tracking the Sun solar data (ZIP-level penetration)
  - ACS demographics via uszips.csv

Output: data/analysis_panel.csv (respondent × policy panel)
"""

import warnings

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

warnings.filterwarnings("ignore", category=FutureWarning)

# ── Paths ──────────────────────────────────────────────────────────────
TEXT_CSV = "data/survey/NMDOT project_April 9, 2026_16.21.csv"
VALUE_CSV = "data/survey/NMDOT project_April 9, 2026_17.07.csv"
EV_STATION_CSV = "data/ev_station_2026-01-01.csv"
LBNL_CSV = "data/TTS_LBNL_public_file_21-Aug-2024_all.csv"
USZIPS_CSV = "data/uszips.csv"
NM_ZIP_PATH = "data/nm_zip.xlsx"
OUT_PATH = "data/analysis_panel.csv"
OUT_RESPONDENT = "data/respondent_exposure.csv"

# ── Policy labels & categories ─────────────────────────────────────────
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


# ====================================================================
# 1. LOAD SURVEY + COMPUTE BWS SCORES
# ====================================================================
def load_survey():
    """Load survey, compute BWS scores, create derived variables."""
    print("Loading survey data...")
    dt = pd.read_csv(TEXT_CSV, skiprows=[1, 2], low_memory=False)
    dv = pd.read_csv(VALUE_CSV, skiprows=[1, 2], low_memory=False)

    # Keep finished only
    dt = dt[dt["Finished"].astype(bool)].copy()
    dv = dv.loc[dt.index].copy()

    # ZIP cleaning
    nm_zip = pd.read_excel(NM_ZIP_PATH)
    nm_zip["ZIP"] = nm_zip.iloc[:, 0].astype(str).str.zfill(5)
    dt["zip_clean"] = dt["Q_D_6"].astype(str).str.extract(r"(\d{5})")[0]
    in_ref = dt["zip_clean"].isin(nm_zip["ZIP"])
    in_nm_range = dt["zip_clean"].str.match(r"^8[78]", na=False)
    dt["zip_in_nm"] = in_ref | in_nm_range

    # Attention checks
    bws_ac_pass = (dv["Q_b_AC_1"] == 1) & (dv["Q_b_AC_3"] == 2)
    likert_ac_pass = dv["Q_L_AttentionCheck_1"] == 1
    dt["attention_pass"] = bws_ac_pass & likert_ac_pass

    # Speeder
    duration = pd.to_numeric(dt["Duration (in seconds)"], errors="coerce")
    dt["speeder"] = duration < (duration.median() / 3)
    dt["clean"] = dt["attention_pass"] & ~dt["speeder"]

    # Derived demographics
    dt["age_grp"] = dt["Q_D_1"].map(AGE_MAP)
    dt["race_simple"] = dt["Q_D_8"].apply(classify_race)
    dt["income_grp"] = dt["Q_D_4"].map(INCOME_MAP)
    dt["edu_grp"] = dt["Q_D_3"].map(EDU_MAP)

    # Self-reported EV exposure
    dt["ev_owner"] = (dt["Q_D_11"] == "I already own or lease an EV").astype(int)
    dt["ev_intender"] = dt["Q_D_11"].isin([
        "Yes, within the next 5 years",
        "Yes, but not within the next 5 years",
    ]).astype(int)
    dt["ev_any_interest"] = (~dt["Q_D_11"].isin([
        "No, I do not plan to own or lease an EV",
        "I am unsure about my plans",
    ])).astype(int)

    # Awareness
    dt["aware_funding"] = (dt["Q4"] == "Yes").astype(int)
    dt["aware_tax_rates"] = (dt["Q5"] == "Yes").astype(int)
    dt["open_new_methods"] = (dt["Q6"] == "Yes").astype(int)
    dt["road_rating"] = pd.to_numeric(dt["Q8_1"], errors="coerce")

    # Compute BWS scores
    print("  Computing BWS scores...")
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

    # Likert scores
    likert = {}
    for i in range(1, 14):
        likert[i] = pd.to_numeric(dv[f"Q_L_{i}_1"], errors="coerce")

    print(f"  Survey loaded: {len(dt)} respondents, "
          f"{dt['zip_in_nm'].sum()} with NM ZIP")
    return dt, bws_scores, likert


# ====================================================================
# 2. COMPUTE CHARGING STATION EXPOSURE
# ====================================================================
def compute_station_exposure(dt):
    """For each respondent ZIP, compute distance to nearest station and counts."""
    print("\nComputing EV station exposure...")

    # Load EV stations (NM only, electric)
    ev = pd.read_csv(EV_STATION_CSV, low_memory=False)
    ev_nm = ev[(ev["State"] == "NM") & (ev["Fuel Type Code"] == "ELEC")].copy()
    ev_nm = ev_nm.dropna(subset=["Latitude", "Longitude"])
    print(f"  NM EV stations: {len(ev_nm)}")

    # Station lat/lon in radians for haversine
    station_coords = np.deg2rad(ev_nm[["Latitude", "Longitude"]].values)

    # Get ZIP centroids from uszips
    uszips = pd.read_csv(USZIPS_CSV, dtype={"zip": str})
    uszips["zip"] = uszips["zip"].str.zfill(5)
    zip_coords = uszips[["zip", "lat", "lng"]].drop_duplicates("zip")
    zip_coords = zip_coords.set_index("zip")

    # DCFC stations
    dcfc_mask = ev_nm["EV Connector Types"].fillna("").str.contains(
        "CHADEMO|J1772COMBO", case=False)
    dcfc_coords = np.deg2rad(
        ev_nm.loc[dcfc_mask, ["Latitude", "Longitude"]].values)

    # L2 stations
    l2_mask = ev_nm["EV Connector Types"].fillna("").str.contains(
        "J1772", case=False) & ~dcfc_mask
    l2_count_by_zip = ev_nm.loc[l2_mask].groupby("ZIP").size()

    # Build KD-tree for fast nearest-neighbor
    # Convert to approximate Cartesian for KD-tree (good enough for NM scale)
    R_EARTH_MI = 3959.0

    def latlon_to_xyz(lat_rad, lon_rad):
        x = R_EARTH_MI * np.cos(lat_rad) * np.cos(lon_rad)
        y = R_EARTH_MI * np.cos(lat_rad) * np.sin(lon_rad)
        z = R_EARTH_MI * np.sin(lat_rad)
        return np.column_stack([x, y, z])

    station_xyz = latlon_to_xyz(station_coords[:, 0], station_coords[:, 1])
    tree_all = cKDTree(station_xyz)

    if len(dcfc_coords) > 0:
        dcfc_xyz = latlon_to_xyz(dcfc_coords[:, 0], dcfc_coords[:, 1])
        tree_dcfc = cKDTree(dcfc_xyz)

    # For each respondent ZIP, compute exposure
    results = []
    for zip_code in dt["zip_clean"].dropna().unique():
        if zip_code not in zip_coords.index:
            continue
        lat = zip_coords.loc[zip_code, "lat"]
        lng = zip_coords.loc[zip_code, "lng"]
        lat_r, lon_r = np.deg2rad(lat), np.deg2rad(lng)
        pt = latlon_to_xyz(np.array([lat_r]), np.array([lon_r]))

        # Nearest station distance
        dist_nearest, _ = tree_all.query(pt, k=1)
        dist_nearest_mi = dist_nearest[0]

        # Count within 5 and 10 miles
        idx_5 = tree_all.query_ball_point(pt[0], r=5.0)
        idx_10 = tree_all.query_ball_point(pt[0], r=10.0)

        # DCFC access
        if len(dcfc_coords) > 0:
            dcfc_dist, _ = tree_dcfc.query(pt, k=1)
            dcfc_nearest_mi = dcfc_dist[0]
            dcfc_10 = len(tree_dcfc.query_ball_point(pt[0], r=10.0))
        else:
            dcfc_nearest_mi = np.nan
            dcfc_10 = 0

        results.append({
            "zip_clean": zip_code,
            "station_nearest_mi": round(dist_nearest_mi, 2),
            "station_count_5mi": len(idx_5),
            "station_count_10mi": len(idx_10),
            "dcfc_nearest_mi": round(dcfc_nearest_mi, 2),
            "dcfc_count_10mi": dcfc_10,
            "dcfc_access": int(dcfc_nearest_mi <= 10) if not np.isnan(dcfc_nearest_mi) else 0,
        })

    station_df = pd.DataFrame(results)
    print(f"  Station exposure computed for {len(station_df)} ZIPs")
    print(f"  Mean stations within 10mi: {station_df['station_count_10mi'].mean():.1f}")
    print(f"  Mean nearest station: {station_df['station_nearest_mi'].mean():.1f} mi")
    return station_df


# ====================================================================
# 3. COMPUTE SOLAR PENETRATION
# ====================================================================
def compute_solar_exposure():
    """Compute ZIP-level solar installation counts from LBNL."""
    print("\nComputing solar penetration...")

    # Read NM only (chunked — file is 1.5GB)
    chunks = pd.read_csv(
        LBNL_CSV,
        usecols=["state", "zip_code", "installation_date",
                 "PV_system_size_DC", "customer_segment"],
        chunksize=100000, low_memory=False,
    )
    nm_rows = []
    for chunk in chunks:
        nm = chunk[chunk["state"] == "NM"]
        if len(nm) > 0:
            nm_rows.append(nm)
    nm_solar = pd.concat(nm_rows, ignore_index=True)
    print(f"  NM solar installations: {len(nm_solar)}")

    # Residential only
    res = nm_solar[nm_solar["customer_segment"] == "RES"].copy()
    res["zip_clean"] = res["zip_code"].astype(str).str.zfill(5)

    # ZIP-level counts
    solar_by_zip = res.groupby("zip_clean").agg(
        solar_count=("zip_clean", "size"),
        solar_capacity_kw=("PV_system_size_DC", "sum"),
        solar_mean_size_kw=("PV_system_size_DC", "mean"),
    ).reset_index()

    # Get population from uszips for penetration rate
    uszips = pd.read_csv(USZIPS_CSV, dtype={"zip": str})
    uszips["zip"] = uszips["zip"].str.zfill(5)
    pop = uszips[["zip", "population"]].drop_duplicates("zip")
    pop = pop.rename(columns={"zip": "zip_clean"})

    solar_by_zip = solar_by_zip.merge(pop, on="zip_clean", how="left")
    solar_by_zip["solar_penetration"] = (
        solar_by_zip["solar_count"] / solar_by_zip["population"] * 1000
    )  # per 1,000 population
    solar_by_zip["solar_penetration"] = solar_by_zip["solar_penetration"].clip(upper=500)

    print(f"  Solar data for {len(solar_by_zip)} ZIPs")
    print(f"  Mean penetration: {solar_by_zip['solar_penetration'].mean():.1f} "
          f"per 1,000 housing units")
    return solar_by_zip


# ====================================================================
# 4. GET ZIP-LEVEL DEMOGRAPHICS FROM USZIPS
# ====================================================================
def get_zip_demographics():
    """Pull ZIP-level demographics and Census urban/rural from uszips.csv."""
    print("\nLoading ZIP demographics...")
    uszips = pd.read_csv(USZIPS_CSV, dtype={"zip": str, "county_fips": str})
    uszips["zip"] = uszips["zip"].str.zfill(5)
    uszips["county_fips"] = uszips["county_fips"].str.zfill(5)

    cols = ["zip", "lat", "lng", "population", "density", "county_fips",
            "county_name"]
    available = [c for c in cols if c in uszips.columns]
    zip_demo = uszips[available].drop_duplicates("zip")

    # Census metro/nonmetro using USDA Rural-Urban Continuum Codes
    # NM metro counties (RUCC 1-3): Albuquerque MSA, Las Cruces MSA, Santa Fe MSA
    NM_METRO_FIPS = {
        "35001", "35043", "35061", "35057",  # Albuquerque MSA
        "35013",                              # Las Cruces MSA
        "35049",                              # Santa Fe MSA
    }
    zip_demo["rural_census"] = (
        ~zip_demo["county_fips"].isin(NM_METRO_FIPS)
    ).astype(int)

    zip_demo = zip_demo.rename(columns={
        "zip": "zip_clean",
        "population": "zip_population",
        "density": "zip_density",
    })
    print(f"  Demographics for {len(zip_demo)} ZIPs")
    return zip_demo


# ====================================================================
# 5. BUILD RESPONDENT-LEVEL DATASET
# ====================================================================
def build_respondent_data(dt, station_df, solar_df, zip_demo):
    """Merge all exposure measures onto survey respondents."""
    print("\nBuilding respondent-level dataset...")

    resp = dt[[
        "ResponseId", "zip_clean", "zip_in_nm", "clean",
        "Q_D_1", "Q_D_2", "Q_D_3", "Q_D_4", "Q_D_5",
        "Q_D_7", "Q_D_10", "Q_D_11",
        "age_grp", "race_simple", "income_grp", "edu_grp",
        "ev_owner", "ev_intender", "ev_any_interest",
        "aware_funding", "aware_tax_rates", "open_new_methods",
        "road_rating",
    ]].copy()

    # Merge station exposure
    resp = resp.merge(station_df, on="zip_clean", how="left")

    # Merge solar exposure
    solar_cols = ["zip_clean", "solar_count", "solar_capacity_kw",
                  "solar_penetration"]
    resp = resp.merge(solar_df[solar_cols], on="zip_clean", how="left")

    # Merge ZIP demographics
    resp = resp.merge(zip_demo, on="zip_clean", how="left")

    # Fill missing exposure with 0 (ZIPs with no stations/solar)
    fill_zero = ["station_count_5mi", "station_count_10mi",
                 "dcfc_count_10mi", "dcfc_access",
                 "solar_count", "solar_capacity_kw", "solar_penetration"]
    for col in fill_zero:
        if col in resp.columns:
            resp[col] = resp[col].fillna(0)

    # Standardized exposure index
    exposure_cols = ["station_count_10mi", "solar_penetration"]
    for col in exposure_cols:
        if col in resp.columns:
            mean = resp[col].mean()
            std = resp[col].std()
            if std > 0:
                resp[f"{col}_z"] = (resp[col] - mean) / std

    # Combined clean tech index (average of standardized measures)
    z_cols = [c for c in resp.columns if c.endswith("_z")]
    if z_cols:
        resp["clean_tech_index"] = resp[z_cols].mean(axis=1)

    print(f"  Respondent dataset: {len(resp)} rows, {len(resp.columns)} columns")
    print(f"  EV owners: {resp['ev_owner'].sum()}")
    print(f"  Mean stations 10mi: {resp['station_count_10mi'].mean():.1f}")
    print(f"  Mean solar penetration: {resp['solar_penetration'].mean():.1f}")
    return resp


# ====================================================================
# 6. BUILD RESPONDENT × POLICY PANEL
# ====================================================================
def build_panel(resp, bws_scores, likert):
    """Stack into respondent × policy panel for regression."""
    print("\nBuilding respondent × policy panel...")

    rows = []
    for policy_id in range(1, 14):
        policy_df = resp.copy()
        policy_df["policy_id"] = policy_id
        policy_df["policy_name"] = POLICY_NAMES[policy_id]
        policy_df["policy_category"] = POLICY_CATEGORY[policy_id]
        policy_df["bws_score"] = bws_scores[policy_id].loc[resp.index].values
        policy_df["likert"] = likert[policy_id].loc[resp.index].values

        # Category dummies
        policy_df["is_ev_specific"] = int(POLICY_CATEGORY[policy_id] == "ev_specific")
        policy_df["is_green"] = int(POLICY_CATEGORY[policy_id] == "green")
        policy_df["is_traditional"] = int(POLICY_CATEGORY[policy_id] == "traditional")

        rows.append(policy_df)

    panel = pd.concat(rows, ignore_index=True)
    print(f"  Panel: {len(panel)} rows ({len(resp)} respondents × 13 policies)")

    # Key interactions
    panel["ev_owner_x_ev_policy"] = panel["ev_owner"] * panel["is_ev_specific"]
    panel["ev_owner_x_green"] = panel["ev_owner"] * panel["is_green"]
    panel["ev_owner_x_traditional"] = panel["ev_owner"] * panel["is_traditional"]

    if "station_count_10mi_z" in panel.columns:
        panel["station_z_x_ev_policy"] = (
            panel["station_count_10mi_z"] * panel["is_ev_specific"])
        panel["station_z_x_green"] = (
            panel["station_count_10mi_z"] * panel["is_green"])

    if "solar_penetration_z" in panel.columns:
        panel["solar_z_x_ev_policy"] = (
            panel["solar_penetration_z"] * panel["is_ev_specific"])
        panel["solar_z_x_green"] = (
            panel["solar_penetration_z"] * panel["is_green"])

    if "clean_tech_index" in panel.columns:
        panel["cti_x_ev_policy"] = (
            panel["clean_tech_index"] * panel["is_ev_specific"])
        panel["cti_x_green"] = (
            panel["clean_tech_index"] * panel["is_green"])

    return panel


# ====================================================================
# MAIN
# ====================================================================
def main():
    print("=" * 70)
    print("Building Analysis Dataset: Clean Tech Exposure × Policy Preferences")
    print("=" * 70)

    # 1. Survey
    dt, bws_scores, likert = load_survey()

    # 2. EV station exposure
    station_df = compute_station_exposure(dt)

    # 3. Solar penetration
    solar_df = compute_solar_exposure()

    # 4. ZIP demographics
    zip_demo = get_zip_demographics()

    # 5. Respondent-level
    resp = build_respondent_data(dt, station_df, solar_df, zip_demo)
    resp.to_csv(OUT_RESPONDENT, index=False)
    print(f"\nRespondent data saved to {OUT_RESPONDENT}")

    # 6. Panel
    panel = build_panel(resp, bws_scores, likert)
    panel.to_csv(OUT_PATH, index=False)
    print(f"Panel data saved to {OUT_PATH}")

    # Summary stats
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Panel dimensions: {len(panel)} rows "
          f"({panel['ResponseId'].nunique()} respondents × 13 policies)")
    print(f"\nExposure variable distributions:")
    for col in ["ev_owner", "ev_intender", "station_count_10mi",
                "dcfc_access", "solar_penetration", "clean_tech_index"]:
        if col in panel.columns:
            vals = panel.groupby("ResponseId")[col].first()
            print(f"  {col:25s}  mean={vals.mean():.3f}  "
                  f"sd={vals.std():.3f}  min={vals.min():.1f}  max={vals.max():.1f}")

    print(f"\nOutcome variables:")
    print(f"  BWS score:  mean={panel['bws_score'].mean():.3f}  "
          f"sd={panel['bws_score'].std():.3f}")
    print(f"  Likert:     mean={panel['likert'].mean():.3f}  "
          f"sd={panel['likert'].std():.3f}")
    print("=" * 70)


if __name__ == "__main__":
    main()
