import json
import urllib.error
import urllib.request


class ApiCalls:
    HEADER: str = "RISKRECON-USER-ID"
    TIMEOUT_SECONDS: int = 30

    def __init__(self, address: str) -> None:
        self.address: str = address

    def send(self, method: str, path: str, body: object = None, caller: object = None) -> tuple[int, object]:
        text = None if body is None else json.dumps(body)
        return self.send_text(method, path, text, caller)

    def send_text(self, method: str, path: str, text: str | None, caller: object = None) -> tuple[int, object]:
        headers = {"Content-Type": "application/json"}
        if caller is not None:
            headers[self.HEADER] = str(caller)
        data = None if text is None else text.encode()
        request = urllib.request.Request(self.address + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=self.TIMEOUT_SECONDS) as answer:
                return answer.status, self._read(answer.read())
        except urllib.error.HTTPError as error:
            with error:
                return error.code, self._read(error.read())

    def add_user(self) -> int:
        body = {"first_name": "John", "last_name": "Doe", "home_address": "123 Main St."}
        return self.send("POST", "/users", body)[1]["id"]

    def _read(self, body: bytes) -> object:
        try:
            return json.loads(body) if body else None
        except ValueError:
            return body.decode()
