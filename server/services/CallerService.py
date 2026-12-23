from typing import Annotated


@service
class CallerService:
    _HEADER: str = "RISKRECON-USER-ID"

    number_service: Annotated[NumberService, needs]

    def identify(self, header: str | None) -> int:
        return self.number_service.read(self._HEADER, header)

    def require_same(self, user_id: str, header: str | None) -> int:
        caller = self.number_service.read(self._HEADER, header)
        self._refuse_other(self.number_service.read("user_id", user_id), caller)
        return caller

    def _refuse_other(self, user_id: int, caller: int) -> None:
        if user_id != caller:
            raise AccessRefused("Users may only access their own tasks")
