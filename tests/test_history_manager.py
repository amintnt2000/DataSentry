import pandas as pd
import pytest
import sqlite3
from src.history_manager import create_connection, create_table, save_quality_history, get_quality_history
from src.history_manager import compare_quality_runs, initialize_database, get_latest_quality_runs, export_quality_history
def test_create_connection(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)

    assert connection is not None
    assert db_path.exists()

    connection.close()

def test_create_table(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()
    create_table(cursor)
    tables = cursor.execute("""SELECT name FROM sqlite_master WHERE type='table';""").fetchall()

    assert ("quality_history",) in tables
    assert isinstance(tables, list)

    connection.close()

def test_save_quality_history(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        95.5,
        100,
        3,
        2,
        1
    )

    cursor.execute("SELECT * FROM quality_history")
    records = cursor.fetchall()

    assert len(records) == 1
    assert records[0][1] == "2026-12-19 16:00:00"
    assert records[0][2] == 95.5
    assert records[0][3] == 100
    assert records[0][4] == 3
    assert records[0][5] == 2
    assert records[0][6] == 1

    connection.close()

def test_get_quality_history(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        95.5,
        100,
        3,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 17:00:00",
        100,
        98,
        0,
        0,
        0
    )

    cursor.execute("SELECT * FROM quality_history")
    records = get_quality_history(connection)

    assert len(records) == 2
    assert records[0][2] == 95.5
    assert records[1][2] == 100

    connection.close()

def test_initialize_database(tmp_path):
    db_path = tmp_path / "test.db"
    initialize_database(db_path)

    connection = create_connection(db_path)
    cursor = connection.cursor()

    tables = cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table';"
    ).fetchall()

    assert ("quality_history",) in tables

    connection.close()

def test_get_latest_quality_runs(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        95.5,
        100,
        3,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 17:00:00",
        98,
        99,
        2,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 18:00:00",
        100,
        98,
        0,
        0,
        0
    )
    records = get_latest_quality_runs(connection)

    assert len(records) == 2
    assert records[0][0] > records[1][0]
    assert 1 not in [record[0] for record in records]

    connection.close()

def test_compare_quality_runs(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        95.5,
        100,
        3,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 17:00:00",
        98,
        99,
        2,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 18:00:00",
        100,
        98,
        0,
        0,
        0
    )

    records = compare_quality_runs(connection)

    assert records['quality_score'] == 2
    assert records['total_rows'] == -1
    assert records['anomalies'] == -2
    assert records['missing_values'] == -2
    assert records['duplicates'] == -1

    connection.close()

def test_compare_quality_runs_with_none(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        95.5,
        100,
        3,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 17:00:00",
        98,
        None,
        2,
        2,
        None
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 18:00:00",
        None,
        98,
        None,
        None,
        0
    )

    records = compare_quality_runs(connection)

    assert records['quality_score'] is None
    assert records['total_rows'] is None
    assert records['anomalies'] is None
    assert records['missing_values'] is None
    assert records['duplicates'] is None

    connection.close()

def test_compare_quality_runs_insufficient_records(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        95.5,
        100,
        3,
        2,
        1
    )
    records = compare_quality_runs(connection)

    assert records is None

    connection.close()

def test_export_quality_history(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        95.5,
        100,
        3,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 17:00:00",
        98,
        None,
        2,
        2,
        None
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 18:00:00",
        None,
        98,
        None,
        None,
        0
    )

    csv_path = tmp_path / "history.csv"
    export_quality_history(connection, csv_path)

    df = pd.read_csv(csv_path)

    assert len(df) == 3
    assert len(df.columns) == 7

    assert df.columns.tolist() == [
        "run_id",
        "timestamp",
        "quality_score",
        "total_rows",
        "anomalies_detected",
        "missing_values",
        "duplicates"
    ]

    assert df["run_id"][0] == 3
    assert df["run_id"].tolist() == [3, 2, 1]

    assert pd.isna(df.loc[0, "quality_score"])
    assert pd.isna(df.loc[0, "anomalies_detected"])

    connection.close()

def test_export_quality_history_empty_database(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    csv_path = tmp_path / "history.csv"
    export_quality_history(connection, csv_path)

    df = pd.read_csv(csv_path)

    assert len(df.columns) == 7
    assert len(df) == 0

    connection.close()