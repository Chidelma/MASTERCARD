from typing import Annotated


@checked
class UserInput:
    first_name: Annotated[str, required, not_empty] = ""
    last_name: Annotated[str, required, not_empty] = ""
    home_address: Annotated[str, required, not_empty] = ""
