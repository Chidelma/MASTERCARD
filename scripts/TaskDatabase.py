import sqlite3
from contextlib import closing
from pathlib import Path


class TaskDatabase:
    SCHEMA: Path = Path(__file__).resolve().parent.parent / "database" / "schema.sql"

    @staticmethod
    def prepare(file: str) -> str:
        path = Path(file).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(path)) as database:
            database.executescript(TaskDatabase.SCHEMA.read_text(encoding="utf-8"))
        return f"sqlite://{path.as_uri().removeprefix('file://')}"
