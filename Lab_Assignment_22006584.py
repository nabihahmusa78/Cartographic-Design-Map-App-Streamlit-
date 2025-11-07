import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
import numpy as np
import requests
from branca.colormap import linear

# --- PAGE CONFIG ---
st.set_page_config(page_title="World Cartographic Design Explorer 🌎", layout="wide")

# --- HEADER ---
st.title("🗺️ World Cartographic Design Explorer")
st.markdown("""
This interactive map demonstrates **Cartographic Design Rules** using real-world data and interactive visualization.
Explore color, symbology, and design balance in map presentation.
""")

# --- LOAD DATA ---
@st.cache_data
def load_data():
    url = "https://raw.githubusercontent.com/johan/world.geo.json/master/countries.geo.json"
    gdf = gpd.read_file(url)
    return gdf

world = load_data()

# Add mock population + GDP data
np.random.seed(42)
world["population_million"] = np.random.randint(1, 200, size=len(world))
world["gdp_billion"] = np.random.randint(50, 5000, size=len(world))

# Add emoji flags for popup (using ISO country codes)
def flag_emoji(country_code):
    if not country_code or len(country_code) != 2:
        return ""
    code_points = [ord(char.upper()) - 65 + 127397 for char in country_code]
    return chr(code_points[0]) + chr(code_points[1])

world["flag"] = world["id"].apply(flag_emoji)

# --- SIDEBAR ---
st.sidebar.header("🧭 Map Controls")
basemap = st.sidebar.selectbox("Select Base Map", ["CartoDB positron", "Stamen Terrain", "OpenStreetMap", "CartoDB dark_matter"])
color_scheme = st.sidebar.selectbox("Color Scale", ["YlGnBu", "Reds", "Greens", "Purples", "YlOrRd"])
min_pop = st.sidebar.slider("Minimum Population (millions)", 0, 200, 20)

# Filter data
filtered = world[world["population_million"] >= min_pop]

# --- CREATE FOLIUM MAP ---
base_tiles = {
    "CartoDB positron": {
        "tiles": "CartoDB positron",
        "attr": "© OpenStreetMap contributors © CartoDB"
    },
    "Stamen Terrain": {
        "tiles": "Stamen Terrain",
        "attr": "Map tiles by Stamen Design, under CC BY 3.0. Data © OpenStreetMap contributors"
    },
    "Open Street Map": {
        "tiles": "OpenStreetMap",
        "attr": "© OpenStreetMap contributors"
    },
    "CartoDB dark_matter": {
        "tiles": "CartoDB dark_matter",
        "attr": "© OpenStreetMap contributors © CartoDB"
    }
}

# Create map with proper attribution
m = folium.Map(
    location=[20, 0],
    zoom_start=2,
    tiles=base_tiles[basemap]["tiles"],
    attr=base_tiles[basemap]["attr"]
)

# Create color scale based on GDP
color_schemes = {
    "YlGnBu": linear.YlGnBu_09,
    "Reds": linear.Reds_09,
    "Greens": linear.Greens_09,
    "Purples": linear.Purples_09,
    "YlOrRd": linear.YlOrRd_09,
}

colormap = color_schemes[color_scheme].scale(
    filtered["gdp_billion"].min(),
    filtered["gdp_billion"].max()
)
colormap.caption = "GDP (Billion USD)"
colormap.add_to(m)

# --- ADD COUNTRIES LAYER ---
folium.GeoJson(
    filtered,
    style_function=lambda x: {
        "fillColor": colormap(x["properties"]["gdp_billion"]),
        "color": "black",
        "weight": 0.5,
        "fillOpacity": 0.8,
    },
    tooltip=folium.GeoJsonTooltip(
        fields=["name", "population_million", "gdp_billion"],
        aliases=["Country", "Population (M)", "GDP (B)"],
        localize=True
    ),
    popup=folium.GeoJsonPopup(
        fields=["name", "flag", "population_million", "gdp_billion"],
        aliases=["Country", "Flag", "Population (M)", "GDP (B)"]
    )
).add_to(m)

# --- ADD COMPASS (simple marker representation) ---
folium.Marker(
    location=[-60, -170],
    icon=folium.DivIcon(html="<div style='font-size:20px;color:black;'>🧭 N</div>")
).add_to(m)

# --- DISPLAY MAP ---
st_data = st_folium(m, width=1200, height=650)

# --- FOOTER ---
st.markdown("---")
st.caption("""
**Cartographic Principles Demonstrated:**
- Visual hierarchy via color and size (GDP vs population)
- Balanced layout and clear base maps
- Effective symbology and scale use
- Clarity through popups, labels, and legend  
Data Source: [World GeoJSON Dataset](https://github.com/johan/world.geo.json)
""")
