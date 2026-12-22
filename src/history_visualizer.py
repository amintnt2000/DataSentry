import matplotlib.pyplot as plt
from src.history_manager import get_quality_history
from datetime import datetime

def plot_quality_history(connection, save_path=None):
    records = get_quality_history(connection)
    timestamps = []
    quality_scores = []

    if not records:
        raise ValueError("No quality history found.")

    for record in records:
        stamp = datetime.fromisoformat(record[1])
        score = record[2]
        if score is not None:
            timestamps.append(stamp)
            quality_scores.append(score)

    if not quality_scores:
        raise ValueError("No valid quality scores available for plotting.")

    plt.figure(figsize=(10, 5))
    plt.plot(
        timestamps,
        quality_scores,
        marker="o",
        color="#1677FF",
        linewidth=2,
        markersize=7
    )
    plt.grid(True, alpha=0.3)
    for timestamp, score in zip(timestamps, quality_scores):
        plt.annotate(text=f"{score:.1f}",
                     xy=(timestamp, score),
                     xytext=(0, 10),
                     textcoords="offset points")
    plt.ylim(0, 100)



    plt.title("Data Quality History")
    plt.xlabel("Timestamp")
    plt.ylabel("Quality Score")

    plt.xticks(rotation=45, ha="right")

    plt.tight_layout()

    if save_path is not None:
        plt.savefig(save_path)

    plt.show()
    plt.close()