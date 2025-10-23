import sqlite3
from contextlib import contextmanager
from typing import Generator
from datetime import datetime

DATABASE_NAME = "parkilite.db"

def init_db():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            api_key TEXT NOT NULL UNIQUE,
            balance REAL NOT NULL DEFAULT 0
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS zones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            rate_per_min REAL NOT NULL,
            max_minutes INTEGER NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            plate TEXT NOT NULL UNIQUE,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parking_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            vehicle_id INTEGER NOT NULL,
            zone_id INTEGER NOT NULL,
            started_at TEXT NOT NULL,
            ended_at TEXT,
            minutes INTEGER,
            cost REAL,
            status TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (vehicle_id) REFERENCES vehicles(id),
            FOREIGN KEY (zone_id) REFERENCES zones(id)
        )
    """)
    
    cursor.execute("SELECT COUNT(*) FROM users WHERE email = 'demo@iberopuebla.mx'")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO users (email, api_key, balance) VALUES (?, ?, ?)",
            ("demo@iberopuebla.mx", "testkey", 300.0)
        )
    
    cursor.execute("SELECT COUNT(*) FROM zones")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO zones (name, rate_per_min, max_minutes) VALUES (?, ?, ?)",
            ("A", 1.5, 120)
        )
        cursor.execute(
            "INSERT INTO zones (name, rate_per_min, max_minutes) VALUES (?, ?, ?)",
            ("B", 1.0, 180)
        )
    
    conn.commit()
    conn.close()

@contextmanager
def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def get_user_by_api_key(api_key: str) -> dict | None:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE api_key = ?", (api_key,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_all_zones() -> list[dict]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM zones")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def create_vehicle(user_id: int, plate: str) -> dict:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO vehicles (user_id, plate) VALUES (?, ?)",
            (user_id, plate)
        )
        vehicle_id = cursor.lastrowid
        
        cursor.execute("SELECT * FROM vehicles WHERE id = ?", (vehicle_id,))
        row = cursor.fetchone()
        return dict(row)

def get_vehicles_by_user(user_id: int) -> list[dict]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicles WHERE user_id = ?", (user_id,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def get_vehicle_by_plate(plate: str) -> dict | None:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicles WHERE plate = ?", (plate,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_active_session_by_vehicle(vehicle_id: int) -> dict | None:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM parking_sessions WHERE vehicle_id = ? AND status = 'active'",
            (vehicle_id,)
        )
        row = cursor.fetchone()
        return dict(row) if row else None

def create_parking_session(user_id: int, vehicle_id: int, zone_id: int) -> dict:
    with get_db() as conn:
        cursor = conn.cursor()
        started_at = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO parking_sessions (user_id, vehicle_id, zone_id, started_at, status) VALUES (?, ?, ?, ?, ?)",
            (user_id, vehicle_id, zone_id, started_at, "active")
        )
        session_id = cursor.lastrowid
        
        cursor.execute("SELECT * FROM parking_sessions WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        return dict(row)

def get_session_by_id(session_id: int) -> dict | None:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM parking_sessions WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_zone_by_id(zone_id: int) -> dict | None:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM zones WHERE id = ?", (zone_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def update_session_on_stop(session_id: int, ended_at: str, minutes: int, cost: float, status: str) -> dict:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE parking_sessions SET ended_at = ?, minutes = ?, cost = ?, status = ? WHERE id = ?",
            (ended_at, minutes, cost, status, session_id)
        )
        
        cursor.execute("SELECT * FROM parking_sessions WHERE id = ?", (session_id,))
        row = cursor.fetchone()
        return dict(row)

def update_user_balance(user_id: int, new_balance: float):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET balance = ? WHERE id = ?",
            (new_balance, user_id)
        )

def get_user_by_id(user_id: int) -> dict | None:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_active_sessions_by_user(user_id: int) -> list[dict]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM parking_sessions WHERE user_id = ? AND status = 'active'",
            (user_id,)
        )
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
