"""Account ledger backed by SQLite."""
import json
import sqlite3
from contextlib import closing

DB = "ledger.db"
SETTINGS = "ledger-settings.json"


def connect():
    return sqlite3.connect(DB, isolation_level=None)


def balance(account):
    with connect() as db:
        row = db.execute("SELECT balance FROM accounts WHERE id = ?", (account,)).fetchone()
    return row[0] if row else 0


def transfer(source, target, amount):
    """Move amount from source to target; both accounts must exist."""
    with closing(connect()) as db:
        for account, delta in ((source, -amount), (target, amount)):
            cur = db.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (delta, account))
            if cur.rowcount != 1:
                raise KeyError(f"no account {account}")
            db.execute("INSERT INTO journal (account, delta) VALUES (?, ?)", (account, delta))


def load_settings():
    """Optional settings; the defaults apply when the file is absent."""
    try:
        with open(SETTINGS, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"currency": "EUR"}
