
import sqlite3
from pathlib import Path
from typing import Any, Iterable


class SQLStore:
    """Manages the academic SQLite database."""

    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row

        # Foreign-key enforcement is enabled per connection in SQLite.
        self.connection.execute("PRAGMA foreign_keys = ON")

    def execute_script(self, sql_script: str) -> None:
        """Execute a SQL script containing multiple statements."""
        self.connection.executescript(sql_script)

    def execute(
        self,
        query: str,
        parameters: Iterable[Any] = (),
    ) -> sqlite3.Cursor:
        """Execute a single SQL statement."""
        return self.connection.execute(query, tuple(parameters))

    def fetch_one(
        self,
        query: str,
        parameters: Iterable[Any] = (),
    ) -> sqlite3.Row | None:
        """Execute a query and return its first row."""
        return self.execute(query, parameters).fetchone()

    def fetch_all(
        self,
        query: str,
        parameters: Iterable[Any] = (),
    ) -> list[sqlite3.Row]:
        """Execute a query and return all matching rows."""
        return self.execute(query, parameters).fetchall()

    def table_exists(self, table_name: str) -> bool:
        """Check whether a table exists in the database."""
        result = self.fetch_one(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = ?
            """,
            (table_name,),
        )
        return result is not None

    def commit(self) -> None:
        self.connection.commit()

    def rollback(self) -> None:
        self.connection.rollback()

    def close(self) -> None:
        self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()

        self.close()
        return False
