import pytest
import sqlite3
from src.history_manager import create_connection, create_table, save_quality_history, get_quality_history, initialize_database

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