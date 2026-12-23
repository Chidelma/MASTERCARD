# Contributing

Thank you for your help.

1. Open an issue first when the change is large.
2. Start a branch from `develop`.
3. Write a test for your change.
4. Run `bun run test`. Run `bun run test:browser` when you change the page.
5. Open a pull request into `develop`. Say what you changed and why.

Do not edit files in `vendor/duvay`. After a change in `ui/`, run `bun run duvay` and commit the result.

## Two rules of KYCKR for Python

- A file in `server/services/` can import only `models`, `typing`, `json`, `os` and `asyncio`. When a service needs another type, such as `datetime`, import it in a model as `from datetime import datetime as datetime`, and write `from models import datetime` in the service.
- Write the end of a long parameter list on the line of the last parameter, not on its own line.
