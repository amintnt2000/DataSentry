def detect_column_roles(df):
    role_keywords = {
        "ID": ["id", "customer_id", "user_id", "record_id"],
        "Category": ["product", "category", "type"],
        "Price": ["price", "cost", "amount", "revenue"],
        "Quantity": ["quantity", "qty", "units", "count"],
        "Location": ["region", "country", "city", "location"],
        "Date": ["date", "timestamp", "datetime"]
    }

    detected_roles = {}

    for column in df.columns:
        normalized_column = str(column).strip().lower()

        detected_role = "Ignore"

        for role, keywords in role_keywords.items():
            if normalized_column in keywords:
                detected_role = role
                break

        if detected_role == "Ignore":
            column_parts = normalized_column.split("_")

            for role, keywords in role_keywords.items():
                if any(part in keywords for part in column_parts):
                    detected_role = role
                    break

        detected_roles[column] = detected_role

    return detected_roles

def validate_column_mapping(column_mapping):
    roles = [
        "ID", "Category", "Price",
        "Quantity", "Location", "Date", "Ignore"
    ]
    new_set = set(roles)
    if not column_mapping:
        raise ValueError()
    for val in column_mapping.values():
        if val not in new_set:
            raise ValueError()
    repeat_set = set()
    counter = 0
    for key, val in column_mapping.items():
        if val != "ID" and val != "Ignore":
            repeat_set.add(val)
            counter += 1
    if len(repeat_set) != counter:
        raise ValueError()
    ignore_counter = 0
    for val in column_mapping.values():
        if val != "Ignore":
            ignore_counter += 1
    if ignore_counter == 0:
        raise ValueError()
    return True

def apply_column_mapping(df, column_mapping):
    role_to_column = {
        "Category": "product",
        "Price": "unit_price",
        "Quantity": "units_sold",
        "Location": "region"
    }

    df_c = df.copy()
    rename_mapping = {}

    for key, val in column_mapping.items():
        if val in role_to_column:
            rename_mapping[key] = role_to_column[val]

    df_c = df_c.rename(columns=rename_mapping)

    ignore_columns = [
        key for key, val in column_mapping.items()
        if val == "Ignore"
    ]

    df_c = df_c.drop(columns=ignore_columns)

    return df_c