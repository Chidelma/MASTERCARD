@Test(TaskTestSetup, {"partition": "tests"})
class CallerServiceTest:
    async def test_reads_the_user_of_the_header(self) -> None:
        Assert.equals(7, self._caller().identify("7"))

    async def test_accepts_only_the_same_user(self) -> None:
        Assert.equals(7, self._caller().require_same("7", "7"))
        Assert.equals("refused", self._other())

    def _other(self) -> str:
        try:
            return str(self._caller().require_same("8", "7"))
        except AccessRefused:
            return "refused"

    def _caller(self) -> CallerService:
        return CallerService(number_service=NumberService())
