import sqlite3
from contextlib import closing

from HttpCase import HttpCase


class TasksTest(HttpCase):
    TASK: dict[str, str] = {
        "name": "task_name",
        "description": "task_description",
        "due_date": "2001-12-20T01:02:00",
    }

    def setUp(self) -> None:
        self.user = self.api.add_user()

    def add(self, caller: int, **changes: object) -> dict[str, object]:
        status, task = self.api.send("POST", "/tasks", {**self.TASK, **changes}, caller)
        self.assertEqual(201, status, task)
        return task

    def tasks(self, caller: int) -> list[dict[str, object]]:
        status, tasks = self.api.send("GET", "/tasks", None, caller)
        self.assertEqual(200, status, tasks)
        return tasks

    def test_create_task(self) -> None:
        task = self.add(self.user)
        self.assertEqual({"id": task["id"], **self.TASK, "deleted": False}, task)

    def test_create_task_without_a_due_date(self) -> None:
        body = {"name": "task_name", "description": "task_description"}
        status, task = self.api.send("POST", "/tasks", body, self.user)
        self.assertEqual((201, None), (status, task["due_date"]))

    def test_create_task_invalid_data(self) -> None:
        self.assert_problem(422, "input-rejected", self.api.send("POST", "/tasks", {"name": "task_name"}))
        wrong_values = (("name", ""), ("name", 5), ("description", None), ("due_date", "tomorrow"), ("due_date", 5))
        for field, value in wrong_values:
            with self.subTest(field=field, value=value):
                answer = self.api.send("POST", "/tasks", {**self.TASK, field: value}, self.user)
                self.assert_problem(422, "input-rejected", answer)
        self.assertEqual([], self.tasks(self.user))

    def test_get_tasks_for_authenticated_user(self) -> None:
        other = self.api.add_user()
        mine = self.add(self.user, name="task_name_1")
        self.add(other, name="task_name_2")
        self.assertEqual([mine], self.tasks(self.user))
        self.assertEqual((200, [mine]), self.api.send("GET", f"/tasks/{self.user}", None, self.user))

    def test_get_tasks_rejects_cross_user_access(self) -> None:
        self.assert_problem(403, "access-refused", self.api.send("GET", "/tasks/123", None, 999))

    def test_more_tasks_than_one_page(self) -> None:
        with closing(sqlite3.connect(self.app.database)) as database, database:
            values = [(self.user, f"task {number}", "many") for number in range(205)]
            database.executemany("INSERT INTO tasks (user_id, name, description) VALUES (?, ?, ?)", values)
        self.assertEqual([f"task {number}" for number in range(205)], [task["name"] for task in self.tasks(self.user)])

    def test_sql_in_a_text_stays_a_text(self) -> None:
        text = "x'); DROP TABLE tasks; --"
        task = self.add(self.user, name=text, description=text)
        self.assertEqual([task], self.tasks(self.user))
        self.assertEqual(text, task["name"])

    def test_the_header_must_be_a_user_number(self) -> None:
        requests = (
            ("POST", "/tasks", self.TASK),
            ("GET", "/tasks", None),
            ("GET", "/tasks/1", None),
            ("PUT", "/tasks/1", self.TASK),
            ("DELETE", "/tasks/1", None),
        )
        for method, path, body in requests:
            for caller in (None, "me", "0", "-1", "1 OR 1=1", "9" * 30):
                with self.subTest(method=method, path=path, caller=caller):
                    self.assert_problem(422, "input-rejected", self.api.send(method, path, body, caller))

    def test_the_path_must_be_a_number(self) -> None:
        for method, body in (("GET", None), ("PUT", self.TASK), ("DELETE", None)):
            with self.subTest(method=method):
                self.assert_problem(422, "input-rejected", self.api.send(method, "/tasks/abc", body, self.user))

    def test_change_a_task(self) -> None:
        task = self.add(self.user)
        other = self.add(self.user, name="stays")
        change = {"name": "new name", "description": "new description", "due_date": None}
        status, changed = self.api.send("PUT", f"/tasks/{task['id']}", change, self.user)
        self.assertEqual((200, {"id": task["id"], **change, "deleted": False}), (status, changed))
        self.assertEqual([changed, other], self.tasks(self.user))

    def test_a_wrong_change_changes_nothing(self) -> None:
        task = self.add(self.user)
        for body in ({"name": "only a name"}, {**self.TASK, "name": ""}, {**self.TASK, "due_date": "soon"}):
            with self.subTest(body=body):
                answer = self.api.send("PUT", f"/tasks/{task['id']}", body, self.user)
                self.assert_problem(422, "input-rejected", answer)
        self.assertEqual([task], self.tasks(self.user))

    def test_delete_a_task(self) -> None:
        task = self.add(self.user)
        path = f"/tasks/{task['id']}"
        self.assertEqual((204, None), self.api.send("DELETE", path, None, self.user))
        self.assertEqual([], self.tasks(self.user))
        self.assert_problem(404, "task-missing", self.api.send("DELETE", path, None, self.user))
        self.assert_problem(404, "task-missing", self.api.send("PUT", path, self.TASK, self.user))

    def test_the_task_of_another_user_is_safe(self) -> None:
        other = self.api.add_user()
        task = self.add(other)
        path = f"/tasks/{task['id']}"
        self.assert_problem(404, "task-missing", self.api.send("PUT", path, self.TASK, self.user))
        self.assert_problem(404, "task-missing", self.api.send("DELETE", path, None, self.user))
        self.assertEqual([task], self.tasks(other))

    def test_a_database_failure_gives_a_general_message(self) -> None:
        with closing(sqlite3.connect(self.app.database)) as database, database:
            database.execute("ALTER TABLE tasks RENAME TO tasks_away")
        try:
            status, problem = self.api.send("GET", "/tasks", None, self.user)
        finally:
            with closing(sqlite3.connect(self.app.database)) as database, database:
                database.execute("ALTER TABLE tasks_away RENAME TO tasks")
        self.assertEqual((500, "unexpected-error"), (status, problem["code"]))
        self.assertNotIn("tasks", problem["detail"])
