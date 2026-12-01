"""Account ledger backed by SQLite."""
import sqlite3

DB = "ledger.db"


def connect():
    return sqlite3.connect(DB)


def balance(account):
    with connect() as db:
        row = db.execute("SELECT balance FROM accounts WHERE id = ?", (account,)).fetchone()
    return row[0] if row else 0
