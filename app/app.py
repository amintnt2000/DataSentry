import sys
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
import streamlit as st
import tempfile

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

RULES_PATH = PROJECT_ROOT / "config" / "data_rules.json"

from src.quality_pipeline import run_quality_pipeline
from src.data_validator import load_rules
from src.column_mapper import detect_column_roles, validate_column_mapping, apply_column_mapping

print("DataSentry is starting...")

print("NumPy:", np.__version__)
print("Pandas:", pd.__version__)
print("scikit_learn", sklearn.__version__)

st.title("DataSentry Dashboard")
st.header("Data Quality Overview")

st.write("Hey im the dev this is a first major code i wrote.\n"
         "This is my first major application. DataSentry is designed to help data scientists and organizations assess, clean, and improve their data quality.\n")

st.subheader("Environment Information")
st.write("Python:", sys.version)
st.write("NumPy:", np.__version__)
st.write("Pandas:", pd.__version__)
st.write("scikit_learn", sklearn.__version__)

st.subheader("Data Quality Metrics")


file = st.file_uploader("Choose a file", type="csv")

if file is not None:
    df_file = pd.read_csv(file)

    detected_roles = detect_column_roles(df_file)
    st.write(detected_roles)

    roles = [
        "ID","Category","Price",
        "Quantity","Location","Date","Ignore"
    ]
    column_mapping = {}
    for column in detected_roles:
        column_mapping[column] = st.selectbox(column, roles, roles.index(detected_roles[column]))

    try:
        mapping_valid = validate_column_mapping(column_mapping)
        st.success("Column mapping is valid!")
    except ValueError:
        mapping_valid = False
        st.error("Invalid column mapping!")


    run_button = st.button("Run Quality Check")

    if run_button and mapping_valid:
        mapped_df = apply_column_mapping(df_file, column_mapping)

        required_columns = ["product", "unit_price", "units_sold", "region"]
        missing_columns = set(required_columns) - set(mapped_df.columns)
        if missing_columns:
            st.error(f"Missing required columns: {", ".join(missing_columns)}")
            st.stop()

        st.dataframe( mapped_df)
        col4, col5, col6 = st.columns(3)
        with col4:
            st.metric("Total Rows",  mapped_df.shape[0])
        with col5:
            st.metric("Total Columns",  mapped_df.shape[1])
        with col6:
            st.metric("Missing Values",  mapped_df.isnull().sum().sum())
        st.write( mapped_df.columns.tolist())
        st.write( mapped_df.dtypes)

        temp_file = tempfile.NamedTemporaryFile(suffix=".csv", delete=False)

        read = mapped_df.to_csv(index=False).encode("utf-8")
        temp_file.write(read)
        temp_file.close()

        original_df, initial_report, cleaned_df, final_report, cleaning_summary = run_quality_pipeline(
            path = temp_file.name,
            columns = mapped_df.columns.tolist(),
            rules = load_rules(RULES_PATH)
            )

        col7, col8, col9 = st.columns(3)
        with col7:
            st.metric("Quality Score", f"{final_report['quality_score']:.2f}%")
        with col8:
            st.metric("Total Rows", len(cleaned_df))
        with col9:
            if cleaning_summary["anomalies_detected"] is not None:
                st.metric("Anomalies", cleaning_summary["anomalies_detected"])
            else:
                st.metric("Anomalies", "Not detected")

        col10, col11 = st.columns(2)

        with col10:
            st.subheader("Before Cleaning")
            st.metric("Quality Score", f"{initial_report['quality_score']:.2f}%")

        with col11:
            st.subheader("After Cleaning")
            st.metric("Quality Score", f"{final_report['quality_score']:.2f}%")

        quality_improvement = final_report['quality_score'] - initial_report['quality_score']
        st.metric("Quality Improvement", f"{quality_improvement:.2f}%", delta=f"{quality_improvement:.2f}%")

        st.subheader("Cleaning Summary")
        col12, col13, col14, col15 =st.columns(4)
        with col12:
            st.metric("Original Rows", cleaning_summary["original_rows"])
        with col13:
            st.metric("Duplicates Removed", cleaning_summary["duplicates_removed"])
        with col14:
            st.metric("Invalid Numeric", cleaning_summary["invalid_numeric"])
        with col15:
            st.metric("Categories Normalized", cleaning_summary["categories_normalized"])

        report_df = pd.DataFrame({"Metric":["quality_score", "missing_values_count", "duplicate_count", "out_of_range_count"],
                                  "Values":[final_report["quality_score"], final_report["missing_values_count"],
                                            final_report["duplicate_count"],final_report["out_of_range_count"]]})
        with st.expander("Detailed Quality Report"):
            st.dataframe(report_df)

        initial_report_df = pd.DataFrame({"Metric":["quality_score", "missing_values_count", "duplicate_count", "out_of_range_count"],
                                          "Values": [initial_report["quality_score"], initial_report["missing_values_count"],
                                                     initial_report["duplicate_count"], initial_report["out_of_range_count"]]
                                          })
        with st.expander("Preliminary Report"):
            st.dataframe(initial_report_df)

        final_report_df = pd.DataFrame({"Metric":["quality_score", "missing_values_count", "duplicate_count", "out_of_range_count"],
                                          "Values": [final_report["quality_score"], final_report["missing_values_count"],
                                                     final_report["duplicate_count"], final_report["out_of_range_count"]]
                                          })
        with st.expander("Final Report"):
            st.dataframe(final_report_df)

        cleaning_df = pd.DataFrame({"Cleaning Step":["After Duplicate Removal", "After Missing Values Handling",
                                                     "After Invalid Numeric Handling", "After Category Normalization"],
                                   "Rows Remaining":[cleaning_summary["after_duplicate_removal"], cleaning_summary["after_handle_missing_value"],
                                                     cleaning_summary["after_invalid_numeric"], cleaning_summary["after_normalize_categories"]]})
        with st.expander("Cleaning Progress"):
            st.dataframe(cleaning_df)
