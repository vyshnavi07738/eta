from __future__ import annotations

import sqlite3
from datetime import date, datetime, timedelta
from typing import Any

from food_app.config import DB_PATH


class _ClosingConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH, timeout=10, factory=_ClosingConnection)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_db() -> None:
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS recognitions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_name TEXT NOT NULL,
                confidence REAL NOT NULL,
                top_predictions TEXT NOT NULL,
                image BLOB NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS food_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recognition_id INTEGER REFERENCES recognitions(id) ON DELETE SET NULL,
                food_name TEXT NOT NULL,
                meal TEXT NOT NULL CHECK(meal IN ('Breakfast','Lunch','Dinner','Snacks')),
                serving_g REAL NOT NULL CHECK(serving_g > 0),
                calories REAL NOT NULL,
                protein REAL NOT NULL,
                carbs REAL NOT NULL,
                fat REAL NOT NULL,
                fiber REAL NOT NULL,
                image BLOB,
                created_at TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_entries_created_at ON food_entries(created_at);
            CREATE INDEX IF NOT EXISTS idx_recognitions_created_at ON recognitions(created_at);
            """
        )


def add_recognition(food_name: str, confidence: float, top_predictions: str, image: bytes) -> int:
    with connect() as db:
        cursor = db.execute(
            """INSERT INTO recognitions (food_name, confidence, top_predictions, image, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (food_name, confidence, top_predictions, image, datetime.now().isoformat(timespec="seconds")),
        )
        return int(cursor.lastrowid)


def add_food_entry(
    food_name: str, meal: str, serving_g: float, nutrients: dict[str, float],
    image: bytes | None = None, recognition_id: int | None = None,
) -> int:
    with connect() as db:
        cursor = db.execute(
            """INSERT INTO food_entries
               (recognition_id, food_name, meal, serving_g, calories, protein, carbs, fat, fiber, image, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                recognition_id, food_name, meal, serving_g, nutrients["calories"],
                nutrients["protein"], nutrients["carbs"], nutrients["fat"], nutrients["fiber"],
                image, datetime.now().isoformat(timespec="seconds"),
            ),
        )
        return int(cursor.lastrowid)


def entries_for_day(day: date | None = None) -> list[dict[str, Any]]:
    target = day or date.today()
    start = datetime.combine(target, datetime.min.time()).isoformat()
    end = datetime.combine(target + timedelta(days=1), datetime.min.time()).isoformat()
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM food_entries WHERE created_at >= ? AND created_at < ? ORDER BY created_at",
            (start, end),
        ).fetchall()
    return [dict(row) for row in rows]


def recognition_history(search: str = "", start: date | None = None, end: date | None = None) -> list[dict[str, Any]]:
    query = """SELECT r.id, r.food_name, r.confidence, r.top_predictions, r.image, r.created_at,
                      SUM(e.calories) AS calories
               FROM recognitions r LEFT JOIN food_entries e ON e.recognition_id = r.id WHERE 1=1"""
    params: list[Any] = []
    if search.strip():
        query += " AND r.food_name LIKE ?"
        params.append(f"%{search.strip()}%")
    if start:
        query += " AND r.created_at >= ?"
        params.append(datetime.combine(start, datetime.min.time()).isoformat())
    if end:
        query += " AND r.created_at < ?"
        params.append(datetime.combine(end + timedelta(days=1), datetime.min.time()).isoformat())
    query += " GROUP BY r.id ORDER BY r.created_at DESC"
    with connect() as db:
        rows = db.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def delete_entry(entry_id: int) -> None:
    with connect() as db:
        db.execute("DELETE FROM food_entries WHERE id = ?", (entry_id,))


def delete_recognition(recognition_id: int) -> None:
    with connect() as db:
        db.execute("DELETE FROM recognitions WHERE id = ?", (recognition_id,))


def recent_entries(limit: int = 5) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM food_entries ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]


def weekly_totals() -> list[dict[str, Any]]:
    today = date.today()
    with connect() as db:
        rows = db.execute(
            """SELECT date(created_at) AS day, SUM(calories) AS calories,
                      SUM(protein) AS protein, SUM(carbs) AS carbs, SUM(fat) AS fat
               FROM food_entries WHERE created_at >= ?
               GROUP BY date(created_at) ORDER BY day""",
            ((today - timedelta(days=6)).isoformat(),),
        ).fetchall()
    totals = {row["day"]: dict(row) for row in rows}
    return [
        totals.get((today - timedelta(days=offset)).isoformat(),
                   {"day": (today - timedelta(days=offset)).isoformat(),
                    "calories": 0, "protein": 0, "carbs": 0, "fat": 0})
        for offset in range(6, -1, -1)
    ]


def all_entries(start: date, end: date) -> list[dict[str, Any]]:
    with connect() as db:
        rows = db.execute(
            """SELECT * FROM food_entries WHERE created_at >= ? AND created_at < ?
               ORDER BY created_at DESC""",
            (
                datetime.combine(start, datetime.min.time()).isoformat(),
                datetime.combine(end + timedelta(days=1), datetime.min.time()).isoformat(),
            ),
        ).fetchall()
    return [dict(row) for row in rows]
