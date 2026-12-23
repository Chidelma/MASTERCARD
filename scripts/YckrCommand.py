import os


class YckrCommand:
    PATHS: dict[str, str] = {"--kw": "KWYCKR_PATH", "--k": "KYCKR_PATH"}

    @staticmethod
    def build(options: list[str]) -> list[str]:
        return ["yckr", *(part for option in options for part in YckrCommand._with_path(option))]

    @staticmethod
    def _with_path(option: str) -> list[str]:
        path = os.environ.get(YckrCommand.PATHS.get(option, ""))
        return [option, f"{option}-path", path] if path else [option]
