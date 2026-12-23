from datetime import datetime as datetime
from typing import Annotated


@checked
class TaskInput:
    name: Annotated[str, required, not_empty] = ""
    description: Annotated[str, required, not_empty] = ""
    due_date: str | None = None
