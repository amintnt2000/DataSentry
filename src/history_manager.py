import sqlite3

def create_connection():
    connection = sqlite3.connect("datasentry.db")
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

def initialize_database():
    connection = create_connection()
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
