import pandas as pd
import numpy as np
from src.data_validator import load_rules
from src.quality_pipeline import RULES_PATH
from src.quality_pipeline import run_quality_pipeline, generate_cleaning_summary, generate_quality_summary, generate_final_report
import src.quality_pipeline as quality_pipeline
from src.history_manager import (
    initialize_database as real_initialize_database,
    create_connection as real_create_connection,
    get_quality_history,
)


def test_run_quality_pipeline():
    path = r"C:\Users\Meta Pc\PycharmProjects\DataSentry\data\pipeline_test.csv"
    rules = load_rules(RULES_PATH)
    result = run_quality_pipeline(path, ["product", "unit_price", "units_sold", "region"], rules)
    df, initial_report, cleaned_df, final_report, cleaning_summary = result

    assert initial_report["quality_score"] == 100
    assert final_report["quality_score"] == 100

    assert cleaning_summary['original_rows'] == 6
    assert cleaning_summary['categories_normalized'] == 0
    assert cleaning_summary['invalid_numeric'] == 0
    assert cleaning_summary["after_invalid_numeric"] == 6
    assert cleaning_summary['duplicates_removed'] == 0
    assert cleaning_summary["after_duplicate_removal"] == 6
    assert cleaning_summary['handle_missing_value'] == 0
    assert cleaning_summary["after_handle_missing_value"] == 6

    assert final_report['missing_values_count'] == 0

    assert len(df) == 6
    assert len(cleaned_df) == 6

def test_run_quality_pipeline_dirty():
    path = r"C:\Users\Meta Pc\PycharmProjects\DataSentry\data\pipeline_dirty_test.csv"
    rules = load_rules(RULES_PATH)
    result = run_quality_pipeline(path, ["product", "unit_price", "units_sold", "region"], rules)
    df, initial_report, cleaned_df, final_report, cleaning_summary = result

    assert cleaning_summary["original_rows"] == 9
    assert cleaning_summary['duplicates_removed'] == 1
    assert cleaning_summary["after_duplicate_removal"] == 8
    assert cleaning_summary['invalid_numeric'] == 1
    assert cleaning_summary["after_invalid_numeric"] == 7

    assert cleaning_summary['categories_normalized'] > 0

    assert cleaning_summary['handle_missing_value'] == 0
    assert cleaning_summary['after_handle_missing_value'] == 8

    assert "laptop" not in cleaned_df["product"].values
    assert "berlin" not in cleaned_df["region"].values

    assert final_report['missing_values_count'] == 0
    assert final_report['quality_score'] > initial_report['quality_score']

    assert len(cleaned_df) == 7
    assert cleaned_df.duplicated().sum() == 0

def test_generate_cleaning_summary():
    cleaning_summary = {
        "original_rows": 10,
        "duplicates_removed": 2,
        "after_duplicate_removal": 8,
        "handle_missing_value": 1,
        "after_handle_missing_value": 7,
        "invalid_numeric": 1,
        "after_invalid_numeric": 6,
        "categories_normalized": 3,
        "after_normalize_categories": 6,
        "anomalies_detected": 2,
        "normal_rows": 6,
        "anomaly_percentage": 25.0
    }
    result = generate_cleaning_summary(cleaning_summary)

    assert isinstance(result, str)
    assert "DataSentry Cleaning Report" in result
    assert "Original Rows: 10" in result

    assert "Duplicates Removed: 2" in result
    assert "Rows After Duplicate Removal: 8" in result
    assert "Rows Removed During Missing Value Handling: 1" in result

    assert "Rows After Missing Value Handling: 7" in result
    assert "Invalid Numeric Rows Removed: 1" in result
    assert "Rows After Invalid Numeric Handling: 6" in result

    assert "Category Cells Normalized: 3" in result
    assert "Final Rows: 6" in result
    assert "Total Rows Removed: 4" in result

    assert "Anomalies Detected: 2" in result
    assert "Normal Rows: 6" in result
    assert "Anomaly Percentage: 25.00%" in result

def test_generate_quality_summary():
    report = {"quality_score":85.75,
              "missing_values_count":2,
              "duplicate_count":1,
              "missing_columns":["region"],
              "incorrect_types":["unit_price"],
              "invalid_numeric_count":{"units_sold": 2, "unit_price": 1},
              "out_of_range_count":{"units_sold": 1, "unit_price": 2},
              "wrong_categories":{
                "product": pd.Series({"Atlantis": 2}),
                "region": pd.Series(dtype="int64")
                }}
    result = generate_quality_summary(report)

    assert isinstance(result, str)
    assert "DataSentry Quality Report" in result
    assert "Quality Score: 85.75" in result
    assert "Missing Values: 2" in result
    assert "Duplicate Rows: 1" in result
    assert "Invalid Categories: 2" in result
    assert "Invalid Numeric Values: 3" in result
    assert "Missing Columns: 1" in result
    assert "Incorrect Column Types: 1" in result
    assert "units_sold: 1" in result
    assert "unit_price: 2" in result
    assert "Atlantis:2" in result
    assert "No invalid categories found" in result

def test_generate_quality_summary_empty_values():
    report = {"quality_score":None,
              "missing_values_count":2,
              "duplicate_count":1,
              "missing_columns":["region"],
              "incorrect_types":["unit_price"],
              "invalid_numeric_count":{"units_sold": 2, "unit_price": 1},
              "out_of_range_count":{},
              "wrong_categories":{
                "product": pd.Series({"Atlantis": 2}),
                "region": pd.Series(dtype="int64")
                }}
    result = generate_quality_summary(report)

    assert isinstance(result, str)
    assert "Quality Score: N/A" in result
    assert "No out-of-range values found" in result

def test_generate_final_report():
    initial_report = {"quality_score":85.75,
              "missing_values_count":2,
              "duplicate_count":1,
              "missing_columns":["region"],
              "incorrect_types":["unit_price"],
              "invalid_numeric_count":{"units_sold": 2, "unit_price": 1},
              "out_of_range_count":{"units_sold": 1, "unit_price": 2},
              "wrong_categories":{
                "product": pd.Series({"Atlantis": 2}),
                "region": pd.Series(dtype="int64")
                }}
    final_report = {"quality_score": 100,
              "missing_values_count": 0,
              "duplicate_count": 0,
              "missing_columns": [],
              "incorrect_types": [],
              "invalid_numeric_count": {"units_sold": 0, "unit_price": 0},
              "out_of_range_count": {"units_sold": 0, "unit_price": 0},
              "wrong_categories": {
                  "product": pd.Series(dtype="int64"),
                  "region": pd.Series(dtype="int64")
              }}
    cleaning_summary = {
        "original_rows": 10,
        "duplicates_removed": 2,
        "after_duplicate_removal": 8,
        "handle_missing_value": 1,
        "after_handle_missing_value": 7,
        "invalid_numeric": 1,
        "after_invalid_numeric": 6,
        "categories_normalized": 3,
        "after_normalize_categories": 6,
        "anomalies_detected": None,
        "normal_rows": None,
        "anomaly_percentage": None
    }
    result = generate_final_report(initial_report, final_report, cleaning_summary)

    assert  isinstance(result, str)
    assert "DATASENTRY REPORT" in result
    assert "INITIAL DATA QUALITY" in result
    assert "CLEANING SUMMARY" in result
    assert "FINAL DATA QUALITY" in result
    assert "Quality Score: 85.75" in result
    assert "Quality Score: 100.00" in result
    assert "Original Rows: 10" in result

def test_run_quality_pipeline_with_anomalies():
    path = r"C:\Users\Meta Pc\PycharmProjects\DataSentry\data\pipeline_test.csv"
    rules = load_rules(RULES_PATH)
    result = run_quality_pipeline(path, ["product", "unit_price", "units_sold", "region"], rules, detect_anomalies=True)
    df, initial_report, cleaned_df, final_report, cleaning_summary = result

    assert "is_anomaly" in cleaned_df.columns
    assert cleaned_df["is_anomaly"].dtype == bool
    assert len(df) == len(cleaned_df)

def test_run_quality_pipeline_without_anomalies():
    path = r"C:\Users\Meta Pc\PycharmProjects\DataSentry\data\pipeline_test.csv"
    rules = load_rules(RULES_PATH)
    result = run_quality_pipeline(path, ["product", "unit_price", "units_sold", "region"], rules)
    df, initial_report, cleaned_df, final_report, cleaning_summary = result

    assert "is_anomaly" not in cleaned_df.columns

def test_generate_cleaning_summary_without_anomalies():
    cleaning_summary = {
        "original_rows": 10,
        "duplicates_removed": 2,
        "after_duplicate_removal": 8,
        "handle_missing_value": 1,
        "after_handle_missing_value": 7,
        "invalid_numeric": 1,
        "after_invalid_numeric": 6,
        "categories_normalized": 3,
        "after_normalize_categories": 6,
        "anomalies_detected": None,
        "normal_rows": None,
        "anomaly_percentage": None
    }
    result = generate_cleaning_summary(cleaning_summary)

    assert "Anomalies Detected:" not in result
    assert "Normal Rows:" not in result
    assert "Anomaly Percentage:" not in result

def test_run_quality_pipeline_empty_after_cleaning(monkeypatch):
    def fake_anomaly_detection(df, features=None):
        result = df.iloc[0:0].copy()
        result["is_anomaly"] = pd.Series(dtype=bool)
        return result

    monkeypatch.setattr(
        "src.quality_pipeline.run_anomaly_detection",
        fake_anomaly_detection
    )

    path = r"C:\Users\Meta Pc\PycharmProjects\DataSentry\data\pipeline_test.csv"
    rules = load_rules(RULES_PATH)

    result = run_quality_pipeline(
        path,
        ["product", "unit_price", "units_sold", "region"],
        rules,
        detect_anomalies=True
    )

    df, initial_report, cleaned_df, final_report, cleaning_summary = result

    assert len(cleaned_df) == 0
    assert cleaning_summary["anomalies_detected"] == 0
    assert cleaning_summary["normal_rows"] == 0
    assert cleaning_summary["anomaly_percentage"] == 0

def test_pipeline_saves_quality_history(tmp_path, monkeypatch):
    db_path = tmp_path / "test_history.db"

    # Use a temporary database instead of the real project database
    monkeypatch.setattr(
        quality_pipeline,
        "initialize_database",
        lambda: real_initialize_database(db_path)
    )
    monkeypatch.setattr(
        quality_pipeline,
        "create_connection",
        lambda: real_create_connection(db_path)
    )

    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [10, 20],
        "unit_price": [100, 50],
        "region": ["Berlin", "Paris"]
    })

    # Mock CSV loading and cleaning operations
    monkeypatch.setattr(
        quality_pipeline, "load_csv",
        lambda path: df.copy()
    )

    monkeypatch.setattr(
        quality_pipeline.data_cleaner,
        "remove_duplicates",
        lambda data: data
    )
    monkeypatch.setattr(
        quality_pipeline.data_cleaner,
        "handle_missing_values",
        lambda data: data
    )
    monkeypatch.setattr(
        quality_pipeline.data_cleaner,
        "handle_invalid_numeric",
        lambda data: data
    )
    monkeypatch.setattr(
        quality_pipeline.data_cleaner,
        "normalize_categories",
        lambda data, rules: data
    )

    report = {
        "quality_score": 95.5,
        "missing_values_count": 0,
        "duplicate_count": 0
    }

    monkeypatch.setattr(
        quality_pipeline,
        "generate_quality_report",
        lambda data, columns, rules: report
    )

    result = quality_pipeline.run_quality_pipeline(
        "fake.csv",
        list(df.columns),
        {}
    )

    # Check that pipeline saved exactly one history record
    connection = real_create_connection(db_path)
    records = get_quality_history(connection)

    assert len(records) == 1
    assert records[0][2] == result[3]["quality_score"]
    assert records[0][2] == 95.5
    assert records[0][3] == len(result[2])
    assert records[0][4] is None
    assert records[0][5] == 0
    assert records[0][6] == 0

    connection.close()

