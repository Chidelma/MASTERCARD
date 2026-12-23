from typing import Annotated

from models import Task, TaskInput


@service
class TaskService:
    _DUE_DATE: str = "due_date"
    _TASK_ID: str = "task_id"

    number_service: Annotated[NumberService, needs]
    due_date_service: Annotated[DueDateService, needs]
    task_store_service: Annotated[TaskStoreService, needs]

    def add(self, user_id: int, task: Annotated[TaskInput, check]) -> Task:
        due_date = self.due_date_service.read(task.get(self._DUE_DATE))
        added = self.task_store_service.add(user_id, task["name"], task["description"], due_date)
        return self._require_user(added)

    def find_all(self, user_id: int) -> list[Task]:
        return self.task_store_service.find_all(user_id)

    def change(self, user_id: int, task_id: str, task: Annotated[TaskInput, check]) -> Task:
        number = self.number_service.read(self._TASK_ID, task_id)
        due_date = self.due_date_service.read(task.get(self._DUE_DATE))
        values = [task["name"], task["description"], due_date]
        return self._require_task(self.task_store_service.change(user_id, number, values))

    def remove(self, user_id: int, task_id: str) -> None:
        number = self.number_service.read(self._TASK_ID, task_id)
        self._require_task(self.task_store_service.remove(user_id, number))

    def _require_user(self, tasks: list[Task]) -> Task:
        if not tasks:
            raise UserMissing("There is no user with this id")
        return tasks[0]

    def _require_task(self, tasks: list[Task]) -> Task:
        if not tasks:
            raise TaskMissing("You have no task with this id")
        return tasks[0]
