from HttpCase import HttpCase


class UsersTest(HttpCase):
    USER: dict[str, str] = {"first_name": "John", "last_name": "Doe", "home_address": "123 Main St."}

    def test_create_user(self) -> None:
        status, user = self.api.send("POST", "/users", self.USER)
        self.assertEqual((201, {"id": user["id"], **self.USER}), (status, user))
        self.assertGreater(user["id"], 0)

    def test_create_user_invalid_data(self) -> None:
        for wrong in ("", "  ", None, 5, ["John"]):
            with self.subTest(wrong=wrong):
                answer = self.api.send("POST", "/users", {**self.USER, "first_name": wrong})
                self.assert_problem(422, "input-rejected", answer)
                self.assertIn("first_name", answer[1]["detail"])

    def test_every_field_is_needed(self) -> None:
        for field in self.USER:
            with self.subTest(field=field):
                user = {name: value for name, value in self.USER.items() if name != field}
                self.assert_problem(422, "input-rejected", self.api.send("POST", "/users", user))

    def test_text_that_is_not_json(self) -> None:
        self.assert_problem(400, "request-rejected", self.api.send_text("POST", "/users", "{first_name"))

    def test_a_list_in_place_of_a_user(self) -> None:
        answer = self.api.send("POST", "/users", [self.USER])
        self.assert_problem(422, "input-rejected", answer)
        self.assertIn("the body", answer[1]["detail"])

    def test_a_body_that_is_too_large(self) -> None:
        user = {**self.USER, "home_address": "x" * 70000}
        self.assert_problem(413, "body-too-large", self.api.send("POST", "/users", user))
