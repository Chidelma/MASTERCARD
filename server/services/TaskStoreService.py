from typing import Annotated

from models import Task


@service
class TaskStoreService:
    _DELETED: str = "deleted"
    _PAGE_SIZE: int = 100
    _PAGE: str = """SELECT id, name, description, due_date, deleted FROM tasks
        WHERE user_id = ? AND deleted = 0 AND id > ? ORDER BY id LIMIT ?"""
    _ADD: str = """INSERT INTO tasks (user_id, name, description, due_date)
        SELECT id, ?, ?, ? FROM users WHERE id = ?
        RETURNING id, name, description, due_date, deleted"""
    _CHANGE: str = """UPDATE tasks SET name = ?, description = ?, due_date = ?
        WHERE id = ? AND user_id = ? AND deleted = 0
        RETURNING id, name, description, due_date, deleted"""
    _REMOVE: str = """UPDATE tasks SET deleted = 1
        WHERE id = ? AND user_id = ? AND deleted = 0
        RETURNING id, name, description, due_date, deleted"""

    data_source: Annotated[DataSource, needs]

    def add(self, user_id: int, name: str, description: str, due_date: str | None) -> list[Task]:
        return self._tasks(self.data_source.query(self._ADD, [name, description, due_date, user_id]))

    def find_all(self, user_id: int) -> list[Task]:
        return self._read_pages(user_id)

    def change(self, user_id: int, task_id: int, values: list[str | None]) -> list[Task]:
        return self._tasks(self.data_source.query(self._CHANGE, [*values, task_id, user_id]))

    def remove(self, user_id: int, task_id: int) -> list[Task]:
        return self._tasks(self.data_source.query(self._REMOVE, [task_id, user_id]))

    def _read_pages(self, user_id: int) -> list[Task]:
        page = self._read_after(user_id, 0)
        tasks = [*page]
        while len(page) == self._PAGE_SIZE:
            page = self._read_after(user_id, page[-1].id)
            tasks.extend(page)
        return tasks

    def _read_after(self, user_id: int, task_id: int) -> list[Task]:
        return self._tasks(self.data_source.query(self._PAGE, [user_id, task_id, self._PAGE_SIZE]))

    def _tasks(self, rows: list[dict[str, object]]) -> list[Task]:
        return [Task(**{**row, self._DELETED: bool(row[self._DELETED])}) for row in rows]
