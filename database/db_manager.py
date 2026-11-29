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
            conn.execute("""
                CREATE TABLE IF NOT EXISTS models (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    provider TEXT NOT NULL,
                    model_id TEXT NOT NULL,
                    api_base TEXT NOT NULL DEFAULT '',
                    is_active INTEGER NOT NULL DEFAULT 0
                )
            """)
            count = conn.execute("SELECT COUNT(*) FROM models").fetchone()[0]
            if count == 0:
                conn.execute(
                    """
                    INSERT INTO models (name, provider, model_id, api_base, is_active)
                    VALUES (?, ?, ?, ?, 1)
                    """,
                    (
                        "Default Ollama (qwen2.5-coder:3b)",
                        "ollama",
                        "ollama_chat/qwen2.5-coder:3b",
                        "http://localhost:11434",
                    ),
                )

    # --- Devices ---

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
            return VMConfig(name=row[0], host=row[1], username=row[2], password=row[3])

    def get_vm_configs(self) -> dict[str, VMConfig]:
        return {
            name: VMConfig(name=name, host=host, username=username, password=password)
            for _, name, host, username, password in self.get_all_devices()
        }

    def delete_device(self, device_id: int):
        with closing(self._connect()) as conn, conn:
            conn.execute("DELETE FROM devices WHERE id = ?", (device_id,))

    # --- Models ---

    def add_model(
        self,
        name: str,
        provider: str,
        model_id: str,
        api_base: str = "",
        make_active: bool = False,
    ) -> int:
        with closing(self._connect()) as conn, conn:
            if make_active:
                conn.execute("UPDATE models SET is_active = 0")
            cursor = conn.execute(
                """
                INSERT INTO models (name, provider, model_id, api_base, is_active)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, provider, model_id, api_base, 1 if make_active else 0),
            )
            return cursor.lastrowid

    def get_all_models(self):
        with closing(self._connect()) as conn:
            cursor = conn.execute(
                "SELECT id, name, provider, model_id, api_base, is_active FROM models ORDER BY name"
            )
            return cursor.fetchall()

    def get_active_model(self) -> dict | None:
        with closing(self._connect()) as conn:
            row = conn.execute(
                "SELECT id, name, provider, model_id, api_base FROM models WHERE is_active = 1 LIMIT 1"
            ).fetchone()
            if row is None:
                row = conn.execute(
                    "SELECT id, name, provider, model_id, api_base FROM models ORDER BY id LIMIT 1"
                ).fetchone()
            if row is None:
                return None
            return {
                "id": row[0],
                "name": row[1],
                "provider": row[2],
                "model_id": row[3],
                "api_base": row[4],
            }

    def set_active_model(self, model_db_id: int):
        with closing(self._connect()) as conn, conn:
            conn.execute("UPDATE models SET is_active = 0")
            conn.execute("UPDATE models SET is_active = 1 WHERE id = ?", (model_db_id,))

    def delete_model(self, model_db_id: int):
        with closing(self._connect()) as conn, conn:
            row = conn.execute(
                "SELECT is_active FROM models WHERE id = ?", (model_db_id,)
            ).fetchone()
            conn.execute("DELETE FROM models WHERE id = ?", (model_db_id,))
            if row and row[0] == 1:
                fallback = conn.execute(
                    "SELECT id FROM models ORDER BY id LIMIT 1"
                ).fetchone()
                if fallback:
                    conn.execute("UPDATE models SET is_active = 1 WHERE id = ?", (fallback[0],))