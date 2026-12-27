import json
import sqlite3
from contextlib import closing
from datetime import datetime

from config import DATABASE_PATH


def _connect(db_path=None):
    return closing(sqlite3.connect(db_path or DATABASE_PATH))


def init_db(db_path=None):
    with _connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS test_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT,
                test_type TEXT NOT NULL,
                tags TEXT NOT NULL,
                date_taken TEXT NOT NULL,
                scores_json TEXT
            )
            """
        )
        # Keep backwards compatibility with older Lumina SQLite files.
        cursor.execute("PRAGMA table_info(test_results)")
        existing_cols = {row[1] for row in cursor.fetchall()}
        if "scores_json" not in existing_cols:
            cursor.execute("ALTER TABLE test_results ADD COLUMN scores_json TEXT")

        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_test_results_user_id ON test_results(user_id, id DESC)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_test_results_user_type ON test_results(user_id, test_type, id DESC)"
        )
        conn.commit()


def save_test_result(user_id, name, test_type, tags, scores=None, db_path=None):
    tags_str = ", ".join(tags)
    scores_str = json.dumps(scores, ensure_ascii=False) if scores else None
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with _connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO test_results (user_id, name, test_type, tags, date_taken, scores_json)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, name, test_type, tags_str, timestamp, scores_str),
        )
        conn.commit()
        return cursor.lastrowid


def get_latest_user_profile(user_id, db_path=None):
    """Return (test_type, tags_list, scores_dict_or_none) for the latest completed test."""
    with _connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT test_type, tags, scores_json
            FROM test_results
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id,),
        )
        row = cursor.fetchone()
    if not row:
        return None
    tags_list = [t.strip() for t in row[1].split(",") if t.strip()]
    scores = json.loads(row[2]) if row[2] else None
    return row[0], tags_list, scores


def get_user_test_profile(user_id, test_type, db_path=None):
    """Return (tags_list, scores_dict_or_none) for a user's latest result in a specific test."""
    with _connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT tags, scores_json
            FROM test_results
            WHERE user_id = ? AND test_type = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (user_id, test_type),
        )
        row = cursor.fetchone()
    if not row:
        return None
    tags_list = [t.strip() for t in row[0].split(",") if t.strip()]
    scores = json.loads(row[1]) if row[1] else None
    return tags_list, scores


def get_user_history(user_id, limit=10, db_path=None):
    with _connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT test_type, date_taken, scores_json, tags
            FROM test_results
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (user_id, limit),
        )
        rows = cursor.fetchall()
    results = []
    for test_type, date_taken, scores_json, tags_str in rows:
        scores = json.loads(scores_json) if scores_json else None
        tags_list = [t.strip() for t in tags_str.split(",") if t.strip()]
        results.append(
            {
                "test_type": test_type,
                "date_taken": date_taken,
                "scores": scores,
                "tags": tags_list,
            }
        )
    return results

