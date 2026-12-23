from HttpCase import HttpCase


class UnknownUserTest(HttpCase):
    TASK: dict[str, str] = {"name": "Ghost", "description": "Nobody owns this"}

    def test_a_task_for_an_unknown_user_answers_404(self) -> None:
        status, _ = self.api.send("POST", "/tasks", self.TASK, 987654)
        self.assertEqual(404, status)

    def test_a_task_for_an_unknown_user_is_not_kept(self) -> None:
        self.api.send("POST", "/tasks", self.TASK, 987654)
        self.assertEqual((200, []), self.api.send("GET", "/tasks", None, 987654))
