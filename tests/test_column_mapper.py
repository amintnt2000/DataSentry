
import pytest

from src.column_mapper import validate_column_mapping


def test_valid_column_mapping():
    mapping = {
        "customer_id": "ID",
        "product_name": "Category",
        "unit_price": "Price",
        "quantity": "Quantity",
        "region": "Location",
        "created_at": "Date"
    }

    assert validate_column_mapping(mapping) is True


def test_empty_column_mapping():
    with pytest.raises(ValueError):
        validate_column_mapping({})


def test_invalid_role():
    mapping = {
        "product": "Product"
    }

    with pytest.raises(ValueError):
        validate_column_mapping(mapping)


def test_all_roles_are_ignore():
    mapping = {
        "column1": "Ignore",
        "column2": "Ignore"
    }

    with pytest.raises(ValueError):
        validate_column_mapping(mapping)


def test_duplicate_category():
    mapping = {
        "product": "Category",
        "type": "Category"
    }

    with pytest.raises(ValueError):
        validate_column_mapping(mapping)


def test_duplicate_price():
    mapping = {
        "price": "Price",
        "cost": "Price"
    }

    with pytest.raises(ValueError):
        validate_column_mapping(mapping)


def test_duplicate_quantity():
    mapping = {
        "quantity": "Quantity",
        "count": "Quantity"
    }

    with pytest.raises(ValueError):
        validate_column_mapping(mapping)


def test_duplicate_location():
    mapping = {
        "country": "Location",
        "city": "Location"
    }

    with pytest.raises(ValueError):
        validate_column_mapping(mapping)


def test_duplicate_date():
    mapping = {
        "created_at": "Date",
        "updated_at": "Date"
    }

    with pytest.raises(ValueError):
        validate_column_mapping(mapping)


def test_duplicate_id_is_allowed():
    mapping = {
        "customer_id": "ID",
        "order_id": "ID",
        "product": "Category"
    }

    assert validate_column_mapping(mapping) is True


def test_duplicate_ignore_is_allowed():
    mapping = {
        "random1": "Ignore",
        "random2": "Ignore",
        "product": "Category"
    }

    assert validate_column_mapping(mapping) is True


def test_only_id_is_valid():
    mapping = {
        "customer_id": "ID"
    }

    assert validate_column_mapping(mapping) is True

import pandas as pd
from src.column_mapper import apply_column_mapping


def test_apply_column_mapping_renames_category():
    df = pd.DataFrame({
        "product_name": ["Laptop", "Mouse"],
        "other_column": [10, 20]
    })

    column_mapping = {
        "product_name": "Category",
        "other_column": "Ignore"
    }

    result = apply_column_mapping(df, column_mapping)

    assert "product" in result.columns
    assert "product_name" not in result.columns
    assert result["product"].tolist() == ["Laptop", "Mouse"]
    assert "other_column" not in result.columns

def test_apply_column_mapping_does_not_modify_original_df():
    df = pd.DataFrame({
        "product_name": ["Laptop", "Mouse"],
        "other_column": [10, 20]
    })

    original_df = df.copy()

    column_mapping = {
        "product_name": "Category",
        "other_column": "Ignore"
    }

    apply_column_mapping(df, column_mapping)

    pd.testing.assert_frame_equal(df, original_df)


def test_apply_column_mapping_renames_multiple_columns():
    df = pd.DataFrame({
        "product_name": ["Laptop", "Mouse"],
        "unit_price":[100, 20],
        "units_sold":[2, 10],
        "region":["london", "munich"],
        "other_column": [10, 20]
    })

    original_df = df.copy()

    column_mapping = {
        "product_name": "Category",
        "unit_price": "Price",
        "units_sold":"Quantity",
        "region":"Location",
        "other_column": "Ignore"
    }

    result = apply_column_mapping(df, column_mapping)

    assert "product" in result.columns
    assert "unit_price" in result.columns
    assert "units_sold" in result.columns
    assert "region" in result.columns

    assert "product_name" not in result.columns
    assert "other_column" not in result.columns

    assert list(result.columns) == [
        "product", "unit_price", "units_sold", "region"
    ]