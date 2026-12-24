
import json
import tempfile

import pandas as pd
import plotly.express as px
import streamlit as st

from pipeline import scan_dataset, encode_dataset
from sample_data import generate_sample_csv
from exceptions import PipelineError


st.set_page_config(
    page_title="Feature Engineering Workbench",
    page_icon="🧬",
    layout="wide"
)


# -------------------------------
# CUSTOM STYLING
# -------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0b1120;
        color: #e2e8f0;
    }

    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    .main-title {
        font-size: 36px;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #94a3b8;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .section-title {
        color: #e2e8f0;
        font-size: 21px;
        font-weight: 700;
        margin-top: 20px;
    }

    div[data-testid="stMetric"] {
        background: #172033;
        border: 1px solid #263449;
        padding: 18px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #94a3b8;
    }

    div[data-testid="stMetricValue"] {
        color: #f8fafc;
    }

    .stButton button,
    .stDownloadButton button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# -------------------------------
# HEADER
# -------------------------------

st.markdown(
    '<div class="main-title">🧬 Categorical Feature Engineering Workbench</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'A Python-based workspace for categorical analysis, '
    'schema validation and feature encoding.'
    '</div>',
    unsafe_allow_html=True
)


# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("Data Configuration")

data_source = st.sidebar.radio(
    "Choose dataset",
    [
        "Sample dataset",
        "Upload CSV"
    ]
)

uploaded_file = None

if data_source == "Upload CSV":

    uploaded_file = st.sidebar.file_uploader(
        "Upload retail CSV",
        type=["csv"]
    )

    st.sidebar.caption(
        "Required columns: order_id, region, "
        "product_category, return_status"
    )


# -------------------------------
# LOAD DATA
# -------------------------------

if data_source == "Sample dataset":

    file_obj = generate_sample_csv()

elif uploaded_file is not None:

    try:
        file_obj = uploaded_file.getvalue().decode("utf-8-sig")

        import io
        file_obj = io.StringIO(file_obj)

    except UnicodeDecodeError:

        st.error(
            "The CSV must use UTF-8 encoding."
        )
        st.stop()

else:

    st.info(
        "Upload a CSV file from the sidebar to begin."
    )
    st.stop()


# -------------------------------
# PIPELINE EXECUTION
# -------------------------------

try:

    results = scan_dataset(file_obj)

    mappings = results["mappings"]

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".csv",
        delete=False,
        encoding="utf-8",
        newline=""
    ) as temporary_file:

        encoded_path = temporary_file.name

    rows_encoded = encode_dataset(
        file_obj,
        mappings,
        encoded_path
    )

    with open(
        encoded_path,
        "rb"
    ) as encoded_file:

        encoded_csv_bytes = encoded_file.read()

    st.success(
        "Dataset validated and processed successfully."
    )

except PipelineError as error:

    st.error(f"Pipeline error: {error}")
    st.stop()

except Exception as error:

    st.error(
        f"Unexpected application error: {error}"
    )
    st.stop()


# -------------------------------
# KPI METRICS
# -------------------------------

st.markdown(
    '<div class="section-title">Dataset Overview</div>',
    unsafe_allow_html=True
)

metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "Total Orders",
    f"{results['total_orders']:,}"
)

metric2.metric(
    "Returned Orders",
    f"{results['returned_orders']:,}"
)

metric3.metric(
    "Return Rate",
    f"{results['return_rate']:.2f}%"
)

metric4.metric(
    "Highest Return Region",
    results["top_region"]
)


# -------------------------------
# REGIONAL ANALYSIS
# -------------------------------

st.markdown(
    '<div class="section-title">Regional Return Analysis</div>',
    unsafe_allow_html=True
)

region_data = pd.DataFrame(
    list(results["returns_by_region"].items()),
    columns=["Region", "Returned Orders"]
)

if not region_data.empty:

    region_data = region_data.sort_values(
        "Returned Orders",
        ascending=True
    )

    chart = px.bar(
        region_data,
        x="Returned Orders",
        y="Region",
        orientation="h",
        text="Returned Orders",
        color="Returned Orders",
        color_continuous_scale="teal",
        title="Returned Orders by Region"
    )

    chart.update_layout(
        paper_bgcolor="#0b1120",
        plot_bgcolor="#0b1120",
        font_color="#e2e8f0",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )


# -------------------------------
# CATEGORY INDEXERS
# -------------------------------

st.markdown(
    '<div class="section-title">Categorical Vocabulary Indexers</div>',
    unsafe_allow_html=True
)

st.write(
    "Each unique categorical value receives a deterministic integer ID."
)

mapping_tabs = st.tabs([
    "Regions",
    "Product Categories",
    "Return Status"
])

mapping_columns = [
    "region",
    "product_category",
    "return_status"
]

for tab, column in zip(
    mapping_tabs,
    mapping_columns
):

    with tab:

        mapping_table = pd.DataFrame(
            [
                {
                    "Category": category,
                    "Encoded ID": identifier
                }
                for category, identifier
                in mappings[column].items()
            ]
        )

        st.dataframe(
            mapping_table,
            use_container_width=True,
            hide_index=True
        )


# -------------------------------
# ENCODED DATASET PREVIEW
# -------------------------------

st.markdown(
    '<div class="section-title">Encoded Dataset</div>',
    unsafe_allow_html=True
)

encoded_preview = pd.read_csv(
    encoded_csv_bytes
)

st.dataframe(
    encoded_preview.head(20),
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"{rows_encoded:,} records encoded successfully."
)


# -------------------------------
# DOWNLOADS
# -------------------------------

st.markdown(
    '<div class="section-title">Export Results</div>',
    unsafe_allow_html=True
)

download_col1, download_col2 = st.columns(2)

with download_col1:

    st.download_button(
        label="Download Encoded CSV",
        data=encoded_csv_bytes,
        file_name="encoded_retail_dataset.csv",
        mime="text/csv",
        use_container_width=True
    )

with download_col2:

    mapping_json = json.dumps(
        mappings,
        indent=4
    )

    st.download_button(
        label="Download Category Mappings JSON",
        data=mapping_json,
        file_name="category_mappings.json",
        mime="application/json",
        use_container_width=True
    )


# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.caption(
    "Categorical Feature Engineering Workbench | "
    "Built with Python, Streamlit and Plotly"
)
