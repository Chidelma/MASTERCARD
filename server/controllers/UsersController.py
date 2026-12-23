from typing import Annotated

from models import User


@request_route("/users")
@public
class UsersController:
    user_service: Annotated[UserService, needs]

    @post_route
    @response_status(201)
    def post_user(self, user: Annotated[dict, from_body]) -> User:
        return self.user_service.add(user)
