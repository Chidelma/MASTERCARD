from models import Task


@Test(TaskTestSetup, {"partition": "tests"})
class TaskServiceTest:
    TASK: dict[str, str] = {"name": "Write", "description": "A letter", "due_date": "2030-01-02"}

    async def test_keeps_a_task(self) -> None:
        user_id = self._user()
        task = self._tasks().add(user_id, self.TASK)
        Assert.equals(("Write", "2030-01-02T00:00:00", False), (task.name, task.due_date, task.deleted))
        Assert.equals([task], self._tasks().find_all(user_id))

    async def test_changes_and_removes_a_task(self) -> None:
        user_id = self._user()
        task = self._tasks().add(user_id, self.TASK)
        changed = self._tasks().change(user_id, str(task.id), {"name": "Send", "description": "The letter"})
        Assert.equals((task.id, "Send", None), (changed.id, changed.name, changed.due_date))
        self._tasks().remove(user_id, str(task.id))
        Assert.equals([], self._tasks().find_all(user_id))
        Assert.equals("missing", self._remove(user_id, task.id))

    async def test_an_unknown_user_gets_no_task(self) -> None:
        Assert.equals("missing", self._add(999999))
        Assert.equals([], self._tasks().find_all(999999))

    def _add(self, user_id: int) -> Task | str:
        try:
            return self._tasks().add(user_id, self.TASK)
        except UserMissing:
            return "missing"

    def _remove(self, user_id: int, task_id: int) -> str:
        try:
            self._tasks().remove(user_id, str(task_id))
            return "removed"
        except TaskMissing:
            return "missing"

    def _tasks(self) -> TaskService:
        return TaskService(
            number_service=NumberService(),
            due_date_service=DueDateService(),
            task_store_service=TaskStoreService(data_source=DataSource()),
        )

    def _user(self) -> int:
        return UserStoreService(data_source=DataSource()).add("Ada", "Smith", "1 Main St.").id
