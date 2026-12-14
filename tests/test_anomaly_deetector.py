import pandas as pd
import numpy as np
from src.anomaly_detector import detect_anomalies
import pytest

def test_detect_anomalies():
    df = pd.DataFrame({
    "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
    "units_sold": [10, 20, 15, 8, 12, 18],
    "unit_price": [1000, 25, 75, 300, 950, 20],
    "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    result = detect_anomalies(df, None, None, "auto", 100, 42)

    assert isinstance(result, pd.DataFrame)
    assert "is_anomaly" in result.columns
    assert len(result) == len(df)
    assert result["is_anomaly"].dtype == bool

def test_detect_anomalies_auto_features_with_exclusions():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    result = detect_anomalies(
    df,
    features=None,
    exclude_features=["units_sold"],
    random_state=42
    )

    assert isinstance(result, pd.DataFrame)
    assert len(result) == len(df)
    assert "is_anomaly" in result.columns

def test_detect_anomalies_manual_features():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    result = detect_anomalies(
        df,
        features=["unit_price"],
        random_state=42
    )

    assert isinstance(result, pd.DataFrame)
    assert len(result) == len(df)
    assert "is_anomaly" in result.columns

def test_detect_anomalies_feature_not_found():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    with pytest.raises(ValueError):
        detect_anomalies(df,
                         features=["unit_price", "unknown_column"],
                         random_state=42
                         )

def test_detect_anomalies_excluded_feature_not_found():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    with pytest.raises(ValueError):
        detect_anomalies(df,
                         features=None,
                         exclude_features=["unknown_column"],
                         random_state=42
                         )

def test_detect_anomalies_non_numeric_feature():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    with pytest.raises(ValueError):
        detect_anomalies(df,
                         features=["product"],
                         random_state=42
                         )

def test_detect_anomalies_feature_excluded_conflict():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })


    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=["unit_price"],
                        exclude_features = ["unit_price"],
                        random_state=42
                        )

def test_detect_anomalies_invalid_features_type():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    with pytest.raises(ValueError):
        detect_anomalies(df,
                         features="product",
                         random_state=42
                         )
def test_detect_anomalies_no_features_available():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        exclude_features = ["units_sold", "unit_price"],
                        random_state=42
                        )

def test_detect_anomalies_empty_dataframe():
    df = pd.DataFrame()
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        random_state=42
                        )

def test_detect_anomalies_invalid_input_type():
    data = [10, 20, 30, 40]
    with pytest.raises(ValueError):
        detect_anomalies(data,
                         features=None,
                         random_state=42
                         )

def test_detect_anomalies_no_numeric_columns():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard"],
        "region": ["Berlin", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                     features=None,
                     random_state=42
                     )

def test_detect_anomalies_nan_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, np.nan],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        random_state=42
                        )

def test_detect_anomalies_infinite_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, np.inf],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        random_state=42
                        )

def test_detect_anomalies_invalid_n_estimators():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        n_estimators=0,
                        random_state=42
                        )

def test_detect_anomalies_negative_n_estimators():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        n_estimators=-10,
                        random_state=42
                        )

def test_detect_anomalies_float_n_estimators():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        n_estimators=10.5,
                        random_state=42
                        )

def test_detect_anomalies_bool_n_estimators():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        n_estimators=True,
                        random_state=42
                        )

def test_detect_anomalies_invalid_contamination():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        contamination="invalid",
                        random_state=42
                        )

def test_detect_anomalies_zero_contamination():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        contamination=0,
                        random_state=42
                        )

def test_detect_anomalies_contamination_above_limit():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        contamination=0.6,
                        random_state=42
                        )

def test_detect_anomalies_bool_contamination():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        contamination=True,
                        random_state=42
                        )

def test_detect_anomalies_invalid_random_state():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        random_state=3.14
                        )

def test_detect_anomalies_bool_random_state():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    with pytest.raises(ValueError):
        detect_anomalies(df,
                        features=None,
                        random_state=True
                        )

def test_detect_anomalies_preserves_original_dataframe():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    original_df = df.copy(deep=True)

    detect_anomalies(df, random_state=42)

    pd.testing.assert_frame_equal(df, original_df)

def test_detect_anomalies_preserves_original_columns():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    result = detect_anomalies(df, random_state=42)

    assert list(result.columns) == list(df.columns) + ["is_anomaly"]
    assert len(result) == len(df)

def test_detect_anomalies_flag_values():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })
    result = detect_anomalies(df, random_state=42)

    assert result["is_anomaly"].dtype == bool
    assert result["is_anomaly"].isin([True, False]).all()

def test_detect_anomalies_auto_features_without_exclusions():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    result = detect_anomalies(
        df,
        features=None,
        exclude_features=None,
        random_state=42
    )

    assert isinstance(result, pd.DataFrame)
    assert "is_anomaly" in result.columns
    assert len(result) == len(df)

def test_detect_anomalies_manual_features_without_exclusions():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    result = detect_anomalies(
        df,
        features=["unit_price"],
        exclude_features=[],
        random_state=42
    )

    assert isinstance(result, pd.DataFrame)
    assert "is_anomaly" in result.columns
    assert len(result) == len(df)

def test_detect_anomalies_valid_numeric_contamination():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    result = detect_anomalies(
        df,
        features=["unit_price"],
        contamination=0.2,
        random_state=42
    )

    assert isinstance(result, pd.DataFrame)
    assert result["is_anomaly"].dtype == bool

def test_detect_anomalies_random_state_none():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor", "Laptop", "Mouse"],
        "units_sold": [10, 20, 15, 8, 12, 18],
        "unit_price": [1000, 25, 75, 300, 950, 20],
        "region": ["Berlin", "Paris", "Berlin", "London", "Paris", "London"]
    })

    result = detect_anomalies(
        df,
        features=["unit_price"],
        random_state=None
    )

    assert isinstance(result, pd.DataFrame)
    assert len(result) == len(df)

def test_detect_anomalies_invalid_features_type():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard"],
        "units_sold": [10, 20, 15],
        "unit_price": [1000, 25, 75],
        "region": ["Berlin", "Paris", "London"]
    })

    with pytest.raises(ValueError, match="features must be a list"):
        detect_anomalies(df, features="unit_price")

def test_detect_anomalies_auto_features_exclude_non_numeric():
        df = pd.DataFrame({
            "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
            "units_sold": [10, 20, 15, 8],
            "unit_price": [1000, 25, 75, 300]
        })

        result = detect_anomalies(
            df,
            exclude_features=["product"]
        )

        assert isinstance(result, pd.DataFrame)
        assert len(result) == len(df)

def test_detect_anomalies_manual_features_exclude_different_feature():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": [10, 20, 15, 8],
        "unit_price": [1000, 25, 75, 300]
    })

    result = detect_anomalies(
        df,
        features=["unit_price"],
        exclude_features=["units_sold"]
    )

    assert isinstance(result, pd.DataFrame)
    assert len(result) == len(df)

def test_detect_anomalies_auto_features_exclude_multiple():
    df = pd.DataFrame({
        "product": ["Laptop", "Mouse", "Keyboard", "Monitor"],
        "units_sold": [10, 20, 15, 8],
        "unit_price": [1000, 25, 75, 300]
    })

    result = detect_anomalies(
        df,
        exclude_features=["units_sold", "product"]
    )

    assert isinstance(result, pd.DataFrame)
    assert len(result) == len(df)
    assert "is_anomaly" in result.columns

def test_detect_anomalies_manual_features_exclude_same_feature():
    df = pd.DataFrame({
        "units_sold": [10, 20, 15],
        "unit_price": [1000, 25, 75]
    })

    with pytest.raises(ValueError, match="cannot be both included and excluded"):
        detect_anomalies(
            df,
            features=["unit_price"],
            exclude_features=["unit_price"]
        )
