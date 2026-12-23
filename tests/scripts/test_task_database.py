import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from TaskDatabase import TaskDatabase


class TaskDatabaseTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = Path(folder.name).resolve() / "new folder" / "tasks.db"

    def test_makes_the_file_and_its_address(self) -> None:
        address = TaskDatabase.prepare(str(self.file))
        self.assertTrue(address.startswith("sqlite:///"), address)
        self.assertTrue(self.file.is_file())

    def test_keeps_the_rows_when_it_runs_again(self) -> None:
        TaskDatabase.prepare(str(self.file))
        self._run("INSERT INTO users (first_name, last_name, home_address) VALUES ('Ada', 'Smith', '1 Main St.')")
        TaskDatabase.prepare(str(self.file))
        self.assertEqual([("Ada", 1)], self._run("SELECT first_name, active FROM users"))

    def test_refuses_a_task_without_a_user(self) -> None:
        TaskDatabase.prepare(str(self.file))
        with self.assertRaises(sqlite3.IntegrityError):
            self._run("INSERT INTO tasks (user_id, name, description) VALUES (5, 'Ghost', 'Nobody')")

    def _run(self, sql: str) -> list[tuple[object, ...]]:
        with closing(sqlite3.connect(self.file)) as database, database:
            database.execute("PRAGMA foreign_keys = ON")
            return database.execute(sql).fetchall()
