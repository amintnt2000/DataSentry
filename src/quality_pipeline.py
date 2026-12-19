import pandas as pd
from src.data_validator import generate_quality_report
from src import data_cleaner
from src.data_loader import load_csv
from pathlib import Path
from src.anomaly_detector import detect_anomalies as run_anomaly_detection
from src.history_manager import initialize_database, create_connection, save_quality_history
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = PROJECT_ROOT / "config" / "data_rules.json"

def run_quality_pipeline(path, columns:list, rules, detect_anomalies=False, anomaly_features=None):
    df = load_csv(path)
    cleaning_summary = {
        "original_rows": len(df)
    }
    initial_report = generate_quality_report(df, columns, rules)
    df_copy = df.copy()
    df_copy = data_cleaner.remove_duplicates(df_copy)
    cleaning_summary["after_duplicate_removal"] = len(df_copy)
    cleaning_summary["duplicates_removed"] = cleaning_summary["original_rows"] - len(df_copy)
    df_copy = data_cleaner.handle_missing_values(df_copy)
    cleaning_summary["after_handle_missing_value"] = len(df_copy)
    cleaning_summary["handle_missing_value"] = cleaning_summary["after_duplicate_removal"] - len(df_copy)
    df_copy = data_cleaner.handle_invalid_numeric(df_copy)
    cleaning_summary["after_invalid_numeric"] = len(df_copy)
    cleaning_summary["invalid_numeric"] = cleaning_summary["after_handle_missing_value"] - len(df_copy)
    df_1 = df_copy.copy()
    df_copy = data_cleaner.normalize_categories(df_copy, rules)
    if detect_anomalies is True:
        df_copy = run_anomaly_detection(df_copy, anomaly_features)
    if "is_anomaly" in df_copy.columns:
        if len(df_copy) > 0:
            cleaning_summary["anomalies_detected"] = df_copy["is_anomaly"].sum()
            cleaning_summary["normal_rows"] = len(df_copy) - cleaning_summary["anomalies_detected"]
            cleaning_summary["anomaly_percentage"] = cleaning_summary["anomalies_detected"] / len(df_copy) * 100
        else:
            cleaning_summary["anomalies_detected"] = 0
            cleaning_summary["normal_rows"] = 0
            cleaning_summary["anomaly_percentage"] = 0
    else:

        cleaning_summary["anomalies_detected"] = None
        cleaning_summary["normal_rows"] = None
        cleaning_summary["anomaly_percentage"] = None
    cleaning_summary["after_normalize_categories"] = len(df_copy)
    cleaning_summary["categories_normalized"] = df_copy.ne(df_1).sum().sum()
    final_report = generate_quality_report(df_copy, columns, rules)
    initialize_database()
    connection = create_connection()
    cursor = connection.cursor()
    timestamp = datetime.now().isoformat()
    save_quality_history(
        connection,
        cursor,
        timestamp,
        final_report["quality_score"],
        len(df_copy),
        cleaning_summary["anomalies_detected"],
        final_report["missing_values_count"],
        final_report["duplicate_count"]
    )
    connection.close()
    return (df, initial_report, df_copy, final_report, cleaning_summary)

def generate_cleaning_summary(cleaning_summary):
    anomaly_text = ""
    if cleaning_summary["anomalies_detected"] is not None:
        anomaly_text = (f"Anomalies Detected: {cleaning_summary['anomalies_detected']}\n"
                        f"Normal Rows: {cleaning_summary['normal_rows']}\n"
                        f"Anomaly Percentage: {cleaning_summary['anomaly_percentage']:.2f}%\n")
    return ("DataSentry Cleaning Report\n"
            "--------------------------\n"
            f"Original Rows: {cleaning_summary['original_rows']}\n"
            f"Duplicates Removed: {cleaning_summary['duplicates_removed']}\n"
            f"Rows After Duplicate Removal: {cleaning_summary['after_duplicate_removal']}\n"
            f"Rows Removed During Missing Value Handling: {cleaning_summary['handle_missing_value']}\n"
            f"Rows After Missing Value Handling: {cleaning_summary['after_handle_missing_value']}\n"
            f"Invalid Numeric Rows Removed: {cleaning_summary['invalid_numeric']}\n"
            f"Rows After Invalid Numeric Handling: {cleaning_summary['after_invalid_numeric']}\n"
            f"Category Cells Normalized: {cleaning_summary['categories_normalized']}\n"
            f"Final Rows: {cleaning_summary['after_normalize_categories']}\n"
            f"Total Rows Removed: {cleaning_summary['original_rows'] - cleaning_summary['after_invalid_numeric']}\n"
            f"{anomaly_text}\n")


def generate_quality_summary(report):
    wrong_cat = 0
    for val in report['wrong_categories'].values():
        wrong_cat += val.sum()
    invalid_numeric = 0
    for val in report['invalid_numeric_count'].values():
        invalid_numeric +=  val
    if report['quality_score'] is not None:
        score = f"{report['quality_score']:.2f}"
    else:
        score = "N/A"
    out_range = ""
    values = 0
    for key , val in report['out_of_range_count'].items():
        out_range += f"{key}: {val}\n"
        values += val
    if values == 0:
        out_range = "No out-of-range values found"
    category = {}
    for key , val in report["wrong_categories"].items():
        if not val.empty:
            category[key] = val
        else:
            category[key] = "category is empty"
    wrong_categories_text = ""
    for key ,val in category.items():
        if isinstance(val, pd.Series):
            wrong_categories_text += f'{key}:\n'
            for k, v  in val.items():
                wrong_categories_text += f'   {k}:{v}\n'
        else:
            wrong_categories_text += f'{key}:\n'
            wrong_categories_text += "    No invalid categories found\n"
    return ("DataSentry Quality Report\n"
            "-------------------------\n"
            f"Quality Score: {score}\n"
            f"Missing Values: {report['missing_values_count']}\n"
            f"Duplicate Rows: {report['duplicate_count']}\n"
            f"Invalid Categories: {wrong_cat}\n"
            f"Invalid Numeric Values: {invalid_numeric}\n"
            f"Missing Columns: {len(report['missing_columns'])}\n"
            f"Incorrect Column Types: {len(report['incorrect_types'])}\n"
            f"Out of Range Values: \n"
            f"{out_range}\n"
            f"Wrong Categories:\n"
            f"{wrong_categories_text}\n")

def generate_final_report(initial_report, final_report, cleaning_summary):
    initial_quality = generate_quality_summary(initial_report)
    final_quality = generate_quality_summary(final_report)
    cleaning_report = generate_cleaning_summary(cleaning_summary)
    return ("================================\n"
            "DATASENTRY REPORT\n"
            "================================\n"
            "[INITIAL DATA QUALITY]\n"
            f"{initial_quality}\n\n"
            "[CLEANING SUMMARY]\n"
            f"{cleaning_report}\n\n"
            "[FINAL DATA QUALITY]\n"
            f"{final_quality}\n\n"
            "================================")

