"""The only place that reads from or writes to the SQLite database."""

import sqlite3
from pathlib import Path

SEED_PATH = Path(__file__).parent / "seed.sql"
DEFAULT_DB_PATH = Path(__file__).parent / "pike.db"


def build_database(db_path=DEFAULT_DB_PATH):
    # Delete any old file, so the database always matches the seed file.
    Path(db_path).unlink(missing_ok=True)

    connection = sqlite3.connect(db_path)
    # SQLite ignores REFERENCES unless this is switched on.
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SEED_PATH.read_text())
    connection.commit()
    connection.close()


def read_rows(db_path, query):
    connection = sqlite3.connect(db_path)
    rows = connection.execute(query).fetchall()
    connection.close()
    return rows


def get_settings(db_path=DEFAULT_DB_PATH):
    settings = {}
    for name, value in read_rows(db_path, "SELECT name, value FROM settings"):
        settings[name] = value
    return settings


def get_material_costs(db_path=DEFAULT_DB_PATH):
    costs = {}
    query = "SELECT name, cost_per_swatch FROM materials"
    for name, cost in read_rows(db_path, query):
        costs[name] = cost
    return costs


def get_colours(material, db_path):
    connection = sqlite3.connect(db_path)
    query = "SELECT colour FROM material_colours WHERE material = ? ORDER BY rowid"
    rows = connection.execute(query, (material,)).fetchall()
    connection.close()

    colours = []
    for row in rows:
        colours.append(row[0])
    return colours


def get_options(db_path=DEFAULT_DB_PATH):
    materials = []
    query = "SELECT name FROM materials ORDER BY rowid"
    for (name,) in read_rows(db_path, query):
        materials.append({"name": name, "colours": get_colours(name, db_path)})

    # These go to the frontend, so rates and margin are deliberately left out.
    settings = get_settings(db_path)
    limits = {
        "min_swatches_per_book": settings["min_swatches_per_book"],
        "max_swatches_per_book": settings["max_swatches_per_book"],
        "min_books": settings["min_books"],
        "max_books": settings["max_books"],
    }

    return {"materials": materials, "limits": limits}
