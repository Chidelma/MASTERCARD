import os
import shutil
import subprocess
import sys
from pathlib import Path


class RunningApp:
    ROOT: Path = Path(__file__).resolve().parents[2]
    PARTS: tuple[str, ...] = ("client", "server")

    def __init__(self, port: int) -> None:
        self.port: int = port
        self.address: str = f"http://127.0.0.1:{port}"
        self.folder: Path = self.ROOT / "dist" / f"test-app-{port}"
        self.database: Path = self.folder / "data" / "tasks.db"
        self.processes: list[subprocess.Popen[str]] = []

    def start(self) -> None:
        self._copy()
        try:
            self._run(["--k", "serve", "."], "waiting for a frontend")
            self._run(["--kw", "serve", ".", "--no-watch", "--port", str(self.port)], "linked to")
        except Exception:
            self.stop()
            raise

    def stop(self) -> None:
        for process in self.processes:
            process.terminate()
        for process in self.processes:
            process.communicate()

    def _copy(self) -> None:
        shutil.rmtree(self.folder, ignore_errors=True)
        self.folder.mkdir(parents=True)
        for name in self.PARTS:
            shutil.copytree(self.ROOT / name, self.folder / name)
        shutil.copy(self.ROOT / "package.json", self.folder)

    def _run(self, options: list[str], ready: str) -> None:
        command = [sys.executable, str(self.ROOT / "scripts" / "yckr.py"), str(self.database), *options]
        tools = str(self.ROOT / "node_modules" / ".bin")
        process = subprocess.Popen(
            command,
            cwd=self.folder,
            env={**os.environ, "PATH": os.pathsep.join([tools, os.environ["PATH"]])},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.processes.append(process)
        self._wait_for(process, ready)

    def _wait_for(self, process: subprocess.Popen[str], ready: str) -> None:
        output = ""
        while ready not in output:
            line = process.stderr.readline()
            if line == "":
                raise RuntimeError(f"The server stopped: {output}")
            output += line
