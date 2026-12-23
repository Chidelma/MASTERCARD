@Test(TaskTestSetup, {"partition": "tests"})
class ControllersTest:
    async def test_a_task_from_start_to_end(self) -> None:
        user = self._users().post_user({"first_name": "Ada", "last_name": "Smith", "home_address": "1 Main St."})
        caller = str(user.id)
        tasks = self._tasks()
        task = tasks.post_task({"name": "Write", "description": "A letter"}, caller)
        changed = tasks.put_task(str(task.id), {"name": "Send", "description": "A letter"}, caller)
        Assert.equals("Send", changed.name)
        Assert.equals([changed], tasks.get_tasks(caller))
        Assert.equals([changed], tasks.get_tasks_of_user(caller, caller))
        tasks.delete_task(str(task.id), caller)
        Assert.equals([], tasks.get_tasks(caller))

    def _users(self) -> UsersController:
        return UsersController(user_service=UserService(user_store_service=UserStoreService(data_source=DataSource())))

    def _tasks(self) -> TasksController:
        numbers = NumberService()
        return TasksController(
            caller_service=CallerService(number_service=numbers),
            task_service=TaskService(
                number_service=numbers,
                due_date_service=DueDateService(),
                task_store_service=TaskStoreService(data_source=DataSource()),
            ),
        )
