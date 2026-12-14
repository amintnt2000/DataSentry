import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

def detect_anomalies(data_frame, features=None, exclude_features=None,contamination="auto",n_estimators=100, random_state=None):
    if not isinstance(data_frame, pd.DataFrame):
        raise ValueError("Input must be a pandas DataFrame.")
    if data_frame.empty:
        raise ValueError("Dataframe is empty.")
    columns = list(data_frame.select_dtypes(include=np.number).columns)
    auto_features = features is None
    if features is None:
        if columns:
            features = columns
        else:
            raise ValueError("The Dataframe does not have a numeric column.")
    if not isinstance(features, list):
        raise ValueError("features must be a list.")
    for feature in features:
        if feature not in data_frame.columns:
            raise ValueError(f"This column:{feature} does not exist in the Dataframe")
    if exclude_features is None:
        exclude_features = []
    for feature in exclude_features:
        if feature not in data_frame.columns:
            raise ValueError( f"Excluded feature '{feature}' does not exist in the DataFrame.")
    features_copy = features.copy()
    print(auto_features, exclude_features)
    if auto_features is True:
        for feature in exclude_features:
            if feature in features_copy:
                features_copy.remove(feature)
    elif auto_features is False:
        for feature in exclude_features:
            if feature in features:
                raise ValueError(f"Feature '{feature}' cannot be both included and excluded.")
    if len(features_copy) == 0:
        raise ValueError("No features available for anomaly detection.")
    for feature in features_copy:
        if not pd.api.types.is_numeric_dtype(data_frame[feature].dtype):
            raise ValueError(f"Feature '{feature}' must contain numeric values.")
    nan_feature = []
    if data_frame[features_copy].isna().any().any():
        for feature, has_nan in data_frame[features_copy].isna().any().items():
            if has_nan:
                nan_feature.append(feature)
    if nan_feature:
        raise ValueError(f"Selected features contain missing values (NaN): {nan_feature}")
    infinite_status = (~np.isfinite(data_frame[features_copy])).any()
    infinite_columns = []
    if infinite_status.any():
        for column, inf in infinite_status.items():
            if inf:
                infinite_columns.append(column)
    if infinite_columns:
        raise ValueError(f"Selected features contain infinite values (inf or -inf): {infinite_columns}")
    if isinstance(n_estimators, bool):
        raise ValueError("n_estimators must be a positive integer.")
    if not isinstance(n_estimators, (int, np.integer)):
        raise ValueError("n_estimators must be a positive integer.")
    if n_estimators < 1:
        raise ValueError("n_estimators must be a positive integer.")
    if isinstance(contamination, str):
        if contamination != "auto":
            raise ValueError("contamination must be 'auto' or a number in the range (0, 0.5].")
    elif isinstance(contamination, (int, float, np.integer, np.floating)) and not isinstance(contamination, (bool, np.bool_)):
        if contamination <= 0 or contamination > 0.5:
            raise ValueError("contamination must be 'auto' or a number in the range (0, 0.5].")
    else:
        raise ValueError("contamination must be 'auto' or a number in the range (0, 0.5].")
    if random_state is not None:
        if isinstance(random_state, (bool, np.bool_)):
            raise ValueError("random_state must be an integer or None.")
        if not isinstance(random_state, (int, np.integer)):
            raise ValueError("random_state must be an integer or None.")

    model = IsolationForest(
        n_estimators=n_estimators,
        contamination=contamination,
        random_state=random_state
    )
    predictions = model.fit_predict(data_frame[features_copy])
    anomaly_flags = np.array(predictions) == -1
    result = data_frame.copy()
    result["is_anomaly"] = anomaly_flags

    return result


