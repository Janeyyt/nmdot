import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

data = pd.read_csv(
    'data/NMDOT project_January 9, 2026_07.53.csv',
    skiprows=[1,2],
    header=0,
)
tract = gpd.read_file("data/tl_2025_35_tract/tl_2025_35_tract.shp")

nm_zip = pd.read_excel('data/nm_zip.xlsx')

pts = data.dropna(subset=["LocationLongitude", "LocationLatitude"]).copy()

# --- make GeoDataFrame of points ---
gdf_pts = gpd.GeoDataFrame(
    pts,
    geometry=gpd.points_from_xy(pts["LocationLongitude"], pts["LocationLatitude"]),
    crs="EPSG:4326"  # lon/lat
)

# --- match CRS to tract ---
if tract.crs is None:
    raise ValueError("tract.crs is None. Set the tract CRS first (likely EPSG:4269 or EPSG:4326).")

gdf_pts = gdf_pts.to_crs(tract.crs)

# --- plot ---
fig, ax = plt.subplots(figsize=(10, 10))
tract.boundary.plot(ax=ax, linewidth=0.5)
gdf_pts.plot(ax=ax, markersize=8, alpha=0.7)  # you can set color=... if you want

ax.set_title("Survey Responses on Census Tracts")
ax.set_axis_off()
plt.tight_layout()
plt.show()


# make copies to avoid side effects
data_check = data.copy()
nm_zip_check = nm_zip.copy()

# standardize to 5-digit strings
data_check["Q_D_6"] = (
    data_check["Q_D_6"]
    .astype(str)
    .str.extract(r"(\d{5})")[0]
)

nm_zip_check["ZIP"] = (
    nm_zip_check.iloc[:, 0]  # adjust if column name differs
    .astype(str)
    .str.zfill(5)
)

data_check["zip_in_nm"] = data_check["Q_D_6"].isin(nm_zip_check["ZIP"])

# Are ALL ZIPs in NM?
all_in_nm = data_check["zip_in_nm"].all()
print("All ZIPs in NM:", all_in_nm)

# Which ZIPs are NOT in NM?
invalid_zips = (
    data_check.loc[~data_check["zip_in_nm"], "Q_D_6"]
    .dropna()
    .unique()
)

invalid_zips