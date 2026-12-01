"""Order intake."""
import sqlite3

DB = "orders.db"


def connect():
    return sqlite3.connect(DB)
