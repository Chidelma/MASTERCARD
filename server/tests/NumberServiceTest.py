@Test(TaskTestSetup, {"partition": "tests"})
class NumberServiceTest:
    async def test_reads_a_whole_number(self) -> None:
        Assert.equals(42, NumberService().read("task_id", "42"))

    async def test_refuses_a_missing_number(self) -> None:
        error = Assert.throws(lambda: NumberService().read("task_id", None))
        Assert.equals("task_id must be a whole number from 1 to 9007199254740991", str(error))

    @ValueSource(["", "0", "-1", "1.5", "abc", " 1", "٣", "9007199254740992"])
    async def test_refuses_other_text(self, text: str) -> None:
        Assert.throws(lambda: NumberService().read("task_id", text))
