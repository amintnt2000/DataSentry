import pytest
import matplotlib
from src.history_visualizer import plot_quality_history
from src.history_manager import create_connection, create_table, save_quality_history
from datetime import datetime

matplotlib.use("Agg")

def test_plot_quality_history(tmp_path, monkeypatch):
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
        None,
        98,
        None,
        None,
        0
    )

    monkeypatch.setattr(
        "src.history_visualizer.plt.show",
        lambda: None
    )
    save_path = tmp_path / "quality_history.png"
    plot_quality_history(connection, save_path)

    connection.close()

def test_plot_quality_history_empty_database(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    with pytest.raises(ValueError, match="No quality history found."):
        plot_quality_history(connection)
    connection.close()

def test_plot_quality_history_no_valid_scores(tmp_path):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(
        connection,
        cursor,
        "2026-12-19 16:00:00",
        None,
        100,
        3,
        2,
        1
    )
    save_quality_history(
        connection,
        cursor,
        "2026-12-19 17:00:00",
        None,
        99,
        2,
        2,
        1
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


    with pytest.raises(ValueError, match="No valid quality scores available for plotting."):
        plot_quality_history(connection)

    connection.close()

def test_plot_quality_history_filters_none_scores(tmp_path, monkeypatch):
    db_path = tmp_path / "test.db"
    connection = create_connection(db_path)
    cursor = connection.cursor()

    create_table(cursor)

    save_quality_history(connection, cursor, "2026-12-19 16:00:00", 95.5, 100, 3, 2, 1)
    save_quality_history(connection, cursor, "2026-12-19 17:00:00", None, 99, 2, 2, 1)
    save_quality_history(connection, cursor, "2026-12-19 18:00:00", 98, 98, 1, 1, 0)

    captured = {}

    def mock_plot(timestamps, quality_scores, **kwargs):
        captured["timestamps"] = timestamps
        captured["quality_scores"] = quality_scores
        captured["kwargs"] = kwargs

    monkeypatch.setattr("src.history_visualizer.plt.plot", mock_plot)
    monkeypatch.setattr("src.history_visualizer.plt.show", lambda: None)

    plot_quality_history(connection)

    assert captured["kwargs"]["color"] == "#1677FF"
    assert captured["kwargs"]["linewidth"] == 2
    assert captured["kwargs"]["markersize"] == 7

    assert captured["timestamps"] == [
        datetime(2026, 12, 19, 16, 0),
        datetime(2026, 12, 19, 18, 0)
    ]

    connection.close()