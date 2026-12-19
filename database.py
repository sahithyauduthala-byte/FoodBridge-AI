import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("foodbridge.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT NOT NULL,
            donor TEXT NOT NULL,
            location TEXT NOT NULL,
            expiry_date TEXT NOT NULL,
            contact TEXT NOT NULL,
            notes TEXT DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Available',
            claimed_by TEXT DEFAULT '',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()

def add_donation(food_name, category, quantity, unit, donor, location, expiry_date, contact, notes):
    with connect() as conn:
        cur = conn.execute("""
        INSERT INTO donations
        (food_name, category, quantity, unit, donor, location, expiry_date, contact, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (food_name, category, quantity, unit, donor, location, expiry_date, contact, notes))
        conn.commit()
        return cur.lastrowid

def get_donations(status=None):
    with connect() as conn:
        if status:
            rows = conn.execute("SELECT * FROM donations WHERE status=? ORDER BY expiry_date ASC, created_at DESC", (status,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM donations ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]

def get_donation(donation_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM donations WHERE id=?", (donation_id,)).fetchone()
        return dict(row) if row else None

def update_status(donation_id, status, claimed_by=None):
    with connect() as conn:
        if claimed_by is None:
            conn.execute("UPDATE donations SET status=? WHERE id=?", (status, donation_id))
        else:
            conn.execute("UPDATE donations SET status=?, claimed_by=? WHERE id=?", (status, claimed_by, donation_id))
        conn.commit()

def get_stats():
    with connect() as conn:
        total = conn.execute("SELECT COUNT(*) FROM donations").fetchone()[0]
        available = conn.execute("SELECT COUNT(*) FROM donations WHERE status='Available'").fetchone()[0]
        claimed = conn.execute("SELECT COUNT(*) FROM donations WHERE status IN ('Claimed','Picked Up')").fetchone()[0]
        kg = conn.execute("SELECT COALESCE(SUM(quantity),0) FROM donations WHERE unit='kg' AND status IN ('Claimed','Picked Up')").fetchone()[0]
        return {"total": total, "available": available, "claimed": claimed, "kg": kg}

def get_recent_activity(limit=10):
    with connect() as conn:
        rows = conn.execute("SELECT * FROM donations ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]
