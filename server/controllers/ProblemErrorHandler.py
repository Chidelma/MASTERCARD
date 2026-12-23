from models import Problem


@error_handler
class ProblemErrorHandler:
    _BODY: dict[str, str] = {"": "the body"}
    _INPUT_REJECTED: str = "input-rejected"

    @handles_error
    @response_status(422)
    def refuse_input(self, error: InputRejected) -> Problem:
        return Problem(self._INPUT_REJECTED, str(error))

    @handles_error
    def refuse_fields(self, error: CheckRejected) -> Problem:
        return Problem(self._INPUT_REJECTED, self._fields(error.violations))

    @handles_error
    @response_status(403)
    def refuse_access(self, error: AccessRefused) -> Problem:
        return Problem("access-refused", str(error))

    @handles_error
    @response_status(404)
    def report_missing_user(self, error: UserMissing) -> Problem:
        return Problem("user-missing", str(error))

    @handles_error
    @response_status(404)
    def report_missing_task(self, error: TaskMissing) -> Problem:
        return Problem("task-missing", str(error))

    @handles_error
    def refuse_request(self, error: RequestRejected) -> Problem:
        return Problem("request-rejected", error.message)

    @handles_error
    def refuse_size(self, error: BodyTooLarge) -> Problem:
        return Problem("body-too-large", f"The body has more than {error.limit_bytes} bytes")

    @handles_error
    def report_failure(self, error: UnexpectedError) -> Problem:
        return Problem("unexpected-error", f"The request failed. Reference: {error.reference}")

    def _fields(self, violations: list[BrokenRule]) -> str:
        names = sorted({self._BODY.get(violation.field, violation.field) for violation in violations})
        return f"Missing, empty or of the wrong type: {', '.join(names)}"
