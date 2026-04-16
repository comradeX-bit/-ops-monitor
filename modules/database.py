import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "monitor.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS cpu_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            cpu_percent REAL,
            load_avg_1 REAL,
            load_avg_5 REAL,
            load_avg_15 REAL
        );
        CREATE TABLE IF NOT EXISTS memory_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            memory_total INTEGER,
            memory_used INTEGER,
            memory_available INTEGER,
            memory_percent REAL,
            swap_total INTEGER,
            swap_used INTEGER,
            swap_percent REAL
        );
        CREATE TABLE IF NOT EXISTS network_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            bytes_sent INTEGER,
            bytes_recv INTEGER,
            packets_sent INTEGER,
            packets_recv INTEGER
        );
    """)
    conn.commit()
    conn.close()


def save_cpu_metrics(metrics):
    conn = get_connection()
    conn.execute(
        "INSERT INTO cpu_metrics (timestamp, cpu_percent, load_avg_1, load_avg_5, load_avg_15) VALUES (?, ?, ?, ?, ?)",
        (
            metrics["timestamp"],
            metrics["cpu_percent"],
            metrics["load_avg_1"],
            metrics["load_avg_5"],
            metrics["load_avg_15"],
        ),
    )
    conn.commit()
    conn.close()


def save_memory_metrics(metrics):
    conn = get_connection()
    conn.execute(
        "INSERT INTO memory_metrics (timestamp, memory_total, memory_used, memory_available, memory_percent, swap_total, swap_used, swap_percent) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (
            metrics["timestamp"],
            metrics["memory_total"],
            metrics["memory_used"],
            metrics["memory_available"],
            metrics["memory_percent"],
            metrics["swap_total"],
            metrics["swap_used"],
            metrics["swap_percent"],
        ),
    )
    conn.commit()
    conn.close()


def save_network_metrics(metrics):
    conn = get_connection()
    conn.execute(
        "INSERT INTO network_metrics (timestamp, bytes_sent, bytes_recv, packets_sent, packets_recv) VALUES (?, ?, ?, ?, ?)",
        (
            metrics["timestamp"],
            metrics["bytes_sent"],
            metrics["bytes_recv"],
            metrics["packets_sent"],
            metrics["packets_recv"],
        ),
    )
    conn.commit()
    conn.close()


def query_cpu_history(hours=1):
    conn = get_connection()
    rows = conn.execute(
        f"SELECT * FROM cpu_metrics WHERE timestamp >= datetime('now', '-{hours} hours') ORDER BY timestamp DESC LIMIT 3600"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def query_memory_history(hours=1):
    conn = get_connection()
    rows = conn.execute(
        f"SELECT * FROM memory_metrics WHERE timestamp >= datetime('now', '-{hours} hours') ORDER BY timestamp DESC LIMIT 3600"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def query_network_history(hours=1):
    conn = get_connection()
    rows = conn.execute(
        f"SELECT * FROM network_metrics WHERE timestamp >= datetime('now', '-{hours} hours') ORDER BY timestamp DESC LIMIT 3600"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
