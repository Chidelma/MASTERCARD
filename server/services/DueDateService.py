from typing import Any

from models import datetime


@service
class DueDateService:
    _RULE: str = "due_date must be a date and time, such as 2026-01-31T09:30:00"

    def read(self, value: Any) -> str | None:
        return self._read_with({str: self._date_text, type(None): self._no_date}, value)

    def _read_with(self, readers: dict[type, Any], value: Any) -> str | None:
        try:
            return readers[type(value)](value)
        except (KeyError, ValueError) as error:
            raise InputRejected(self._RULE) from error

    def _date_text(self, text: str) -> str:
        return datetime.fromisoformat(text).isoformat()

    def _no_date(self, _: None) -> None:
        return None
