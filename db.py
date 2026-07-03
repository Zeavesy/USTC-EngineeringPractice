"""SQLite 持久化层"""

import sqlite3
from flask import g, current_app


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS detection_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            source_name TEXT NOT NULL,
            detected_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS detection_detail (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            log_id          INTEGER NOT NULL,
            fruit_name      TEXT NOT NULL,
            fruit_label     TEXT,
            count           INTEGER NOT NULL,
            threshold       INTEGER NOT NULL,
            alert_triggered INTEGER DEFAULT 0,
            FOREIGN KEY (log_id) REFERENCES detection_log(id)
        );

        CREATE TABLE IF NOT EXISTS config (
            key   TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
    """)
    db.commit()


def save_detection(source_name, fruit_counts, thresholds, alerts):
    """保存一次检测的完整记录"""
    db = get_db()
    cur = db.execute(
        "INSERT INTO detection_log (source_name) VALUES (?)",
        (source_name,),
    )
    log_id = cur.lastrowid

    for fruit_name, count in fruit_counts.items():
        db.execute(
            """INSERT INTO detection_detail
               (log_id, fruit_name, fruit_label, count, threshold, alert_triggered)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                log_id,
                fruit_name,
                alerts.get(fruit_name, {}).get("label", fruit_name),
                count,
                thresholds.get(fruit_name, 0),
                1 if alerts.get(fruit_name, {}).get("triggered") else 0,
            ),
        )

    db.commit()
    return log_id


def get_history(limit=10):
    """获取最近 N 次检测记录"""
    db = get_db()
    logs = db.execute(
        "SELECT id, source_name, detected_at FROM detection_log ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()

    result = []
    for log in logs:
        details = db.execute(
            "SELECT fruit_name, fruit_label, count, threshold, alert_triggered FROM detection_detail WHERE log_id = ?",
            (log["id"],),
        ).fetchall()
        result.append(
            {
                "id": log["id"],
                "source_name": log["source_name"],
                "detected_at": log["detected_at"],
                "details": [dict(d) for d in details],
            }
        )
    return result


def get_config(key):
    db = get_db()
    row = db.execute("SELECT value FROM config WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def set_config(key, value):
    db = get_db()
    db.execute(
        "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
        (key, str(value)),
    )
    db.commit()


def load_thresholds(supported_fruits, default):
    """从数据库加载阈值，无记录则使用默认值"""
    thresholds = {}
    for name, label in supported_fruits.items():
        stored = get_config(f"threshold.{name}")
        thresholds[name] = int(stored) if stored else default
    return thresholds
