@Test(TaskTestSetup, {"partition": "tests"})
class DueDateServiceTest:
    async def test_reads_dates(self) -> None:
        Assert.equals("2001-12-20T01:02:00", DueDateService().read("2001-12-20T01:02:00"))
        Assert.equals("2001-12-20T00:00:00", DueDateService().read("2001-12-20"))
        Assert.equals(None, DueDateService().read(None))

    @ValueSource(["", "tomorrow", "2001-13-01", 5])
    async def test_refuses_other_values(self, value: object) -> None:
        error = Assert.throws(lambda: DueDateService().read(value))
        Assert.equals("due_date must be a date and time, such as 2026-01-31T09:30:00", str(error))
