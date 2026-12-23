from typing import Annotated

from models import User, UserInput


@service
class UserService:
    user_store_service: Annotated[UserStoreService, needs]

    def add(self, user: Annotated[UserInput, check]) -> User:
        return self.user_store_service.add(user["first_name"], user["last_name"], user["home_address"])
