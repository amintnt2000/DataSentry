# DataSentry

**A Python-based Data Quality & Anomaly Detection Toolkit**

DataSentry is a modular Python project designed to analyze, validate, clean, and monitor datasets. It combines rule-based data quality checks with Machine Learning-based anomaly detection to help identify data issues and improve dataset reliability.

The project is built with Python, Pandas, NumPy, Scikit-learn, and Pytest.

## Features

- **Data Loading:** Load CSV datasets with input validation and error handling.
- **Data Analysis:** Analyze missing values, duplicate records, unique values, and data types.
- **Data Cleaning:** Handle missing values, remove duplicates, detect invalid numeric values, and normalize categories.
- **Data Validation:** Validate datasets against configurable rules and schemas.
- **Quality Scoring:** Generate comprehensive data quality reports with quality scores.
- **Anomaly Detection:** Detect unusual records using the Isolation Forest algorithm.
- **Configurable Detection:** Select numerical features, exclude specific columns, and configure model parameters.
- **Integrated Pipeline:** Run data loading, analysis, cleaning, validation, and anomaly detection through a unified workflow.

## Project Screenshots

### Data Quality Report

![Data Quality Report](assets/quality-report.png)

### Test Coverage

![Test Coverage](assets/test-coverage.png)

### Quality History Visualization

This chart visualizes the historical data quality scores
recorded by DataSentry across pipeline executions.

![Quality History](assets/quality-history.png)

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Scikit-learn | Machine Learning and anomaly detection |
| Isolation Forest | Unsupervised anomaly detection |
| Pytest | Automated testing |
| Pytest-Cov | Test coverage measurement |

## Project Structure

```text
DataSentry/
│
├── config/
│   └── data_rules.json
│
├── data/
│
├── notebooks/
│
├── src/
│   ├── data_loader.py
│   ├── data_analyzer.py
│   ├── data_cleaner.py
│   ├── data_validator.py
│   ├── anomaly_detector.py
│   └── quality_pipeline.py
│
├── tests/
│   ├── test_data_loader.py
│   ├── test_data_analyzer.py
│   ├── test_data_validator.py
│   ├── test_anomaly_detector.py
│   └── test_quality_pipeline.py
│
├── assets/
│
├── README.md
└── requirements.txt
```

## Anomaly Detection

DataSentry uses **Isolation Forest**, an unsupervised Machine Learning algorithm, to identify unusual observations in numerical data.

The detector:

- Automatically selects numerical features or accepts manually selected features.
- Supports excluding specific features.
- Allows configuration of contamination, estimators, and random state.
- Returns the original dataset with an additional `is_anomaly` boolean column.

Anomaly detection identifies potentially unusual records without automatically deleting or modifying them. This allows users to review the results and make their own decisions.

## Quality Pipeline

The integrated pipeline combines the project's main components into one workflow:

1. Load the dataset.
2. Generate an initial quality report.
3. Clean and normalize the data.
4. Optionally detect anomalies.
5. Generate a final quality report.
6. Return the cleaned dataset and cleaning summary.

Anomaly detection can be enabled or disabled depending on the user's requirements.

## Testing

DataSentry uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

Generate a test coverage report:

```bash
python -m pytest --cov=src --cov-report=term-missing
```

### Test Coverage

**100% statement coverage**

- Total statements: 407
- Covered statements: 407
- Missed statements: 0

## Installation

Clone the repository:

```bash
git clone https://github.com/amintnt2000/DataSentry.git
```

Navigate to the project directory:

```bash
cd DataSentry
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Project Goals

DataSentry was developed as a hands-on Python project to explore:

- Modular software development.
- Data quality engineering.
- Data validation and preprocessing.
- Unsupervised Machine Learning.
- Automated testing and code coverage.
- Building reusable data processing pipelines.

## Author

**Amin**

GitHub: [@amintnt2000](https://github.com/amintnt2000)

---

*DataSentry — Making Data Quality Measurable.*