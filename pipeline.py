import os
import sqlite3
from time import perf_counter

import pandas as pd


def extract(input_path):
    """Read the saved penguin observations."""
    return pd.read_csv(input_path)


def transform(penguins):
    """Return the grouped summary and the number of rejected observations."""
    cleaned = penguins[["species", "island", "body_mass_g"]].copy()
    cleaned["body_mass_g"] = pd.to_numeric(cleaned["body_mass_g"], errors="coerce")
    cleaned = cleaned.dropna(subset=["species", "island", "body_mass_g"])
    cleaned = cleaned[cleaned["body_mass_g"].between(0, float("inf"), inclusive="neither")].copy()
    cleaned["body_mass_kg"] = cleaned["body_mass_g"] / 1000

    summary = cleaned.groupby(["species", "island"], as_index=False).agg(
        penguin_count=("body_mass_kg", "size"),
        average_mass_kg=("body_mass_kg", "mean"),
    )
    summary["average_mass_kg"] = summary["average_mass_kg"].round(3)
    return summary, len(penguins) - len(cleaned)


def load(summary, csv_path, database_path):
    """Save matching summaries to a CSV and a SQLite table."""
    summary.to_csv(csv_path, index=False, float_format="%.3f")

    connection = sqlite3.connect(database_path)
    try:
        summary.to_sql("penguin_summary", connection, if_exists="replace", index=False)
    finally:
        connection.close()


def run_pipeline(input_path, csv_path, database_path):
    """Run all three stages and print the run metrics."""
    start = perf_counter()
    penguins = extract(input_path)
    summary, rejected = transform(penguins)
    load(summary, csv_path, database_path)

    print(f"Records read: {len(penguins)}")
    print(f"Records rejected: {rejected}")
    print(f"Records used in summary: {len(penguins) - rejected}")
    print(f"Summary rows written to each destination: {len(summary)}")
    print(f"Elapsed time: {perf_counter() - start:.3f} seconds")


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    database_path = os.getenv("ETL_DB_PATH", "output/penguins.sqlite")
    run_pipeline("data/penguins.csv", "output/penguin_summary.csv", database_path)
