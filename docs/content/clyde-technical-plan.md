---
title: "Clyde — Technical Plan"
date: 2026-06-20
status: design
---

> **Purpose:** Unified self-hosted Linux platform for SFC/SNES game
> translation; first corpus = ~20 Koei strategy titles, then any SFC title,
> then other platforms.
>
> **Stack:** Python (Django + Celery) · PostgreSQL · Redis · HTMX · Weblate
> **Bundled binaries:** asar, superfamiconv, flips, Ghidra+PyGhidra
> **Host:** Railway · **CI:** GitHub Actions (deploy on `staging` / `production`)
> **Canonical string key:** `{platform}.{game}.{table}.{record:04d}.{field}`

## Key decisions
- Python is the single maintained language (Weblate forces it; ROMs are tiny so
  compiled langs add cost, not value).
- Clyde owns its own Postgres tables; integrates with Weblate via REST API +
  webhooks, not shared tables.
- ROMs are transient build inputs (hash-referenced); the platform stores only
  strings, RE artifacts, and `.bps` patches.
- Model titles across platforms to maximize translation-memory reuse.

## 1. Scope
One deployable stack for the whole SFC translation pipeline: extraction →
font/tile work → RE artifacts → translation (Weblate) → reinsertion → patch.
Each game is a **project**. One PostgreSQL instance holds config, task/bug
tracking, a code/RE index, and game strings.

## 2. Language strategy
Weblate is Django, so Python is fixed. Make Python the only maintained
language; ROMs are ≤6 MB so the work is I/O-trivial. Native heavy-lifters are
invoked as subprocess binaries, not maintained code. **Maintained languages:
Python, SQL, HTML/HTMX.**

## 3. Architecture
- **clyde-web** — Django: projects/games, tasks/bugs, RE index, build
  orchestration, UI; calls Weblate via REST + webhooks.
- **weblate** — TMS: glossary, translation memory, QA, optional MT.
- **clyde-worker** — Celery image with asar, superfamiconv, flips,
  Ghidra+PyGhidra; runs extract/insert/assemble/build.
- **postgres** — Weblate schema + Clyde schema (same server, separate tables).
- **redis** — cache + broker.

**Round-trip:** ROM → extractor (`.tbl` + pointer tables) → source string file
(JSON, stable keys) → Weblate (translate + glossary + TM + QA) → translated
file → inserter (repoint, expand, VWF via asar, CHR via superfamiconv, fix
checksum) → patched ROM → flips → `.bps`.

## 4. Data model (Clyde-owned tables)
`platform`, `game`, `project`, `char_table`/`tbl_entry`, `string_table`,
`string_record`, `pointer_table`, `font_asset`, `re_symbol` (optional pgvector
embedding later), `build`, `task`, `bug`. Key scheme:
`{platform}.{game}.{table}.{record:04d}.{field}`.

## 7. CI boundary
**Automated:** extraction, source-file gen, reinsertion, asar, superfamiconv,
checksum, flips, validation. **Manual (off-platform):** dynamic RE in Mesen 2 /
bsnes-plus; outputs committed back as reproducible inputs.

## 8. Repo & branching
`dev` (active integration; **no CI/CD** — a free zone) → `staging` (CI gate +
full-stack deploy; end-to-end round-trip tests on fixtures) → `production`
(protected; merge triggers GitHub Actions deploy). Per-game string repos are
separate from the app monorepo.
See [CONTRIBUTING.md](https://github.com/chrisgliddon/clyde/blob/main/CONTRIBUTING.md).

## 9. CI/CD (GitHub Actions + Railway)
- GitHub Actions run only on `staging`/`production` and PRs targeting them:
  `ruff`/format, `mypy`, `pytest` incl. round-trip fixture test. `dev` has none.
- Worker image built with full toolchain.
- `staging` / `production` merge → Actions authenticates with `RAILWAY_TOKEN` →
  `railway up` per service → migrate → smoke test. Railway native auto-deploy
  stays disabled to avoid double-deploys.

## 10. Railway topology
clyde-web / clyde-worker / weblate as separate services from Dockerfiles;
managed PostgreSQL + Redis plugins; persistent volumes for Git repos + ROM
working dirs; secrets = `RAILWAY_TOKEN` (GitHub), `DATABASE_URL`, `REDIS_URL`,
Weblate API token, Django `SECRET_KEY`. ROMs transient, hash-referenced.

## 11. Phases
1. **MVP — one game E2E** (native_65816 title).
2. **Generalize** extractor/inserter over table defs; HTMX UI.
3. **Corpus features** — multi-platform Weblate taxonomy, seeded TMX/glossary,
   `re_symbol` pgvector index, ROM expansion + VWF.
4. **Harden + expand** — staging round-trip suite across ~20 titles; open the
   model to non-Koei SFC, then other platforms.
