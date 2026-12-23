import os
import socket
import unittest

from ApiCalls import ApiCalls
from RunningApp import RunningApp


class HttpCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        address = os.environ.get("TASK_API_ADDRESS")
        if address is None:
            cls.app = RunningApp(cls._free_port())
            cls.app.start()
            cls.addClassCleanup(cls.app.stop)
            address = cls.app.address
        cls.api = ApiCalls(address)

    @staticmethod
    def _free_port() -> int:
        with socket.create_server(("127.0.0.1", 0)) as server:
            return server.getsockname()[1]

    def assert_problem(self, status: int, code: str, answer: tuple[int, object]) -> None:
        self.assertEqual((status, code), (answer[0], answer[1]["code"]), answer)
