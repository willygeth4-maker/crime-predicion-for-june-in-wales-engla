
import streamlit as st
import pandas as pd
import numpy as np
import os
import base64
import mimetypes
import plotly.express as px

st.set_page_config(
    page_title="UK Crime Analysis and Prediction",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

RESULTS_PATH = os.path.join(BASE_DIR, "June_Prediction_Results.csv")
COORDINATES_PATH = os.path.join(BASE_DIR, "Crime_Data_With_Coordinates.csv")

SUPPORTED_IMAGES = [".webp", ".jpg", ".jpeg", ".png", ".bmp"]

BACKGROUND_PATH = None
all_images = []

for root, dirs, files in os.walk(BASE_DIR):
    dirs[:] = [
        d for d in dirs
        if d.lower() not in ["lib", "scripts", "__pycache__", ".venv", ".git"]
    ]

    for filename in files:
        extension = os.path.splitext(filename)[1].lower()

        if extension in SUPPORTED_IMAGES:
            all_images.append(os.path.join(root, filename))

wale_images = [
    path for path in all_images
    if "wale" in os.path.basename(path).lower()
]

if wale_images:
    BACKGROUND_PATH = wale_images[0]
elif all_images:
    BACKGROUND_PATH = all_images[0]

if BACKGROUND_PATH:
    mime_type = mimetypes.guess_type(BACKGROUND_PATH)[0] or "image/webp"

    with open(BACKGROUND_PATH, "rb") as image_file:
        encoded_image = base64.b64encode(image_file.read()).decode("utf-8")

    st.markdown(
        f"""
        <style>
        .stApp {{
            background:
                linear-gradient(
                    rgba(8, 15, 28, 0.80),
                    rgba(8, 15, 28, 0.86)
                ),
                url("data:{mime_type};base64,{encoded_image}");
            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}

        [data-testid="stHeader"] {{
            background: transparent;
        }}

        [data-testid="stSidebar"] {{
            background-color: rgba(12, 22, 38, 0.95);
        }}

        .block-container {{
            padding-top: 2rem;
        }}

        h1, h2, h3, h4, p, label, span {{
            color: white;
        }}

        [data-testid="stMetric"] {{
            background: rgba(25, 42, 62, 0.88);
            padding: 25px;
            border-radius: 12px;
            border: 1px solid rgba(255,255,255,0.12);
        }}

        [data-testid="stMetricLabel"] {{
            color: #D1D5DB !important;
            font-size: 20px !important;
        }}

        [data-testid="stMetricValue"] {{
            color: white !important;
            font-size: 65px !important;
            font-weight: bold !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

else:
    st.markdown("""
    <style>
    .stApp {
        background-color: #101827;
    }
    h1, h2, h3, h4, p, label, span {
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

    st.warning("No background image found. Check that wale.webp.webp is in the project folder.")

st.title("UK Crime Analysis and Prediction")
st.caption("England and Wales | June Crime Prediction")

if not os.path.exists(RESULTS_PATH):
    st.error("Prediction results file not found.")
    st.code(RESULTS_PATH)
    st.stop()

try:
    results = pd.read_csv(
        RESULTS_PATH,
        dtype={"LSOA code": str}
    )
except Exception as e:
    st.error(f"Could not read prediction results: {e}")
    st.stop()

required_columns = [
    "LSOA code",
    "LSOA name",
    "Predicted_Crime_Count",
    "Actual_Crime_Count",
    "Difference"
]

missing = [col for col in required_columns if col not in results.columns]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()

for col in [
    "Predicted_Crime_Count",
    "Actual_Crime_Count",
    "Difference"
]:
    results[col] = pd.to_numeric(results[col], errors="coerce")

results = results.dropna(
    subset=["Predicted_Crime_Count", "Actual_Crime_Count"]
).copy()

results["LSOA code"] = results["LSOA code"].astype(str).str.strip()

if results.empty:
    st.error("No valid prediction records were found.")
    st.stop()

total_predicted = results["Predicted_Crime_Count"].sum()
total_actual = results["Actual_Crime_Count"].sum()

st.header("Crime Prediction Overview")

st.metric(
    label="Total Predicted Crimes",
    value=f"{total_predicted:,.0f}"
)

st.header("Predicted Crime vs Actual Crime")

comparison = pd.DataFrame({
    "Crime Type": [
        "Predicted Crime",
        "Actual Crime"
    ],
    "Crime Count": [
        f"{total_predicted:,.0f}",
        f"{total_actual:,.0f}"
    ]
})

st.dataframe(
    comparison,
    use_container_width=True,
    hide_index=True
)

st.header("June Crime Prediction Table")

june_table = results[
    [
        "LSOA name",
        "Predicted_Crime_Count",
        "Actual_Crime_Count",
        "Difference"
    ]
].copy()

june_table["Predicted_Crime_Count"] = june_table["Predicted_Crime_Count"].round().astype(int)
june_table["Actual_Crime_Count"] = june_table["Actual_Crime_Count"].round().astype(int)
june_table["Difference"] = june_table["Difference"].round().astype("Int64")

june_table = june_table.sort_values(
    by="Predicted_Crime_Count",
    ascending=False
)

june_table.columns = [
    "Area",
    "Predicted Crimes",
    "Actual Crimes",
    "Difference"
]

st.dataframe(
    june_table,
    use_container_width=True,
    hide_index=True
)

st.header("Geographical Crime Prediction")

if not os.path.exists(COORDINATES_PATH):
    st.error("Coordinate dataset not found.")
    st.code(COORDINATES_PATH)

else:
    try:
        coordinates = pd.read_csv(
            COORDINATES_PATH,
            dtype={"LSOA code": str}
        )
    except Exception as e:
        st.error(f"Could not read coordinate dataset: {e}")
        coordinates = pd.DataFrame()

    if not coordinates.empty:
        required_geo = [
            "LSOA code",
            "Latitude",
            "Longitude"
        ]

        missing_geo = [
            col for col in required_geo
            if col not in coordinates.columns
        ]

        if missing_geo:
            st.error(f"Missing geographic columns: {missing_geo}")

        else:
            coordinates["LSOA code"] = coordinates["LSOA code"].astype(str).str.strip()

            coordinates["Latitude"] = pd.to_numeric(
                coordinates["Latitude"],
                errors="coerce"
            )

            coordinates["Longitude"] = pd.to_numeric(
                coordinates["Longitude"],
                errors="coerce"
            )

            area_coordinates = (
                coordinates.dropna(
                    subset=["Latitude", "Longitude", "LSOA code"]
                )
                .groupby("LSOA code", as_index=False)
                .agg({
                    "Latitude": "mean",
                    "Longitude": "mean"
                })
            )

            map_data = results.merge(
                area_coordinates,
                on="LSOA code",
                how="inner"
            )

            map_data = map_data.dropna(
                subset=["Latitude", "Longitude"]
            )

            if len(map_data) > 0:
                fig_map = px.scatter_map(
                    map_data,
                    lat="Latitude",
                    lon="Longitude",
                    color="Predicted_Crime_Count",
                    size="Predicted_Crime_Count",
                    hover_name="LSOA name",
                    hover_data={
                        "Predicted_Crime_Count": True,
                        "Actual_Crime_Count": True,
                        "Difference": True,
                        "Latitude": False,
                        "Longitude": False
                    },
                    color_continuous_scale="Reds",
                    zoom=5,
                    height=700,
                    title="Predicted Crime Across England and Wales"
                )

                fig_map.update_layout(
                    map_style="carto-darkmatter",
                    template="plotly_dark",
                    font=dict(color="white"),
                    margin={
                        "r": 0,
                        "t": 50,
                        "l": 0,
                        "b": 0
                    }
                )

                st.plotly_chart(
                    fig_map,
                    use_container_width=True
                )

            else:
                st.error(
                    "No matching LSOA codes were found between "
                    "the prediction and coordinate datasets."
                )

st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:20px;">
        <p style="color:#D1D5DB; font-size:16px;">
            Epsilon AI Academy
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

