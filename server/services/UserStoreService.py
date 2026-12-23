from typing import Annotated

from models import User


@service
class UserStoreService:
    _ADD: str = """INSERT INTO users (first_name, last_name, home_address) VALUES (?, ?, ?)
        RETURNING id, first_name, last_name, home_address"""

    data_source: Annotated[DataSource, needs]

    def add(self, first_name: str, last_name: str, home_address: str) -> User:
        rows = self.data_source.query(self._ADD, [first_name, last_name, home_address])
        return User(**rows[0])
