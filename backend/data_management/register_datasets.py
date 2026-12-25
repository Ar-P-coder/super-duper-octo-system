
import sqlite3
from pathlib import Path

# Find the main SignConnect project folder.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Locate our existing SQLite database.
DATABASE_PATH = (
    PROJECT_ROOT / "backend" / "database" / "signconnect.db"
)

# Dataset sources we plan to evaluate.
DATASETS = [
    {
        "dataset_name": "Bridgeconn Sign Dictionary",
        "source_url": "https://huggingface.co/datasets/bridgeconn/sign-dictionary-dataset",
        "licence": "CC BY-SA 4.0 (declared; verify before use)",
        "permission_status": "pending"
    },
    {
        "dataset_name": "ISLRTC Dictionary",
        "source_url": "https://islrtc.nic.in/",
        "licence": "Usage conditions to be verified",
        "permission_status": "pending"
    },
    {
        "dataset_name": "ISLVT",
        "source_url": "Mendeley Data source to be verified",
        "licence": "CC BY 4.0 (declared; verify before use)",
        "permission_status": "pending"
    }
]


def register_datasets():
    connection = sqlite3.connect(DATABASE_PATH)

    try:
        for dataset in DATASETS:
            connection.execute(
                """
                INSERT INTO dataset_sources
                (dataset_name, source_url, licence, permission_status)
                VALUES (?, ?, ?, ?)
                """,
                (
                    dataset["dataset_name"],
                    dataset["source_url"],
                    dataset["licence"],
                    dataset["permission_status"]
                )
            )

        connection.commit()
        print("Dataset sources registered successfully!")

    except sqlite3.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    register_datasets()
