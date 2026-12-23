@Test(TaskTestSetup, {"partition": "tests"})
class ProblemErrorHandlerTest:
    async def test_shows_the_text_of_our_own_errors(self) -> None:
        handler = ProblemErrorHandler()
        Assert.equals("wrong", handler.refuse_input(InputRejected("wrong")).detail)
        Assert.equals("not yours", handler.refuse_access(AccessRefused("not yours")).detail)
        Assert.equals("no user", handler.report_missing_user(UserMissing("no user")).detail)
        Assert.equals("no task", handler.report_missing_task(TaskMissing("no task")).detail)

    async def test_shapes_the_errors_of_the_framework(self) -> None:
        handler = ProblemErrorHandler()
        rules = [{"field": "name", "rule": "NotEmpty"}, {"field": "", "rule": "Checked"}]
        fields = handler.refuse_fields(CheckRejected({"reference": "r1", "violations": rules, "truncated": False}))
        Assert.equals("Missing, empty or of the wrong type: name, the body", fields.detail)
        request = RequestRejected({"reference": "r1", "part": "body", "field": "", "message": "not JSON"})
        Assert.equals("not JSON", handler.refuse_request(request).detail)
        size = handler.refuse_size(BodyTooLarge({"reference": "r1", "limitBytes": 5}))
        Assert.equals("The body has more than 5 bytes", size.detail)
        failure = handler.report_failure(UnexpectedError({"reference": "r1"}))
        Assert.equals("The request failed. Reference: r1", failure.detail)
