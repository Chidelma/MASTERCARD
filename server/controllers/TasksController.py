from typing import Annotated

from models import Task


@request_route("/tasks")
@public
class TasksController:
    caller_service: Annotated[CallerService, needs]
    task_service: Annotated[TaskService, needs]

    @post_route
    @response_status(201)
    def post_task(
        self,
        task: Annotated[dict, from_body],
        caller: Annotated[str | None, from_header("RISKRECON-USER-ID")]) -> Task:
        return self.task_service.add(self.caller_service.identify(caller), task)

    @get_route
    def get_tasks(self, caller: Annotated[str | None, from_header("RISKRECON-USER-ID")]) -> list[Task]:
        return self.task_service.find_all(self.caller_service.identify(caller))

    @get_route("/{id}")
    def get_tasks_of_user(
        self,
        id: Annotated[str, from_path],
        caller: Annotated[str | None, from_header("RISKRECON-USER-ID")]) -> list[Task]:
        return self.task_service.find_all(self.caller_service.require_same(id, caller))

    @put_route("/{id}")
    def put_task(
        self,
        id: Annotated[str, from_path],
        task: Annotated[dict, from_body],
        caller: Annotated[str | None, from_header("RISKRECON-USER-ID")]) -> Task:
        return self.task_service.change(self.caller_service.identify(caller), id, task)

    @delete_route("/{id}")
    def delete_task(
        self,
        id: Annotated[str, from_path],
        caller: Annotated[str | None, from_header("RISKRECON-USER-ID")]) -> None:
        self.task_service.remove(self.caller_service.identify(caller), id)
