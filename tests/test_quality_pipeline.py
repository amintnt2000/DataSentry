from multiprocessing.reduction import duplicate

import pandas as pd
import numpy as np
from src.data_validator import load_rules
from src.quality_pipeline import RULES_PATH
from src.quality_pipeline import run_quality_pipeline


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