import mysql.connector
from config import DB_CONFIG


class Database:
    """Membungkus koneksi MySQL (encapsulation). Setiap query membuka & menutup koneksi."""

    def __init__(self, config):
        self._config = config

    def _connect(self):
        return mysql.connector.connect(**self._config)

    def fetch_all(self, sql, params=()):
        conn = self._connect()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            conn.close()

    def fetch_one(self, sql, params=()):
        rows = self.fetch_all(sql, params)
        return rows[0] if rows else None

    def execute(self, sql, params=()):
        conn = self._connect()
        try:
            cur = conn.cursor()
            cur.execute(sql, params)
            conn.commit()
            return cur.lastrowid
        finally:
            conn.close()


db = Database(DB_CONFIG)
