# DataSentry

**A Python-based Data Quality Analysis, Cleaning, and Validation Tool.**

DataSentry is a Python project designed to analyze datasets, identify data quality issues, clean inconsistent data, and generate detailed quality reports.

The project focuses on building a reliable and modular data quality pipeline using Python, Pandas, and NumPy.

## Features

- **Data Loading**
  - Load CSV datasets.
  - Handle missing files, empty datasets, and invalid CSV formats.
  - Validate file extensions.

- **Data Analysis**
  - Detect missing values.
  - Identify duplicate records.
  - Analyze unique values.
  - Inspect column data types.

- **Data Cleaning**
  - Remove duplicate rows.
  - Handle missing values using product-based median imputation.
  - Detect and handle invalid numeric values.
  - Normalize categorical values.
  - Identify invalid categories.

- **Data Validation**
  - Validate required columns.
  - Check expected data types.
  - Validate numeric ranges.
  - Detect invalid categories.
  - Calculate data quality metrics.

- **Quality Scoring**
  - Evaluate completeness.
  - Measure uniqueness.
  - Evaluate numeric and categorical validity.
  - Measure range validity.
  - Validate schema and data types.
  - Generate an overall quality score between 0 and 100.

- **Quality Pipeline**
  - Run data analysis, cleaning, and validation in an integrated workflow.
  - Compare initial and final data quality.
  - Generate cleaning and quality summaries.

## Screenshots

### Quality Report

DataSentry compares data quality before and after the cleaning process.

![DataSentry Quality Report](assets/quality-report.png)

### Test Coverage

All source modules currently achieve 100% test coverage.

![DataSentry Test Coverage](assets/test-coverage.png)

**Test Results:**
- 121 Tests Passed
- 312 Statements
- 0 Missing Statements
- 100% Overall Coverage

## Tech Stack

- Python
- Pandas
- NumPy
- Scikit-learn
- Pytest
- Git & GitHub

## Project Structure

```text
DataSentry/
│
├── config/
│   └── data_rules.json
│
├── data/
│   ├── sample.csv
│   ├── dirty_sample.csv
│   └── ...
│
├── notebooks/
│   ├── 01_data_loading.ipynb
│   ├── 02_data_quality.ipynb
│   └── 03_quality_pipeline.ipynb
│
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── data_analyzer.py
│   ├── data_cleaner.py
│   ├── data_validator.py
│   └── quality_pipeline.py
│
├── tests/
│   ├── test_data_loader.py
│   ├── test_data_analyzer.py
│   ├── test_data_cleaner.py
│   ├── test_data_validator.py
│   └── test_quality_pipeline.py
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/amintnt2000/DataSentry.git
```

2. Navigate to the project directory:

```bash
cd DataSentry
```

3. Create a virtual environment:

```bash
python -m venv .venv
```

4. Activate the virtual environment:

**Windows:**

```powershell
.venv\Scripts\activate
```

5. Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

DataSentry uses a JSON configuration file:

`config/data_rules.json`

This file defines:

- Allowed categorical values.
- Numeric value ranges.
- Required dataset columns.
- Expected column data types.

This makes validation rules configurable without changing the core Python modules.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

Generate a test coverage report:

```bash
python -m pytest --cov=src --cov-report=term-missing
```

### Test Coverage

**100% Code Coverage**

- Total Statements: 312
- Missing Statements: 0
- Overall Coverage: 100%

All source modules currently achieve 100% test coverage.

## Future Improvements

Planned features include:

- Anomaly detection using Scikit-learn.
- Interactive dashboard using Streamlit.
- Data visualization using Plotly.
- SQLite database integration for quality history.
- Exportable quality reports.
- Support for additional data formats.

## Project Goals

DataSentry is a portfolio project focused on practical Python development, data quality engineering, modular software design, and automated testing.

## Author

**Amin**

GitHub: [@amintnt2000](https://github.com/amintnt2000)

---

*DataSentry — Making Data Quality Visible.*