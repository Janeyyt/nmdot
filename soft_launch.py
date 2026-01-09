import pandas as pd
import geopandas as gpd

data = pd.read_csv('data/NMDOT project_January 9, 2026_07.53.csv')
tract = gpd.read_file("data/tl_2025_35_tract/tl_2025_35_tract.shp")