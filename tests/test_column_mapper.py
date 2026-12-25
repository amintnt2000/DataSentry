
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
