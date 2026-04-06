import streamlit as st
import pandas as pd
import plotly.express as px
import json
from pathlib import Path

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(layout="wide", page_title="Climate Dashboard")

# -------------------------------
# RESPONSIVE CSS (MOBILE FRIENDLY)
# -------------------------------
st.markdown("""
<style>
.hero {
    position: relative;
    background-image: url("https://images.unsplash.com/photo-1446776811953-b23d57bd21aa");
    background-size: cover;
    background-position: center;
    padding: 60px 20px;
    border-radius: 20px;
    text-align: center;
    color: white;
}
.hero::before {
    content: "";
    position: absolute;
    inset: 0;
    background: rgba(0,0,0,0.5);
}
.hero-content {
    position: relative;
    z-index: 2;
}
.card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    box-shadow: 0px 6px 15px rgba(0,0,0,0.08);
    margin-top: 20px;
}
.section {
    background: white;
    padding: 15px;
    border-radius: 15px;
    margin-top: 20px;
}

/* MOBILE FIX */
@media (max-width: 768px) {
    .hero {
        padding: 40px 15px;
    }
    .hero h1 {
        font-size: 24px;
    }
    .hero p {
        font-size: 14px;
    }
    .card h1 {
        font-size: 28px;
    }
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# HERO
# -------------------------------
st.markdown("""
<div class="hero">
    <div class="hero-content">
        <h1>🌍 Climate Dashboard</h1>
        <p>Understanding Climate Change Through Data</p>
    </div>
</div>
""", unsafe_allow_html=True)

# -------------------------------
# LOAD DATA
# -------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("India_temperatures.csv")
    df['dt'] = pd.to_datetime(df['dt'], errors='coerce')
    df = df.dropna(subset=['dt', 'AverageTemperature'])
    df['Year'] = df['dt'].dt.year
    df['Month'] = df['dt'].dt.month
    df['State'] = df['State'].astype(str).str.strip()
    return df

df = load_data()

# -------------------------------
# FIX STATE NAME MISMATCH
# -------------------------------
state_mapping = {
    "Andaman And Nicobar Islands": "Andaman & Nicobar",
    "Dadra And Nagar Haveli": "Dadra and Nagar Haveli",
    "Orissa": "Odisha",
    "Uttaranchal": "Uttarakhand"
}
df['State'] = df['State'].replace(state_mapping)

# -------------------------------
# LOAD GEOJSON
# -------------------------------
def load_geojson():
    path = Path("india_states.geojson")
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        st.error("❌ india_states.geojson not found in folder")
        st.stop()

geo = load_geojson()

# -------------------------------
# SIDEBAR
# -------------------------------
state = st.sidebar.selectbox("Select State", sorted(df['State'].unique()))

# -------------------------------
# STATE AVG CARD
# -------------------------------
state_df = df[df['State'] == state]

if len(state_df) == 0:
    st.error("State data not found!")
    st.stop()

avg_temp = round(state_df['AverageTemperature'].mean(), 2)

st.markdown(f"""
<div class="card">
    <h2>{state}</h2>
    <h1>{avg_temp} °C</h1>
    <p>Average Temperature</p>
</div>
""", unsafe_allow_html=True)

# -------------------------------
# CHARTS (STACK ON MOBILE)
# -------------------------------
state_year = state_df.groupby("Year")["AverageTemperature"].mean().reset_index()

# responsive columns
col1, col2 = st.columns([1,1])

fig_line = px.line(state_year, x="Year", y="AverageTemperature", title="Temperature Trend")
fig_area = px.area(state_year, x="Year", y="AverageTemperature", title="Temperature Variation")

# stack automatically on mobile
col1.plotly_chart(fig_line, use_container_width=True)
col2.plotly_chart(fig_area, use_container_width=True)

# -------------------------------
# HEATMAP
# -------------------------------
st.markdown('<div class="section">', unsafe_allow_html=True)

heat = df.groupby(["Year","Month"])["AverageTemperature"].mean().reset_index()

fig_heat = px.density_heatmap(
    heat,
    x="Month",
    y="Year",
    z="AverageTemperature",
    color_continuous_scale="Turbo",
    title="Heatmap"
)

st.plotly_chart(fig_heat, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------
# SCATTER
# -------------------------------
st.markdown('<div class="section">', unsafe_allow_html=True)

sample_size = min(2000, len(df))
fig_scatter = px.scatter(
    df.sample(sample_size),
    x="Year",
    y="AverageTemperature",
    color="State",
    title="Scatter Plot"
)

st.plotly_chart(fig_scatter, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------
# BAR CHART
# -------------------------------
st.markdown('<div class="section">', unsafe_allow_html=True)

state_avg = df.groupby("State")["AverageTemperature"].mean().reset_index()

fig_bar = px.bar(
    state_avg,
    x="AverageTemperature",
    y="State",
    orientation="h",
    color="AverageTemperature",
    title="State Comparison"
)

st.plotly_chart(fig_bar, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# -------------------------------
# MAP
# -------------------------------
st.markdown('<div class="section">', unsafe_allow_html=True)

map_df = df.groupby("State")["AverageTemperature"].mean().reset_index()

fig_map = px.choropleth(
    map_df,
    geojson=geo,
    locations="State",
    featureidkey="properties.ST_NM",
    color="AverageTemperature",
    title="India Temperature Map"
)

fig_map.update_geos(fitbounds="locations", visible=False)

st.plotly_chart(fig_map, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)