import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from pipeline import extract, load, run_pipeline, transform


def test_extraction():
    penguins = extract("data/penguins.csv")
    assert len(penguins) == 344
    assert penguins.loc[0, ["species", "island", "body_mass_g"]].tolist() == [
        "Adelie", "Torgersen", 3750.0
    ]


def test_transformation():
    penguins = pd.DataFrame({
        "species": ["Adelie", "Adelie", "Adelie", "Gentoo"],
        "island": ["Dream", "Dream", "Biscoe", "Biscoe"],
        "body_mass_g": ["3000", "4000", "3200", "5000"],
    })
    summary, rejected = transform(penguins)
    assert rejected == 0
    assert summary.values.tolist() == [
        ["Adelie", "Biscoe", 1, 3.2],
        ["Adelie", "Dream", 2, 3.5],
        ["Gentoo", "Biscoe", 1, 5.0],
    ]


def test_invalid_and_missing_data():
    penguins = pd.DataFrame({
        "species": ["Adelie", "Adelie", "Adelie", "Adelie", "Adelie", "Adelie"],
        "island": ["Dream", "Dream", "Dream", "Dream", "Dream", None],
        "body_mass_g": [3000, None, "invalid", 0, -10, 4000],
    })
    summary, rejected = transform(penguins)
    assert rejected == 5
    assert summary.values.tolist() == [["Adelie", "Dream", 1, 3.0]]


def test_loading():
    columns = ["species", "island", "penguin_count", "average_mass_kg"]
    summary = pd.DataFrame([["Adelie", "Dream", 2, 3.5]], columns=columns)

    with TemporaryDirectory() as directory:
        csv_path = Path(directory) / "summary.csv"
        database_path = Path(directory) / "penguins.sqlite"
        load(summary, csv_path, database_path)
        load(summary, csv_path, database_path)

        expected = "species,island,penguin_count,average_mass_kg\nAdelie,Dream,2,3.500\n"
        assert csv_path.read_text() == expected
        with sqlite3.connect(database_path) as connection:
            saved = pd.read_sql_query("SELECT * FROM penguin_summary", connection)

        assert saved.columns.tolist() == columns
        assert saved.values.tolist() == [["Adelie", "Dream", 2, 3.5]]


def test_complete_pipeline():
    with TemporaryDirectory() as directory:
        csv_path = Path(directory) / "summary.csv"
        database_path = Path(directory) / "penguins.sqlite"
        run_pipeline("data/penguins.csv", csv_path, database_path)

        expected_path = Path("expected/penguin_summary.csv")
        assert csv_path.read_text() == expected_path.read_text()
        with sqlite3.connect(database_path) as connection:
            saved = pd.read_sql_query(
                "SELECT * FROM penguin_summary ORDER BY species, island", connection
            )

        expected = pd.read_csv(expected_path)
        assert saved.columns.tolist() == expected.columns.tolist()
        assert saved.values.tolist() == expected.values.tolist()


if __name__ == "__main__":
    test_extraction()
    print("PASS: extraction")
    test_transformation()
    print("PASS: transformation")
    test_invalid_and_missing_data()
    print("PASS: invalid and missing data")
    test_loading()
    print("PASS: loading")
    test_complete_pipeline()
    print("PASS: complete pipeline")
