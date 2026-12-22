from src.history_manager import create_connection, DB_PATH
from src.history_visualizer import plot_quality_history
from pathlib import Path

connection = create_connection(DB_PATH)

try:
    save_path = Path("assets") / "quality-history.png"
    plot_quality_history(connection, save_path)
finally:
    connection.close()