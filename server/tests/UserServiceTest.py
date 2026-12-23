@Test(TaskTestSetup, {"partition": "tests"})
class UserServiceTest:
    async def test_adds_a_user_to_the_database(self) -> None:
        users = UserService(user_store_service=UserStoreService(data_source=DataSource()))
        first = users.add({"first_name": "Ada", "last_name": "Smith", "home_address": "1 Main St."})
        second = users.add({"first_name": "Bob", "last_name": "Smith", "home_address": "2 Main St."})
        Assert.equals("Ada", first.first_name)
        Assert.is_true(second.id > first.id)
