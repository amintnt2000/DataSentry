import pandas as pd
import numpy as np

def detect_anomalies(data_frame, features=None):
    if not isinstance(data_frame, pd.DataFrame):
        raise ValueError("Data is nt a Dataframe.")
    if data_frame.empty:
        raise ValueError("Dataframe is empty.")
    columns = list(data_frame.select_dtypes(include=np.number).columns)
    if features is None:
        if columns:
            features = columns
        else:
            raise ValueError("The Dataframe dose not have a numeric column.")
    for feature in features:
        if feature not in list(data_frame.columns):
            raise ValueError(f"This column:{feature} does not exist in the Dataframe")
        else:
            if not np.issubdtype(data_frame[feature].dtype, np.number):
                raise ValueError(f"Column '{feature}' is not numeric.")
    missing_status = data_frame[features].isna().any()
    missing_columns = []
    if missing_status.any():
        for column, has_missing in missing_status.items():
            if has_missing:
                missing_columns.append(column)
        raise ValueError(f"Selected features contain missing values (NaN): {missing_columns}")
    inf_stat = (~np.isfinite(data_frame[features])).any()
    invalid_columns = []
    if inf_stat.any():
        for column, inf in inf_stat.items():
            if inf:
                invalid_columns.append(column)
        raise ValueError(f"Selected features contain infinite values (inf or -inf): {invalid_columns}")
