import sqlite3
from contextlib import closing

DB = "orders.db"


def query(sql, *args):
    with closing(sqlite3.connect(DB)) as conn, conn:
        return conn.execute(sql, args).fetchall()
