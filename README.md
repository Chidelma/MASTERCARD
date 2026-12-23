# MASTERCARD

This project is a small API for users and their tasks, with one page in the browser. A user can add, list, change and delete only their own tasks.

It began as a job exercise. Today it is also an example of an app on two frameworks: [KYCKR](https://github.com/d31ma/KYCKR) runs the API (Python) and [KWYCKR](https://github.com/d31ma/KWYCKR) builds the page. The page uses [DuVay](https://github.com/d31ma/DUVAY) components. The data is in one SQLite file.

The first version used FastAPI and PostgreSQL. It is in the git history, up to commit `0dd3782`.

## Install

You need:

- Python 3.12 or newer. The API uses no Python packages.
- [Bun](https://bun.sh/) 1.4 or newer, and Node.js, for the page
- Three programs, built from the `develop` branch of their projects, because there is no release with these features yet:
  - `yckr`, the launcher, from [YCKR](https://github.com/d31ma/YCKR): `cargo build --release --locked -p yckr --bin yckr`
  - `kwyckr` from [KWYCKR](https://github.com/d31ma/KWYCKR): `cargo build --release --locked -p kwyckr-cli`
  - `kyckr` from [KYCKR](https://github.com/d31ma/KYCKR): `cargo build --release --locked -p kyckr-cli --bin kyckr --features shipped`

Put `yckr` on your `PATH`. Tell the scripts of this project where the other two files are:

```bash
export KWYCKR_PATH=/path/to/kwyckr KYCKR_PATH=/path/to/kyckr
```

```bash
bun install
```

## Run

```bash
bun run start
```

Open <http://127.0.0.1:8080>. The first start makes the file `data/tasks.db`. Your data stays there after a restart.

There is no database password. The start script sets the one setting, `TASK_DATABASE`. [.env.example](.env.example) shows a sample value for when you call `yckr` yourself.

> **There is no sign-in.** The API trusts the `RISKRECON-USER-ID` header. Everyone who can reach the server can write any user number there and act as that user. The exercise says that another service checks the user first and then sets this header. The server listens only on your own computer (`127.0.0.1`). Put a sign-in in front of it before you open it to a network.

## Use the API

| Route | What it does | Answer |
| --- | --- | --- |
| `POST /users` | makes a user | `201` and the user |
| `POST /tasks` | adds a task | `201` and the task |
| `GET /tasks` | lists your tasks, the oldest first | `200` and a list |
| `GET /tasks/{user_id}` | does the same; the number must be your own | `200` and a list |
| `PUT /tasks/{task_id}` | replaces the name, the description and the due date | `200` and the task |
| `DELETE /tasks/{task_id}` | deletes a task | `204` |

Every `/tasks` route needs the header `RISKRECON-USER-ID` with your user number.

```bash
curl -H 'content-type: application/json' -d '{"first_name":"Ada","last_name":"Smith","home_address":"1 Main St."}' http://127.0.0.1:8080/users
```

```bash
curl -H 'content-type: application/json' -H 'RISKRECON-USER-ID: 1' -d '{"name":"Call the bank","description":"Ask about the card","due_date":"2030-01-02T09:30:00"}' http://127.0.0.1:8080/tasks
```

A user has `first_name`, `last_name` and `home_address`. All three are needed. A task has a `name` and a `description`, which are needed, and a `due_date` (ISO date and time), which may be missing or `null`. A deleted task stays in the database with a mark, but no route shows it.

### Errors

An error answer has a `code` and a `detail`.

| Status | When |
| --- | --- |
| `400` | the body is not JSON |
| `403` | you ask for the tasks of another user |
| `404` | you have no task with this number, or a new task names a user that does not exist |
| `413` | the body is larger than 64 KiB |
| `422` | a value or the header is missing or wrong |
| `500` | the server failed, for example because the database file is damaged |

## Test

```bash
bun run test
```

This tests the scripts, the page and the API. Then it starts the app with an empty SQLite file and calls every route.

The browser test needs Chromium once:

```bash
bunx playwright install chromium
```

```bash
bun run test:browser
```

## Project layout

| Path | Content |
| --- | --- |
| `server/` | controllers, services, models, errors and tests of the API |
| `client/` | the page, its components and its service |
| `database/schema.sql` | the tables for users and tasks |
| `tests/` | tests of the scripts and tests that use the running app |
| `vendor/duvay/`, `ui/` | the DuVay source and the copied `w-alert` component |
| `scripts/yckr.py` | makes the SQLite file and calls `yckr` with your local builds |
| `scripts/duvay.mjs` | builds the DuVay files in `client/shared/assets/duvay` (`bun run duvay`) |

## State

This is a finished exercise, not a product.

- All six routes and the page work and have tests. The tests ran on macOS only.
- The GitHub workflow tests only the database script and the DuVay files. It cannot test the API or the page until the three programs above have a release.
- There is no sign-in, no release and no deployment.
- The page opens the list of any user number, also when that user does not exist. The list is then empty, and adding a task gives the error `404`.
- A change of `database/schema.sql` does not change a database file that exists already.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md).

## Licence

[MIT](LICENSE). DuVay has its own MIT licence in `vendor/duvay/LICENSE`.

The start code of the exercise (the first FastAPI version in the git history) came from the company that gave the exercise, Mastercard.
