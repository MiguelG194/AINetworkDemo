from contextlib import closing
import sqlite3
from connections.vm_config import VMConfig


class DatabaseManager:
    def __init__(self, db_name="devices.db"):
        self.db_name = db_name
        self.init_db()

    def _connect(self):
        return sqlite3.connect(self.db_name, timeout=5.0)

    def init_db(self):
        with closing(self._connect()) as conn, conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS devices (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    host TEXT NOT NULL,
                    username TEXT NOT NULL,
                    password TEXT NOT NULL
                )
            """)

    def add_device(self, name: str, host: str, username: str, password: str):
        with closing(self._connect()) as conn, conn:
            conn.execute(
                "INSERT INTO devices (name, host, username, password) VALUES (?, ?, ?, ?)",
                (name, host, username, password),
            )

    def get_all_devices(self):
        with closing(self._connect()) as conn:
            cursor = conn.execute(
                "SELECT id, name, host, username, password FROM devices ORDER BY name"
            )
            return cursor.fetchall()

    def get_vm_config(self, name: str) -> VMConfig | None:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT name, host, username, password FROM devices WHERE name = ?",
                (name,),
            ).fetchone()
            if row is None:
                return None
            return VMConfig(
                name=row[0],
                host=row[1],
                username=row[2],
                password=row[3],
            )

    def get_vm_configs(self) -> dict[str, VMConfig]:
        configs = {}
        for _, name, host, username, password in self.get_all_devices():
            configs[name] = VMConfig(
                name=name,
                host=host,
                username=username,
                password=password,
            )
        return configs

    def delete_device(self, device_id: int):
        with closing(self._connect()) as conn, conn:
            conn.execute("DELETE FROM devices WHERE id = ?", (device_id,))