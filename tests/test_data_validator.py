import pandas as pd
import numpy as np
from src.data_validator import check_required_columns, check_column_type, count_invalid_numeric_values, check_value_range
from src.data_validator import calculate_error_percentage, calculate_category_validity, calculate_quality_score, generate_quality_report
from src.data_validator import load_rules
from src.quality_pipeline import RULES_PATH


def test_check_required_columns():
    df = pd.DataFrame({"product":[],
                       "region":[]})
    result = check_required_columns(df, ["product", "region", "unit_price"])

    assert isinstance(result, list)
    assert result == ["unit_price"]

def test_check_required_columns_all_exist():
    df = pd.DataFrame({"product":[],
                       "region":[],
                       "unit_price":[]})
    result = check_required_columns(df, ["product", "region", "unit_price"])

    assert isinstance(result, list)
    assert result == []

def test_check_column_type():
    df = pd.DataFrame({"product":["Mouse", "Keyboard"],
                       "region":["London", "Paris"],
                       "unit_price":[100, 200]})
    result = check_column_type(df, {"product":"string", "region":"string", "unit_price":"numeric"})

    assert isinstance(result, list)
    assert result == []

def test_check_column_type_incorrect_num():
    df = pd.DataFrame({"product":["Mouse", "Keyboard"],
                       "region":["London", "Paris"],
                       "unit_price":["100", "200"]})
    result = check_column_type(df, {"product":"string", "region":"string", "unit_price":"numeric"})

    assert isinstance(result, list)
    assert result == []

def test_check_column_type_invalid_num():
    df = pd.DataFrame({"product": ["Mouse", "Keyboard"],
                       "region": ["London", "Paris"],
                       "unit_price": ["unknown", "invalid"]})
    result = check_column_type(df, {"product": "string", "region": "string", "unit_price": "numeric"})

    assert isinstance(result, list)
    assert result == [["unit_price", "numeric"]]

def test_check_column_type_invalid_str():
    df = pd.DataFrame({"product":[1, 2],
                       "region":["London", "Paris"],
                       "unit_price":[100, 200]})
    result = check_column_type(df, {"product":"string", "region":"string", "unit_price":"numeric"})

    assert isinstance(result, list)
    assert result == [["product", "string"]]

def test_check_column_type_mixed_str():
    df = pd.DataFrame({"product": ["Laptop", 20],
                       "region":["London", "Paris"],
                       "unit_price":[100, 200]})
    result = check_column_type(df, {"product":"string", "region":"string", "unit_price":"numeric"})

    assert isinstance(result, list)
    assert result == []

def test_check_column_empty_dataframe_numeric():
    df = pd.DataFrame({"units_sold": pd.Series(dtype="str")})
    result = check_column_type(df, {"units_sold":"numeric"})

    assert result == [['units_sold', 'numeric']]

def test_check_column_empty_dataframe_string():
    df = pd.DataFrame({"product": pd.Series(dtype="float64")})
    result = check_column_type(df, {"product":"string"})

    assert result == [['product', 'string']]

def test_count_invalid_numeric_values():
    df = pd.DataFrame({"units_sold":[10, 20, "unknown", 30, "invalid"]})
    result = count_invalid_numeric_values(df, "units_sold")

    assert result == 2

def test_count_invalid_numeric_values_no_invalid():
    df = pd.DataFrame({"units_sold":[10, 20, 15, 30, 2]})
    result = count_invalid_numeric_values(df, "units_sold")

    assert result == 0

def test_count_invalid_numeric_values_with_nan():
    df = pd.DataFrame({"units_sold": [10, np.nan, "unknown", 20]})
    result = count_invalid_numeric_values(df, "units_sold")

    assert result == 1

def test_check_value_range():
    df = pd.DataFrame({"unit_price":[100, 500, 1200, -10, 800]})
    result = check_value_range(df,"unit_price", {"min": 0, "max": 1000})

    assert result == 2

def test_check_value_range_no_invalid():
    df = pd.DataFrame({"unit_price":[100, 500, 1000, 0, 800]})
    result = check_value_range(df,"unit_price", {"min": 0, "max": 1000})

    assert result == 0

def test_check_value_range_nan():
    df = pd.DataFrame({"unit_price":[100, np.nan, "unknown", 1200]})
    result = check_value_range(df,"unit_price", {"min": 0, "max": 1000})

    assert result == 1

def test_calculate_error_percentage():
    result = calculate_error_percentage(5, 100)

    assert result == 5.0

def test_calculate_error_percentage_zero_rows():
    result = calculate_error_percentage(5, 0)

    assert result is None

def test_calculate_error_percentage_no_errors():
    result = calculate_error_percentage(0, 100)

    assert result == 0.0

def test_calculate_category_validity():
    df = pd.DataFrame({"product":["Laptop", "Mouse", "Atlantis", "Keyboard"],
                       "region":["Berlin", "Paris", "London", "Atlantis"]})
    result = calculate_category_validity(df, {"allowed_categories":{"product":["Laptop", "Mouse", "Keyboard"],
                                                                            "region":["Berlin", "Paris", "London"]}})

    assert result["product"] == 75.0
    assert result["region"] == 75.0

def test_calculate_category_validity_no_invalid():
    df = pd.DataFrame({"product":["Laptop", "Mouse", "Keyboard"],
                       "region":["Berlin", "Paris", "London"]})
    result = calculate_category_validity(df, {"allowed_categories":{"product":["Laptop", "Mouse", "Keyboard"],
                                                                            "region":["Berlin", "Paris", "London"]}})

    assert result["product"] == 100.0
    assert result["region"] == 100.0

def test_calculate_category_validity_empty():
    df = pd.DataFrame({"product":[],
                       "region":[]})
    result = calculate_category_validity(df, {"allowed_categories":{"product":["Laptop", "Mouse", "Keyboard"],
                                                                            "region":["Berlin", "Paris", "London"]}})

    assert result["product"] is None
    assert result["region"] is None


def test_calculate_quality_score_perfect():
    report = {
        "missing_values_percentage": 0,
        "duplicate_percentage": 0,
        "invalid_numeric_percentage": {
            "units_sold": 0,
            "unit_price": 0
        },
        "out_of_range_percentage": {
            "units_sold": 0,
            "unit_price": 0
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard"],
        "region": ["Berlin", "Paris", "London"],
        "units_sold": [10, 20, 15],
        "unit_price": [100, 200, 75]
    })
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert result == 100

def test_calculate_quality_score_with_errors():
    report = {
        "missing_values_percentage": 10,
        "duplicate_percentage": 20,
        "invalid_numeric_percentage": {
            "units_sold": 30,
            "unit_price": 30
        },
        "out_of_range_percentage": {
            "units_sold": 50,
            "unit_price": 50
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
    "product": ["Laptop", "Mouse", "Keyboard", "Atlantis", "Unknown"],
    "region": ["Berlin", "Paris", "London", "Atlantis", "Unknown"],
    "units_sold": [10, 20, 15, 30, 40],
    "unit_price": [100, 200, 75, 300, 400]
})
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert result == 78.57142857142857

def test_calculate_quality_score_with_none():
    report = {
        "missing_values_percentage": None,
        "duplicate_percentage": None,
        "invalid_numeric_percentage": {
            "units_sold": None
        },
        "out_of_range_percentage": {
            "unit_price": None
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard"],
        "region": ["Berlin", "Paris", "London"],
        "units_sold": [10, 20, 15],
        "unit_price": [100, 200, 75]
    })
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert  result == 100

def test_calculate_quality_score_all_none():
    report = {
        "missing_values_percentage": None,
        "duplicate_percentage": None,
        "invalid_numeric_percentage": {
            "units_sold": None,
            "unit_price": None
        },
        "out_of_range_percentage": {
            "units_sold": None,
            "unit_price": None
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": None
    }

    df = pd.DataFrame({
        "product": [],
        "region": [],
        "units_sold": [],
        "unit_price": []
    })

    rules = {
        "required_columns": [],
        "required_columns_type": {},
        "allowed_categories": {},
        "value_ranges": {}
    }

    result = calculate_quality_score(report, df, rules)

    assert result is None

def test_calculate_quality_score_completeness_none():
    report = {
        "missing_values_percentage": None,
        "duplicate_percentage": 20,
        "invalid_numeric_percentage": {
            "units_sold": 30,
            "unit_price": 30
        },
        "out_of_range_percentage": {
            "units_sold": 50,
            "unit_price": 50
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Atlantis", "Unknown"],
        "region": ["Berlin", "Paris", "London", "Atlantis", "Unknown"],
        "units_sold": [10, 20, 15, 30, 40],
        "unit_price": [100, 200, 75, 300, 400]
    })
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert result == 76.66666666666667

def test_calculate_quality_score_duplicate_none():
    report = {
        "missing_values_percentage": 30,
        "duplicate_percentage": None,
        "invalid_numeric_percentage": {
            "units_sold": 30,
            "unit_price": 30
        },
        "out_of_range_percentage": {
            "units_sold": 50,
            "unit_price": 50
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Atlantis", "Unknown"],
        "region": ["Berlin", "Paris", "London", "Atlantis", "Unknown"],
        "units_sold": [10, 20, 15, 30, 40],
        "unit_price": [100, 200, 75, 300, 400]
    })
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert result == 75

def test_calculate_quality_score_non_numeric_category_validity(monkeypatch):
    def fake_function(df, rules):
        return {"product": "invalid"}

    monkeypatch.setattr(
        "src.data_validator.calculate_category_validity",
        fake_function
    )
    report = {
        "missing_values_percentage": 30,
        "duplicate_percentage": 20,
        "invalid_numeric_percentage": {
            "units_sold": 30,
            "unit_price": 30
        },
        "out_of_range_percentage": {
            "units_sold": 50,
            "unit_price": 50
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Atlantis", "Unknown"],
        "region": ["Berlin", "Paris", "London", "Atlantis", "Unknown"],
        "units_sold": [10, 20, 15, 30, 40],
        "unit_price": [100, 200, 75, 300, 400]
    })
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert result == 67.14285714285714

def test_calculate_quality_score_none_score():
    report = {
        "missing_values_percentage": None,
        "duplicate_percentage": None,
        "invalid_numeric_percentage": {
            "units_sold": None,
            "unit_price": None
        },
        "out_of_range_percentage": {
            "units_sold": None,
            "unit_price": None
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": None
    }

    df = pd.DataFrame()
    rules = {
        "required_columns": [],
        "allowed_categories": {},
    }
    result = calculate_quality_score(report, df, rules)

    assert result is None

def test_calculate_quality_score_invalid_missing_percentage():
    report = {
        "missing_values_percentage": "invalid",
        "duplicate_percentage": 20,
        "invalid_numeric_percentage": {
            "units_sold": 30,
            "unit_price": 30
        },
        "out_of_range_percentage": {
            "units_sold": 50,
            "unit_price": 50
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Atlantis", "Unknown"],
        "region": ["Berlin", "Paris", "London", "Atlantis", "Unknown"],
        "units_sold": [10, 20, 15, 30, 40],
        "unit_price": [100, 200, 75, 300, 400]
    })
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert result == 65.71428571428571

def test_calculate_quality_score_invalid_duplicate_percentage():
    report = {
        "missing_values_percentage": 20,
        "duplicate_percentage": "invalid",
        "invalid_numeric_percentage": {
            "units_sold": 30,
            "unit_price": 30
        },
        "out_of_range_percentage": {
            "units_sold": 50,
            "unit_price": 50
        },
        "missing_columns": [],
        "incorrect_types": [],
        "type_validity": 100
    }
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Atlantis", "Unknown"],
        "region": ["Berlin", "Paris", "London", "Atlantis", "Unknown"],
        "units_sold": [10, 20, 15, 30, 40],
        "unit_price": [100, 200, 75, 300, 400]
    })
    rules = load_rules(RULES_PATH)
    result = calculate_quality_score(report, df, rules)

    assert result == 65.71428571428571

def test_generate_quality_report_perfect():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard"],
        "units_sold": [10, 20, 15],
        "unit_price": [100, 200, 75],
        "region": ["Berlin", "Paris", "London"]
    })
    columns = ["product", "region"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert isinstance(result, dict)

    assert result["missing_columns"] == []
    assert result["incorrect_types"] == []

    assert result["missing_values_count"] == 0
    assert result["duplicate_count"] == 0

    assert result["wrong_categories"]["product"].empty
    assert result["wrong_categories"]["region"].empty

    assert result["invalid_numeric_count"]["units_sold"] == 0
    assert result["invalid_numeric_count"]["unit_price"] == 0

    assert result["quality_score"] == 100.0

def test_generate_quality_report_with_errors():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Atlantis", "Keyboard"],
        "units_sold": [10, 20, 30, 40],
        "unit_price": [100, 200, 1200, 75],
        "region": ["Berlin", "Paris", "Atlantis", "London"]
    })
    columns = ["product", "region"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert isinstance(result, dict)

    assert result["missing_columns"] == []
    assert result["incorrect_types"] == []

    assert result["wrong_categories"]["product"].sum() == 1
    assert result["wrong_categories"]["region"].sum() == 1

    assert result["out_of_range_count"]["unit_price"] == 1

    assert result["invalid_numeric_count"]["units_sold"] == 0
    assert result["invalid_numeric_count"]["unit_price"] == 0

    assert result["out_of_range_percentage"]["unit_price"] == 25
    assert result["invalid_numeric_percentage"]["units_sold"] == 0

    assert result["quality_score"] < 100

def test_generate_quality_report_missing_columns():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard"],
        "region": ["Berlin", "Paris", "London"]
    })
    columns = ["product", "region"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert isinstance(result, dict)

    assert result["missing_columns"] == ["units_sold", "unit_price"]
    assert result["incorrect_types"] == []

    assert result["wrong_categories"]["product"].empty
    assert result["wrong_categories"]["region"].empty

    assert result["invalid_numeric_count"] == {}
    assert result["quality_score"] is not None

    assert result["quality_score"] < 100
    assert result["schema_validity"] == 50

def test_generate_quality_report_empty_df():
    df = pd.DataFrame({
        "product": pd.Series(dtype="str"),
        "units_sold": pd.Series(dtype="float64"),
        "unit_price": pd.Series(dtype="float64"),
        "region": pd.Series(dtype="str")
    })
    columns = ["product", "region"]
    rules = load_rules(RULES_PATH)

    result = generate_quality_report(df, columns, rules)
    assert isinstance(result, dict)

    assert result["missing_columns"] == []
    assert result["incorrect_types"] == []

    assert result["missing_values_count"] == 0
    assert result["duplicate_count"] == 0

    assert result["quality_score"] == 100.0

def test_generate_quality_report_invalid_numeric():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": [10, "unknown", 15, "invalid"],
        "unit_price": [100, 200, 75, 300],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = ["product", "region"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert isinstance(result, dict)

    assert result["invalid_numeric_count"]["units_sold"] == 2
    assert result["invalid_numeric_count"]["unit_price"] == 0

    assert result["invalid_numeric_percentage"]["units_sold"] == 50
    assert result["invalid_numeric_percentage"]["unit_price"] == 0

    assert result["quality_score"] < 100

    assert result["wrong_categories"]["product"].empty
    assert result["wrong_categories"]["region"].empty

def test_generate_quality_report_out_of_range():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": [10, 20, 1500, 40],
        "unit_price": [100, 1200, 75, -10],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = ["product", "region"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert isinstance(result, dict)

    assert result["invalid_numeric_count"]["units_sold"] == 0
    assert result["invalid_numeric_count"]["unit_price"] == 0

    assert result["out_of_range_count"]["units_sold"] == 1
    assert result["out_of_range_count"]["unit_price"] == 2

    assert result["out_of_range_percentage"]["units_sold"] == 25
    assert result["out_of_range_percentage"]["unit_price"] == 50

    assert result["quality_score"] < 100

def test_generate_quality_report_combined_errors():
    df = pd.DataFrame({
        "product": ["Laptop", "Atlantis", "Mouse", "Keyboard"],
        "units_sold": [10, "unknown", 1500, 20],
        "unit_price": [100, 1200, 200, -10],
        "region": ["Berlin", "Atlantis", "Paris", "London"]
    })
    columns = ["product", "region"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert isinstance(result, dict)

    assert result["missing_columns"] == []
    assert result["incorrect_types"] == []

    assert result["invalid_numeric_count"]["units_sold"] == 1
    assert result["invalid_numeric_count"]["unit_price"] == 0

    assert result["invalid_numeric_percentage"]["units_sold"] == 25
    assert result["invalid_numeric_percentage"]["unit_price"] == 0

    assert result["out_of_range_count"]["units_sold"] == 1
    assert result["out_of_range_count"]["unit_price"] == 2

    assert result["out_of_range_percentage"]["units_sold"] == 25
    assert result["out_of_range_percentage"]["unit_price"] == 50

    assert result["wrong_categories"]["product"].sum() == 1
    assert result["wrong_categories"]["region"].sum() == 1

    assert result["quality_score"] < 100

def test_generate_quality_report_incorrect_types():
    df = pd.DataFrame({
        "product": [100, 200, 300, 400],
        "units_sold": [10, 20, 30, 40],
        "unit_price": [100, 200, 300, 400],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["incorrect_types"] == [["product", "string"]]
    assert result["type_validity"] == 75
    assert result["quality_score"] < 100

def test_generate_quality_report_schema_and_type_errors():
    df = pd.DataFrame({
        "product": [100, 200, 300, 400],
        "unit_price": [100, 200, 300, 400],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["schema_validity"] < 100
    assert result["type_validity"] < 100

    assert result["quality_score"] < 100

def test_calculate_quality_score_no_required_columns():
    df = pd.DataFrame({
        "product": ["Laptop", "Monitor", "Mouse", "Keyboard"],
        "unit_price": [100, 200, 300, 400],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = []
    rules = {"required_columns":[], "required_columns_type":{}, "value_ranges": {}, 'allowed_categories':{}}
    result = generate_quality_report(df, columns, rules)

    assert result["schema_validity"] is None
    assert result["type_validity"] is None

def test_generate_quality_report_empty_dataframe():
    df = pd.DataFrame({
        "product": pd.Series(dtype="str"),
        "units_sold": pd.Series(dtype="float64"),
        "unit_price": pd.Series(dtype="float64"),
        "region": pd.Series(dtype="str")
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["schema_validity"] == 100
    assert result["type_validity"] == 100

def test_generate_quality_report_no_columns():
    df = pd.DataFrame()
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_columns"] == ['product', 'units_sold', 'unit_price', 'region']
    assert result["incorrect_types"] == []

    assert result["schema_validity"] == 0
    assert result["type_validity"] == 100

def test_generate_quality_report_extra_column():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [10, 20],
        "unit_price": [100, 200],
        "region": ["Berlin", "Paris"],
        "extra_column": ["A", "B"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_columns"] == []
    assert result["incorrect_types"] == []
    assert result["schema_validity"] == 100
    assert result["quality_score"] == 100

def test_generate_quality_report_duplicate_columns_input():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [10, 20],
        "unit_price": [100, 200],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price", "product"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_columns"] == []
    assert result["incorrect_types"] == []

    assert result["quality_score"] == 100

def test_generate_quality_report_unknown_column_input():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [10, 20],
        "unit_price": [100, 200],
        "region": ["Berlin", "Paris"],
        "extra_column": ["A", "B"]
    })
    columns = ["product", "region", "units_sold", "unit_price", "extra_column"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_columns"] == []
    assert result["incorrect_types"] == []

    assert result["quality_score"] == 100
def test_generate_quality_report_incorrect_column_name():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [10, 20],
        "unit_prices": [100, 200],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_columns"] == ["unit_price"]
    assert result["incorrect_types"] == []

def test_generate_quality_report_none_values():
    df = pd.DataFrame({
        "product": ["Laptop", None, "Mouse"],
        "units_sold": [10, 20, None],
        "unit_price": [100, None, 200],
        "region": ["Berlin", "Paris", None]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_values_count"] == 4
    assert result["missing_values_percentage"] == 33.33333333333333

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["quality_score"] == 90.47619047619048

def test_generate_quality_report_invalid_numeric_values():
    df = pd.DataFrame({
        "product": ["Laptop", None, "Mouse"],
        "units_sold": [10, "unknown", 30],
        "unit_price": [100, None, 200],
        "region": ["Berlin", "Paris", None]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_values_count"] == 3
    assert result["missing_values_percentage"] == 25

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 1}
    assert result["quality_score"] == 89.28571428571429

def test_generate_quality_report_out_of_range_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [10, 20],
        "unit_price": [2000, 200],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 1, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 50.0, 'units_sold': 0.0}

    assert result["quality_score"] == 96.42857142857143

def test_generate_quality_report_boundary_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [1000, 0],
        "unit_price": [1000, 0],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_negative_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [-1000, 0],
        "unit_price": [-1000, 0],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 1, 'units_sold': 1}
    assert result["out_of_range_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["quality_score"] == 92.85714285714286

def test_generate_quality_report_all_invalid_numeric():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["unknown", "unknown"],
        "unit_price": ["unknown", "unknown"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["invalid_numeric_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["quality_score"] == 78.57142857142857

def test_generate_quality_report_mixed_invalid_numeric():
    df = pd.DataFrame({
        "product": ["Laptop", "Monitor", "Mouse", "Keyboard"],
        "units_sold": [10,"unknown", 20, "unknown"],
        "unit_price": [100, "unknown", 300, "unknown"],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["invalid_numeric_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["quality_score"] == 92.85714285714286

def test_generate_quality_report_numeric_strings():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["5", "10"],
        "unit_price": ["100", "250"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_decimal_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["5.5", "10.5"],
        "unit_price": ["100", "250.0"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_infinite_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["-inf", "inf"],
        "unit_price": ["-inf", "inf"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_null_and_infinite_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["inf", None],
        "unit_price": ["-inf", None],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 1, 'units_sold': 1}
    assert result["out_of_range_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 89.28571428571429

def test_generate_quality_report_all_null_numeric():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [None, None],
        "unit_price": [None, None],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_zero_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [0, 0],
        "unit_price": [0, 0],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_very_large_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [10**15, 10**17],
        "unit_price": [10**19, 10**21],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_very_small_decimal_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [0.0001, 0.0002],
        "unit_price": [0.00002, 0.00001],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_numeric_boolean_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [True, 10],
        "unit_price": [False, 100],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 1, 'units_sold': 1}
    assert result["invalid_numeric_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["quality_score"] == 92.85714285714286

def test_generate_quality_report_numpy_boolean_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [np.bool_(True), 10],
        "unit_price": [np.bool_(False), 100],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 1, 'units_sold': 1}
    assert result["invalid_numeric_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["quality_score"] == 92.85714285714286

def test_generate_quality_report_empty_numeric_columns():
    df = pd.DataFrame({
        "product": pd.Series(dtype="str"),
        "units_sold": pd.Series(dtype="float64"),
        "unit_price": pd.Series(dtype="float64"),
        "region": pd.Series(dtype="str")
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': None, 'units_sold': None}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': None, 'units_sold': None}

    assert result["quality_score"] == 100
def test_generate_quality_report_empty_numeric_columns_with_rows():
    df = pd.DataFrame({
        "product": [None, None],
        "units_sold": [None, None],
        "unit_price": [None, None],
        "region": [None, None]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 53.57142857142857

def test_generate_quality_report_numeric_columns_with_only_strings():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["abc", "xyz"],
        "unit_price": ["hello", "world"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["invalid_numeric_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["quality_score"] == 78.57142857142857

def test_generate_quality_report_numeric_columns_with_whitespace():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [" 10 ", " 20 "],
        "unit_price": [" 200 ", " 100 "],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_numeric_columns_with_signs():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["+10", "+20"],
        "unit_price": ["+200", "+100"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_numeric_columns_with_negative_signs():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["-10", "-20"],
        "unit_price": ["-200", "-100"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_numeric_columns_with_mixed_signs():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": ["-10", -20, 20, 0],
        "unit_price": ["-200", -100, 300, 0],
        "region": ["Berlin", "Paris", "Berlin", "London"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 92.85714285714286

def test_generate_quality_report_negative_decimal_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [-20.25, -20.8],
        "unit_price": [-200.123, -100.1234],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_mixed_positive_negative_decimals():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": ["-10.3", -20.12, 20.3, 0.234],
        "unit_price": ["-200.4", -100.12, 300.2, 0.4],
        "region": ["Berlin", "Paris", "Berlin", "London"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 92.85714285714286

def test_generate_quality_report_negative_zero_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["0.0", -0.0],
        "unit_price": [-0.0, "0.0"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100

def test_generate_quality_report_positive_signed_decimal_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["+20.25", "+20.8"],
        "unit_price": ["+200.123", "+100.1234"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_high_precision_decimals():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [20.123456789, 20.123456789123],
        "unit_price": [999.99999999, 100.1234],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_exact_max_boundary():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [1000, "1000"],
        "unit_price": ["1000", 1000],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_slightly_above_max_boundary():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [1000.0001, "1000.0001"],
        "unit_price": ["1000.0001", 1000.0001],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_slightly_below_max_boundary():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["999.99999", 999.9999],
        "unit_price": [999.9999, "999.99999"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_slightly_below_min_boundary():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["-0.00001", -0.0001],
        "unit_price": [-0.0001, "-0.00001"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_slightly_above_min_boundary():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["0.00001", 0.0001],
        "unit_price": [0.0001, "0.00001"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_tiny_decimal_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["0.00000000001", 0.000000000001],
        "unit_price": [0.000000000001, "0.00000000001"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_tiny_negative_decimal_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["-0.00000000001", -0.000000000001],
        "unit_price": [-0.000000000001, "-0.00000000001"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571

def test_generate_quality_report_leading_zero_decimals():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["00010.50", "000.75"],
        "unit_price": ["000200.25", "000100.00"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_trailing_zero_decimals():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["0.000", "10.5000"],
        "unit_price": ["200.000", "100.000"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_scientific_notation():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["1e2", "2.5e2"],
        "unit_price": ["1e3", "1e-2"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0

def test_generate_quality_report_mixed_scientific_notation():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["5e-2", "9.9e+2"],
        "unit_price": ["1e+2", "1e-5"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100.0


def test_generate_quality_report_scientific_notation_out_of_range():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["1.1e3", "-1e-3"],
        "unit_price": ["1.5e3", "-2e-2"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["out_of_range_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 85.71428571428571


def test_generate_quality_report_malformed_numeric_strings():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["1.2.3", "10abc"],
        "unit_price": ["200..5", "abc100"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["invalid_numeric_count"] == {'unit_price': 2, 'units_sold': 2}
    assert result["invalid_numeric_percentage"] == {'unit_price': 100.0, 'units_sold': 100.0}

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 78.57142857142857


def test_generate_quality_report_empty_strings():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["", "10"],
        "unit_price": ["200", ""],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["invalid_numeric_count"] == {'unit_price': 1, 'units_sold': 1}
    assert result["invalid_numeric_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 92.85714285714286


def test_generate_quality_report_whitespace_and_tabs():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": [" 10 ", "\t20\t"],
        "unit_price": [" 200 ", "\t100\t"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 100


def test_generate_quality_report_mixed_null_empty_invalid():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": [None, "", "unknown", "20"],
        "unit_price": ["100", None, "invalid", "200"],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_values_count"] == 2

    assert result["invalid_numeric_count"] == {'unit_price': 1, 'units_sold': 2}
    assert result["invalid_numeric_percentage"] == {'unit_price':  25.0, 'units_sold': 50.0}

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 92.85714285714286


def test_generate_quality_report_thousands_separators():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse"],
        "units_sold": ["1,000", "500"],
        "unit_price": ["1,000", "250"],
        "region": ["Berlin", "Paris"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["invalid_numeric_count"] == {'unit_price': 1, 'units_sold': 1}
    assert result["invalid_numeric_percentage"] == {'unit_price': 50.0, 'units_sold': 50.0}

    assert result["out_of_range_count"] == {'unit_price': 0, 'units_sold': 0}
    assert result["out_of_range_percentage"] == {'unit_price': 0.0, 'units_sold': 0.0}

    assert result["quality_score"] == 92.85714285714286


def test_generate_quality_report_comprehensive_edge_cases():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": ["1e2", "-0.5", "unknown", "1000.0001"],
        "unit_price": ["200.50", None, "1.5e3", "250"],
        "region": ["Berlin", "Paris", "London", "Berlin"]
    })
    columns = ["product", "region", "units_sold", "unit_price"]
    rules = load_rules(RULES_PATH)
    result = generate_quality_report(df, columns, rules)

    assert result["missing_values_count"] == 1

    assert result["invalid_numeric_count"] == {'unit_price': 0, 'units_sold': 1}
    assert result["invalid_numeric_percentage"] == {'unit_price': 0.0, 'units_sold': 25.0}

    assert result["out_of_range_count"] == {'unit_price': 1, 'units_sold': 2}
    assert result["out_of_range_percentage"] == {'unit_price': 25.0, 'units_sold': 50.0}

    assert result["quality_score"] == 91.96428571428571

def test_generate_quality_report_none_quality_score(monkeypatch):
    def fake_calculate_quality_score(report, df, rules):
        return None

    monkeypatch.setattr(
        "src.data_validator.calculate_quality_score",
        fake_calculate_quality_score
    )

    df = pd.DataFrame({
        "product": ["Laptop"]
    })

    rules = {
        "value_ranges": {},
        "required_columns": [],
        "required_columns_type": {},
        "allowed_categories": {}
    }

    result = generate_quality_report(df, ["product"], rules)

    assert result["quality_score"] is None

def test_generate_quality_report_negative_quality_score(monkeypatch):
    def fake_calculate_quality_score_negative(report, df, rules):
        return -10

    monkeypatch.setattr(
        "src.data_validator.calculate_quality_score",
        fake_calculate_quality_score_negative
    )

    df = pd.DataFrame({
        "product": ["Laptop"]
    })

    rules = {
        "value_ranges": {},
        "required_columns": [],
        "required_columns_type": {},
        "allowed_categories": {}
    }

    result = generate_quality_report(df, ["product"], rules)

    assert result["quality_score"] == 0

def test_generate_quality_report_overflow_quality_score(monkeypatch):
    def fake_calculate_quality_score_overflow(report, df, rules):
        return 130

    monkeypatch.setattr(
        "src.data_validator.calculate_quality_score",
        fake_calculate_quality_score_overflow
    )

    df = pd.DataFrame({
        "product": ["Laptop"]
    })

    rules = {
        "value_ranges": {},
        "required_columns": [],
        "required_columns_type": {},
        "allowed_categories": {}
    }

    result = generate_quality_report(df, ["product"], rules)

    assert result["quality_score"] == 100