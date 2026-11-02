# Contributing & Branching

Clyde is a monorepo: SNES homebrew (`projects/`, `lib/`), the Go project brain
(`tools/clyde-cli/`), reference docs (`docs/`), and the translation platform
(`platform/`). One branching model and one CI pipeline cover all of it.

## Branch model

```
feature/* ──PR──▶ dev ──PR──▶ staging ──PR──▶ production
                  │            │               │
                  no CI/CD     CI + deploy      CI + deploy (approval gated)
                  (free zone)  → Railway        → Railway
```

| Branch | Role | GitHub Actions |
|---|---|---|
| `feature/*`, `claude/*` | Active work | none (promote via `dev`) |
| `dev` | Integration / default branch | **none** — deliberately CI/CD-free |
| `staging` | Pre-prod; full-stack round-trip | `ci.yml` + `deploy-staging.yml` |
| `production` | Protected release line | `ci.yml` + `deploy-production.yml` (approval) |

GitHub Actions run **only** on `staging` and `production` (and on PRs targeting
them). `dev` is a free integration zone with no CI/CD. The quality gate
therefore runs when promoting `dev → staging`. Railway's native branch
auto-deploy is disabled — GitHub Actions is the single deploy path.

### Flow
1. Branch from `dev` (`feature/<thing>`). Open a PR into `dev` and merge freely
   — no CI runs here.
2. Promote `dev → staging` by PR. **CI runs on this PR** (ruff/format, mypy,
   migrations check, pytest, Go build) and must pass; the staging deploy then
   runs the full stack and round-trip fixtures.
3. Promote `staging → production` by PR. The production environment requires a
   reviewer approval before the deploy job runs.

Never commit straight to `staging` or `production`; both are protected.

## Branch protection (configure in GitHub → Settings → Branches)

For `staging` and `production`:
- Require a pull request before merging (≥1 approval).
- Require status checks to pass: **CI / Python platform** and **CI / Go CLI build**.
- Require branches to be up to date before merging.
- (`production`) Restrict who can push; require linear history.

`dev` is intentionally left without required status checks so work flows freely
into it; keep a PR-before-merge rule if you want review, but do not add CI
checks there.

## Environments & secrets (GitHub → Settings → Environments)

Create `staging` and `production` environments. Add to each:
- Secret `RAILWAY_TOKEN` — a Railway **project token** scoped to that env.
- (optional) Variable `STAGING_HEALTHCHECK_URL` / `PRODUCTION_HEALTHCHECK_URL`
  to enable the post-deploy smoke test.

On `production`, add a **required reviewer** so deploys are approval-gated.

Railway service variables (set in the Railway dashboard, per environment):
`DATABASE_URL`, `REDIS_URL`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`,
`WEBLATE_API_URL`, `WEBLATE_API_TOKEN`.

## Local quality gate

```sh
# platform/
ruff check . && ruff format --check . && mypy romtools && pytest

# tools/clyde-cli/
go build ./... && go vet ./...
```

Run these before opening a PR; CI runs the same commands.
