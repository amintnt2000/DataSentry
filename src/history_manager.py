import sqlite3
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "datasentry.db"

def create_connection(db_path=DB_PATH):
    connection = sqlite3.connect(db_path)
    return connection

def create_cursor(connection):
    cursor = connection.cursor()
    return cursor

def create_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quality_history(
        run_id 	INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        quality_score REAL,
        total_rows 	INTEGER,
        anomalies_detected INTEGER,
        missing_values INTEGER,
        duplicates INTEGER)""")

def initialize_database(db_path=DB_PATH):
    connection = create_connection(db_path)
    cursor = create_cursor(connection)
    create_table(cursor)
    connection.commit()
    connection.close()

def save_quality_history(
    connection,
    cursor,
    timestamp,
    quality_score,
    total_rows,
    anomalies_detected,
    missing_values,
    duplicates
    ):

    cursor.execute(
        """
    INSERT INTO quality_history(
    timestamp,
    quality_score,
    total_rows,
    anomalies_detected,
    missing_values,
    duplicates)
    VALUES(?, ?, ?, ?, ?, ?)""",
        (timestamp,
    quality_score,
    total_rows,
    anomalies_detected,
    missing_values,
    duplicates)
    )

    connection.commit()

def get_quality_history(connection):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM quality_history
    """)

    records = cursor.fetchall()
    return records

def get_latest_quality_runs(connection):
    cursor = connection.cursor()
    result = cursor.execute("""SELECT * FROM quality_history
    ORDER BY run_id DESC
    LIMIT 2;""").fetchall()

    return result

def compare_quality_runs(connection):
    records = get_latest_quality_runs(connection)

    result = {}
    if len(records) < 2:
        return None
    else:
        if records[0][2] is not None and records[1][2] is not None:
            result["quality_score"] = records[0][2] - records[1][2]
        else:
            result["quality_score"] = None
        if records[0][3] is not None and records[1][3] is not None:
            result["total_rows"] = records[0][3] - records[1][3]
        else:
            result["total_rows"] = None
        if records[0][4] is not None and records[1][4] is not None:
            result["anomalies"] = records[0][4] - records[1][4]
        else:
            result["anomalies"] = None
        if records[0][5] is not None and records[1][5] is not None:
            result["missing_values"] = records[0][5] - records[1][5]
        else:
            result["missing_values"] = None
        if records[0][6] is not None and records[1][6] is not None:
            result["duplicates"] = records[0][6] - records[1][6]
        else:
            result["duplicates"] = None

        return result

def export_quality_history(connection, path):
    cursor = connection.cursor()
    df = pd.DataFrame(cursor.execute("""SELECT * FROM quality_history
        ORDER BY run_id DESC;""").fetchall(), columns=("run_id",
                                                       "timestamp",
                                                       "quality_score",
                                                       "total_rows",
                                                       "anomalies_detected",
                                                       "missing_values",
                                                       "duplicates"))
    return df.to_csv(path, index=False)