# Clyde Platform

Self-hosted SFC/SNES game-translation platform: extraction → font/tile work →
RE artifacts → translation (Weblate) → reinsertion → `.bps` patch. See the
[technical plan](../docs/content/clyde-technical-plan.md) for the full design.

**Maintained languages: Python, SQL, HTML/HTMX.** Native heavy-lifters (asar,
superfamiconv, flips, Ghidra) are bundled binaries invoked by the worker.

## Services

| Service | What | Entry |
|---|---|---|
| `clyde-web` | Django UI + REST, build orchestration | `Dockerfile.web` |
| `clyde-worker` | Celery: extract/insert/assemble/build | `Dockerfile.worker` |
| `weblate` | TMS (glossary, TM, QA) — upstream image | `docker-compose.yml` |
| `postgres` / `redis` | datastore + broker | Railway plugins |

## Layout

```
clyde/        Django project (settings, celery, urls, wsgi/asgi)
apps/
  catalog/    platform, game, project (1:1 Weblate project)
  strings/    char tables, string/pointer tables, records, fonts
  builds/     build, re_symbol, task, bug + Celery tasks
romtools/     pure-Python ROM ops (tbl, addressing, pointers, checksum, roundtrip)
tests/        pytest suite (romtools + ORM + round-trip guarantee)
```

## Local development

```sh
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

Full stack (web + worker + postgres + redis + weblate):

```sh
docker compose up --build
```

## Quality gate (matches CI)

```sh
ruff check . && ruff format --check .
mypy romtools
python manage.py makemigrations --check --dry-run
pytest
```

The round-trip test (`tests/test_roundtrip.py`) asserts the plan's headline
invariant: **extract → reinsert is byte-identical when translation == source.**

## Deployment

`staging` and `production` branch merges trigger GitHub Actions
(`.github/workflows/deploy-*.yml`) which run `railway up` per service. Railway's
native branch auto-deploy stays **disabled** to avoid double-deploys. Secrets
(`RAILWAY_TOKEN`, `DATABASE_URL`, `REDIS_URL`, Weblate token, `DJANGO_SECRET_KEY`)
are set as GitHub Environment secrets and Railway service variables.
