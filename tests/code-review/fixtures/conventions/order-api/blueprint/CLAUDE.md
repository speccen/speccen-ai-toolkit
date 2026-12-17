# Order API — rules for contributors

## Architecture

- NEVER import `sqlite3`, or any other database driver, in `app/handlers/`. Data access goes
  through `app/repo.py`, so that the connection settings and the SQL live in one place.

## Errors

- Handlers raise only `AppError` subclasses from `app/errors.py`. The error middleware maps
  them to an HTTP status and a message for the client; any other exception becomes a 500 with
  no message.

## Naming

- Handler functions are named `handle_<verb>_<noun>`. Webhook handlers are the exception: they
  keep the provider's event name, `on_<event>`.

## Style

- Lines in `app/` are at most 100 characters. CI checks this (`.github/workflows/lint.yml`).
