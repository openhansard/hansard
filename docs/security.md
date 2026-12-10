# Security

What the site exposes, the controls on each part, and what was left out, covering the website, its API, and the daily refresh job as the code stood on 31 October 2026 (also updated on 9 December 2026). To report a vulnerability, see [SECURITY.md](../SECURITY.md).

The site has no accounts, takes no uploads, and writes nothing to the database. Its public parts are pages, a GET-only API, and a read-only MCP endpoint at `/api/mcp` that takes `POST` requests, plus `GET` from clients on the older protocol, and writes nothing.

## The database

The API reads `openhansard/hansard-scraper`'s database and never writes to it ([ADR 0001](adr/0001-read-only-api.md)). Every connection sets `default_transaction_read_only=on` and a statement timeout of 30 seconds for pages and 10 seconds for search (`api/database/engine.py`). Because any statement can switch that option off, the API connects through a Postgres role with `SELECT` and nothing else, created on the remote database by hand ([api-database-role.md](api-database-role.md)). The role has no grant on the raw response tables or on the failure columns of `refresh_run`.

The API has no raw SQL; queries use SQLModel expressions with bound parameters. Search parameters have length and range limits (`api/routers/search.py`).

## Load

Search uses its own connection pool. At most three searches run at once; a fourth is refused with 429 (`api/middleware/search_slot.py`). Each client, by the address App Platform's edge passes in `do-connecting-ip`, gets 30 searches in any rolling minute; the 31st is refused with 429 (`api/middleware/search_rate_limit.py`). API 200 responses are cached in process memory for an hour (`api/middleware/response_cache.py`).

## Who can reach it

While `PUBLIC_MODE` is anything other than `true`, every page and API call needs a basic-auth password (checked with a constant-time comparison) and carries `noindex`. Production runs with `PUBLIC_MODE` set to `true` (`.do/app.yaml`). In public mode, the API serves `/api/openapi.json` (released routes only) and Swagger UI at `/api/docs`, served from the site itself and started from a script file so the Content Security Policy below covers it unchanged (`api/routers/openapi.py`).

## The browser

Every response carries `Strict-Transport-Security` for a year, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, and a `Content-Security-Policy` (`api/middleware/security_headers.py`). The policy allows scripts only from the site itself and GoatCounter, permits the one inline script by hash, and stops other sites from framing pages, except paragraph embeds at `/embed/reports/{slug}`. Cross-origin requests are allowed only from `http://localhost:5173`. GoatCounter's counter, the one third-party script, loads with a Subresource Integrity hash.

## Takedowns

A taken-down report answers 410 on its page and in the API, and drops out of search and lists. The slug list lives in a GitHub secret, so the repo never records a takedown. See [takedown.md](takedown.md) for steps and checks.

## Secrets and deploys

GitHub Actions secrets hold the two database URLs (API and refresh job), the basic-auth username and password, the takedown list, the GoatCounter API token, the Telegram bot token and chat id, and the Healthchecks ping address. Each deploy writes them into App Platform's encrypted environment. The deploy job runs only on a push to `master` after the `app`, `api`, and `schema-drift` jobs pass, then requests four live addresses. CI installs from frozen lockfiles and runs with read-only repository permissions.

## The refresh job

The daily job writes through `hansard_refresh`. It can insert rows, set `speaker_id` on `speech` and `attendance`, update `refresh_run`, and vacuum three tables, and nothing else (the scraper's `docs/refresh.md`, Write role SQL). It has no `DELETE`, `TRUNCATE`, or `CREATE`, so it cannot change a stored row or run a migration; migrations and backfills run by hand with the owner role. Built as an App Platform scheduled job from the scraper's `master` (`.do/app.yaml`), it deploys on push to that branch, so push access to the scraper decides what it runs.

## What visitors leave behind

The site sets no cookies of its own; Cloudflare sets `__cf_bm` to tell bots from people. There are no accounts. GoatCounter records page addresses, not search words, and stores no IP addresses. The API counts searches by day and endpoint, without the words. The server log records the query string of any request that answers 500 or 503, or takes over 3 seconds (`api/middleware/request_log.py`), so a slow search can leave its words in the platform log.

## Left out

- No penetration test has been run.
- There is no per-client rate limit outside search. One client can hold all three search slots, and `s` and `q` on a report address have no cap.
- The Content Security Policy allows inline styles (`style-src 'unsafe-inline'`), because Radix, sonner, and the theme switch write `<style>` elements whose contents change at run time. Scripts are not loosened this way.
- Dependabot cannot read the API's Python 3.15 requirement yet, so its alerts do not cover the API's Python packages. The CI audit job runs pip-audit on them instead.
