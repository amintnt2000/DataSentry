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