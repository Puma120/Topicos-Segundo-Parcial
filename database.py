import sqlite3
from contextlib import contextmanager
from typing import Generator

DATABASE_NAME = "customers.db"

def init_db():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            address TEXT
        )
    """)
    
    conn.commit()
    conn.close()

@contextmanager
def get_db() -> Generator[sqlite3.Connection, None, None]:
    """Context manager para manejar conexiones a la base de datos"""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row  # Para obtener resultados como diccionarios
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def create_customer(name: str, email: str, phone: str | None, address: str | None) -> dict:
    """Crea un nuevo cliente en la base de datos"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO customers (name, email, phone, address) VALUES (?, ?, ?, ?)",
            (name, email, phone, address)
        )
        customer_id = cursor.lastrowid
        
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cursor.fetchone()
        return dict(row)

def get_all_customers() -> list[dict]:
    """Obtiene todos los clientes de la base de datos"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers")
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

def get_customer_by_id(customer_id: int) -> dict | None:
    """Obtiene un cliente por su ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def update_customer(customer_id: int, name: str, email: str, phone: str | None, address: str | None) -> dict | None:
    """Actualiza un cliente existente"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE customers SET name = ?, email = ?, phone = ?, address = ? WHERE id = ?",
            (name, email, phone, address, customer_id)
        )
        if cursor.rowcount == 0:
            return None
        
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cursor.fetchone()
        return dict(row)

def delete_customer(customer_id: int) -> bool:
    """Elimina un cliente de la base de datos"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
        return cursor.rowcount > 0
