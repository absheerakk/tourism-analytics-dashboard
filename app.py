import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import timedelta, datetime
import matplotlib.pyplot as plt

#set page config
st.set_page_config(page_title="Tourism Dashboard", page_icon="🌍",layout="wide")

# Custom CSS for background + dropdowns
st.markdown(
    """
    <style>
    
    /* Main background */
    .stApp {
        background-color: white;
    }

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #2E4053;
    }

    /* Sidebar text color */
    [data-testid="stSidebar"] * {
        color: white;
    }

    /* Dropdown (selectbox) background + text */
    div[data-baseweb="select"] > div {
        background-color: #34495E;  /* dropdown box color */
        color: white;               /* text color */
    }
    div[data-baseweb="select"] span {
        color: white !important;    /* selected text color */
    }
    div[data-baseweb="popover"] {
        background-color: #2E4053 !important; /* dropdown options background */
        color: white !important;              /* dropdown options text */
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ----------------------------
# 1. Load Data
# ----------------------------
@st.cache_data
def load_data():
    # --- Load tourism data ---
    tourism = pd.read_csv("data/tourism.csv")

    # Clean ARRIVALS
    tourism["ARRIVALS"] = (
        tourism["ARRIVALS"].astype(str)
        .str.replace(",", "", regex=False)
        .astype(float)
    )

    # Clean EXPENDITURE if present
    if "EXPENDITURE" in tourism.columns:
        tourism["EXPENDITURE"] = (
            tourism["EXPENDITURE"].astype(str)
            .str.replace(",", "", regex=False)
            .astype(float)
        )

    # Ensure YEAR is int
    tourism["YEAR"] = tourism["YEAR"].astype(int)

    # Strip COUNTRY names
    if "COUNTRY" in tourism.columns:
        tourism["COUNTRY"] = tourism["COUNTRY"].str.strip()

    # --- Load GDP data ---
    gdp = pd.read_csv("data/gdp.csv")

    # Clean GDP column(s) if needed
    for col in gdp.columns:
        if col not in ["COUNTRY", "YEAR"]:  # assume these are identifiers
            gdp[col] = (
                gdp[col].astype(str)
                .str.replace(",", "", regex=False)
                .astype(float)
            )

    gdp["YEAR"] = gdp["YEAR"].astype(int)
    gdp["COUNTRY"] = gdp["COUNTRY"].str.strip()

    # --- Merge both datasets on COUNTRY + YEAR ---
    with_gdp = pd.merge(tourism, gdp, on=["COUNTRY", "YEAR"], how="inner")

    return tourism, gdp, with_gdp


tourism, gdp, with_gdp = load_data()


# ----------------------------
# 2. Sidebar Controls
# ----------------------------
#setup input widgets
st.logo(image="images/streamlit-logo-primary-colormark-lighttext.png",
    icon_image="images/streamlit-mark-color.png")

with st.sidebar:
    st.sidebar.header("Filters")
    year = st.sidebar.selectbox("Select Year", sorted(tourism["YEAR"].unique()),placeholder="YYYY")
    country = st.sidebar.selectbox("Select Country", sorted(tourism["COUNTRY"].unique()),placeholder="country")
    st.caption(f"📌 You selected: {country}, Year {year}")

# Display Key Metrics
st.title("🌍 Tourism Data Analytics Dashboard")

# ROW A1
st.header(f"Tourism Overview: {country.capitalize()} ({year})")
st.markdown("""---""")


# ----------------------------
# 3. Display Metrics
# ----------------------------

# Create columns to show metrics side by side
cols = st.columns(3)

# Filter data based on sidebar selection
filtered_data = tourism[
    (tourism["COUNTRY"] == country) & (tourism["YEAR"] == year)
]
filtered_gdp_data = with_gdp[
    (with_gdp["COUNTRY"] == country) & (with_gdp["YEAR"] == year)
]

# Compute metrics with transformations
total_arrivals = filtered_data["ARRIVALS"].sum() * 1000 if "ARRIVALS" in filtered_data else 0
total_expenditure = filtered_data["EXPENDITURE"].sum() if "EXPENDITURE" in filtered_data else 0
gdp_contribution = filtered_gdp_data["GDP"].sum() if "GDP" in filtered_gdp_data else 0

# ----------------------------
# Compute previous year metrics
# ----------------------------
prev_year = year - 1
prev_data = tourism[(tourism["COUNTRY"] == country) & (tourism["YEAR"] == prev_year)]
prev_gdp_data = with_gdp[(with_gdp["COUNTRY"] == country) & (with_gdp["YEAR"] == prev_year)]

# Previous year values
prev_arrivals = prev_data["ARRIVALS"].sum() * 1000 if not prev_data.empty else 0
prev_expenditure = prev_data["EXPENDITURE"].sum() if not prev_data.empty else 0
prev_gdp_contribution = prev_gdp_data["GDP"] if not prev_gdp_data.empty else 0



# Metrics list with transformed values

metrics = [
    ("Total Arrivals", int(total_arrivals), total_arrivals - prev_arrivals, '#29b5e8'),
    ("Total Expenditure", total_expenditure, (total_expenditure - prev_expenditure), '#FF9F36'),
    ("GDP Contribution", gdp_contribution, gdp_contribution - prev_gdp_contribution, '#D45B90')
]


# Display metrics
cols = st.columns(len(metrics))
for i, (label, value, delta_val, color) in enumerate(metrics):

    if hasattr(delta_val, "sum"):  # if it’s a Series
        delta_val = delta_val.sum()

    if label == "Total Arrivals":
        value_display = f"{value:,}"
        delta_display = f"{'+' if delta_val >= 0 else '-'}{abs(int(delta_val)):,}"
    elif label == "Total Expenditure":
        value_display = f"${value:,.2f}M"
        delta_display = f"{'+' if delta_val >= 0 else '-'}${abs(delta_val):,.2f}M"
    else:  # GDP Contribution
        value_display = f"{value:.2f}%"
        delta_display = f"{'+' if delta_val >= 0 else '-'}{abs(delta_val):.2f}%"

    cols[i].metric(
        label=label,
        value=value_display,
        delta=delta_display
    )

st.markdown("""---""")

# visualizations

# 1. global trends

#st.header(f"Global Tourism Trends Over The Years [2008 - 2021]:")
st.subheader(f"Global Tourism Trends (2008-2021): ")


# Global trend aggregation

global_trend = tourism.groupby("YEAR")["ARRIVALS"].sum().reset_index()

fig_trend = px.line(
    global_trend, 
    x="YEAR", 
    y="ARRIVALS",
    title="Total Global Arrivals Over Time"
)

# Adjust title spacing
fig_trend.update_layout(
    height = 500,
    title=dict(
        x=0.5,          # center title (0=left, 0.5=center, 1=right)
        y=0.95,         # move title up/down (default ~0.9)
        xanchor="center",
        yanchor="top",
        pad=dict(t=30) # extra padding from top (increase/decrease for spacing)
    )
)

st.plotly_chart(fig_trend, use_container_width=True)

#2. bar chart - all years top 10

st.markdown(f"### 🏆 Top 10 Tourist Destinations (2008-2021)")
top10_all = (
    tourism[tourism["YEAR"].between(2008, 2021)]
    .sort_values(by=["YEAR", "ARRIVALS"], ascending=[True, False])
)

# Keep only top 10 per year
top10_all = top10_all.groupby("YEAR").head(10).reset_index(drop=True)

fig_top10 = px.bar(
    top10_all,
    x="COUNTRY",
    y="ARRIVALS",
    color="ARRIVALS",
    text="ARRIVALS",
    animation_frame="YEAR",    # <-- slider for years
    animation_group="COUNTRY", # keep country colors consistent
    color_continuous_scale="Blues",
    title="Top 10 Tourist Destinations (2008–2021)"
)

fig_top10.update_traces(
    texttemplate='%{text:,.0f}',
    textposition="outside"
)

fig_top10.update_layout(
    height = 600,
    xaxis_title="Country",
    yaxis_title="Arrivals",
    coloraxis_showscale=False,
    plot_bgcolor="white",
    bargap=0.4,
    font=dict(size=12),
    title=dict(x=0.5, y=0.95, xanchor="center", yanchor="top", pad=dict(t=30))
)

st.plotly_chart(fig_top10, use_container_width=True)

# 3. bar graph - top 10 countries

st.markdown(f"### 🏆 Top 10 Destinations in {year}")
top10 = (
    tourism[tourism["YEAR"] == year]
    .sort_values(by="ARRIVALS", ascending=False)
    .head(10)
)

fig_top10 = px.bar( 
    top10,
    x="COUNTRY", 
    y="ARRIVALS",
    title=f"Top 10 Tourist Destinations in {year}",
    text="ARRIVALS",   # show values on bars  # color intensity based on arrivals  # nice color palette
)

# Make it horizontal for readability (optional)
fig_top10.update_traces(
    texttemplate='%{text:,.0f}',  # format numbers with commas
    textposition="outside"        # show labels outside bars
)

# Layout improvements
fig_top10.update_layout(
    height = 600,
    title=dict(
        x=0.5,
        y=0.95,
        xanchor="center",
        yanchor="top",
        pad=dict(t=30)
    ),
    xaxis_title="Country",
    yaxis_title="Arrivals",
    coloraxis_showscale=False,     # hide color scale legend
    plot_bgcolor="white",          # clean background
    bargap=0.4,                    # spacing between bars
    font=dict(size=12),            # consistent font size
)
st.plotly_chart(fig_top10, use_container_width=True)


# 4. chloropleth


st.markdown(f"### 🗺️ World Tourism Map - {year}")
map_data = tourism[tourism["YEAR"] == year]

fig_map = px.choropleth(
    map_data,
    locations="COUNTRY",
    locationmode="country names",
    color="ARRIVALS",
    hover_name="COUNTRY",
    hover_data={"ARRIVALS": ":,.0f"},  # format numbers with commas
    title=f"🌍 Tourist Arrivals by Country ({year})",
    color_continuous_scale="Viridis",   # prettier scale (yellow-green-blue)
)

# Update layout for better aesthetics
fig_map.update_layout(
    title=dict(
        x=0.5,
        y=0.95,
        xanchor="center",
        yanchor="top",
        font=dict(size=18, color="#2E4053")
    ),
    geo=dict(
        showframe=False,     # remove map frame
        showcoastlines=True, # show coastlines
        projection_type="natural earth", # better projection
    ),
    coloraxis_colorbar=dict(
        title="Arrivals",
        tickformat=",",   # comma format for large numbers
    )
)

st.plotly_chart(fig_map, use_container_width=True)


# 5. correlation

# ---- Plotly scatter (Animated chart) ----
st.subheader("💰 Tourism Expenditure vs GDP Contribution Over Time")
st.caption("Animated scatter plot showing how tourist spending relates to GDP across countries and years.")

# Drop rows with missing values
scatter_df = with_gdp.dropna(subset=["EXPENDITURE", "GDP", "YEAR"])

fig = px.scatter(
    scatter_df,
    x="EXPENDITURE",
    y="GDP",
    animation_frame="YEAR",
    animation_group="COUNTRY",
    color="COUNTRY",
    hover_name="COUNTRY",
    size="EXPENDITURE",
    size_max=40,
    title="Tourist Expenditure vs Contribution to GDP Over Years",
    labels={
        "EXPENDITURE": "Tourist Expenditure (Million $)",
        "GDP": "Contribution to GDP (%)",
        "YEAR": "Year"
    }
)

# Display the animated chart
st.plotly_chart(fig, use_container_width=True)



# outlier - covid-19 dip


st.subheader("📉 Global Tourism Trends Highlighting the COVID-19 Dip")
st.caption("Each line represents a country’s tourism arrivals over the years. The sharp decline in 2020 indicates the COVID-19 impact.")

# Make sure you have ARRIVALS, COUNTRY, YEAR in your DataFrame
fig = px.line(
    with_gdp,
    x="YEAR",
    y="ARRIVALS",
    color="COUNTRY",
    line_group="COUNTRY",
    hover_name="COUNTRY",
    labels={"ARRIVALS": "Tourist Arrivals", "YEAR": "Year"},
    title="Tourism Arrivals Across Countries (2000–2022) with COVID-19 Dip"
)

# Optional: add vertical line for 2020
fig.add_vline(x=2020, line_dash="dash", line_color="red",
              annotation_text="COVID-19", annotation_position="top left")

fig.update_layout(
    width=900,
    height=600,
    plot_bgcolor="white",
    xaxis=dict(showgrid=True, zeroline=False),
    yaxis=dict(showgrid=True, zeroline=False)
)

st.plotly_chart(fig, use_container_width=True)


# last -  DataFrame display

with st.expander('📊 View Tourism Dataset'):
    st.caption("This table displays the tourism dataset.")
    st.dataframe(with_gdp.style.highlight_max(axis=0, color='#E8F6F3'))
