# Contributing

Open an issue before you write code. I may not review a pull request that was not discussed first.

## Reporting an error in the record

A wrong credit, missing text, or wrong date is not a code change. Use the "Report an error" link beside a speech, or submit the [Report an error form](https://github.com/openhansard/hansard/issues/new?template=report-an-error.yml). See [docs/corrections.md](docs/corrections.md) for what happens next.

## Proposing a change

1. Open an issue explaining what you want to change and why. For a bug, include the page address and what you saw.
2. Wait for my reply before starting work, because I decide whether a change fits the site.
3. Fork the repository, make the change, and open a pull request linked to the issue.

Keep each pull request to one change. Commit subjects follow Conventional Commits, such as `fix: sort search results by date`, under 72 characters.

## Checks

CI runs these on every pull request, so run them locally first.

From `app/`:

```bash
pnpm lint
pnpm exec prettier --check .
pnpm contrast
pnpm test
pnpm build
pnpm size
```

From `api/`:

```bash
uv run ruff check .
uv run ruff format --check .
uv run python scripts/check_style.py
uv run basedpyright
uv run pytest -m "not database"
```

## Conventions and stored data

Code conventions live in [app/CLAUDE.md](app/CLAUDE.md), [app/STYLE.md](app/STYLE.md), [api/CLAUDE.md](api/CLAUDE.md), and [api/STYLE.md](api/STYLE.md). User-facing text follows the Copy section of `app/STYLE.md`, and the site displays every value as the record prints it ([ADR 0006](docs/adr/0006-display-what-the-record-prints.md)).

This site only reads the database ([ADR 0001](docs/adr/0001-read-only-api.md)) and cannot change stored rows. Fixes that need different rows, such as a wrong credit or merged party spellings, belong in [openhansard/hansard-scraper](https://github.com/openhansard/hansard-scraper), where rows change only through a supervised write (see its [CONTRIBUTING.md](https://github.com/openhansard/hansard-scraper/blob/master/CONTRIBUTING.md)). If a change here cleans data on its way out of the database, add a row to the scraper's `docs/data-loss-register.md`.
