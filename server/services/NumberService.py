@service
class NumberService:
    _DIGITS: frozenset[str] = frozenset("0123456789")
    _LARGEST: int = 9007199254740991
    _LONGEST: int = 16

    def read(self, field: str, text: str | None) -> int:
        written = str(text)
        self._require_length(field, len(written))
        self._require_digits(field, written)
        number = int(written)
        self._require_range(field, number)
        return number

    def _require_length(self, field: str, length: int) -> None:
        if not 0 < length <= self._LONGEST:
            raise self._refusal(field)

    def _require_digits(self, field: str, written: str) -> None:
        if not self._DIGITS.issuperset(written):
            raise self._refusal(field)

    def _require_range(self, field: str, number: int) -> None:
        if not 0 < number <= self._LARGEST:
            raise self._refusal(field)

    def _refusal(self, field: str) -> InputRejected:
        return InputRejected(f"{field} must be a whole number from 1 to {self._LARGEST}")
