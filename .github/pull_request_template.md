## What & why

<!-- One or two sentences. Link issues/tasks. -->

## Target branch

- [ ] `dev` (feature work)
- [ ] `staging` (promote dev → pre-prod deploy)
- [ ] `production` (promote staging → release; approval-gated)

## Checklist

- [ ] CI green (ruff/format, mypy, pytest; Go build/vet)
- [ ] `python manage.py makemigrations --check` clean (no missing migrations)
- [ ] Docs updated if behavior/config changed
- [ ] No ROMs, secrets, or build artifacts committed
