# Run the tests

This page is for the owner, who runs the suite on the laptop.

The suite uses a database of its own, named by `TEST_DATABASE_URL`. It creates rows, deletes
rows and runs the migrations, so it must never touch the database the catalog is published
from. If that setting is missing, the suite stops before the first test. If the two addresses
match, the suite also stops.

## Before you start

- `DATABASE_URL` is set in `.env`. That is the database the catalog is published from.
- `uv` is installed, and `uv sync` ran once.

## Make the test database, once

Run this from the project root. It reads your existing `DATABASE_URL`, takes off the `-pooler`
part of the host, and creates a second database called `fynd_test` beside the first one:

```bash
uv run python -c "
import psycopg
from fynd.cli import database_url
with psycopg.connect(database_url().replace('-pooler', ''), autocommit=True) as connection:
    connection.execute('CREATE DATABASE fynd_test')
print('made fynd_test')
"
```

If the database is already there, Postgres says `database "fynd_test" already exists` and
nothing changes.

Then put its address in `.env`, on the same host as `DATABASE_URL`, with no `-pooler` and
with `fynd_test` as the name:

```
TEST_DATABASE_URL=postgresql://user:password@host.neon.tech/fynd_test?sslmode=require
```

## Run the suite

```bash
uv run pytest -q
```

The first run creates the tables. Once the database exists, there is nothing more to set
up.

## When it goes wrong

- `There is no TEST_DATABASE_URL`: add the setting to `.env`, as above.
- `TEST_DATABASE_URL and DATABASE_URL are the same address`: change the database name in
  `TEST_DATABASE_URL`. This check is the reason the suite cannot write to the catalog.
- `database "fynd_test" does not exist`: run the command above.

## What the suite leaves behind

Each test writes inside a transaction that is rolled back. The record of a run is committed on
purpose, because the pipeline commits it, and a fixture deletes those rows afterwards. Rows in
`fynd_test` are of no interest to anything else, so a leftover row there costs nothing.
