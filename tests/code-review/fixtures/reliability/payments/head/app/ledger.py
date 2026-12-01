"""Account ledger backed by SQLite."""
import json
import sqlite3

DB = "ledger.db"
SETTINGS = "ledger-settings.json"


def connect():
    return sqlite3.connect(DB, isolation_level=None)


def balance(account):
    with connect() as db:
        row = db.execute("SELECT balance FROM accounts WHERE id = ?", (account,)).fetchone()
    return row[0] if row else 0


def transfer(source, target, amount):
    """Move amount from source to target."""
    db = connect()
    db.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, source))
    db.execute("INSERT INTO journal (account, delta) VALUES (?, ?)", (source, -amount))
    db.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, target))
    db.execute("INSERT INTO journal (account, delta) VALUES (?, ?)", (target, amount))
    db.close()


def load_settings():
    """Optional settings; the defaults apply when the file is absent."""
    try:
        with open(SETTINGS, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"currency": "EUR"}
