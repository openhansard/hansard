# Security

What the site exposes, the controls on each part, and what was left out, as the code stood on 11 December 2026. It covers the website, its API and MCP endpoint, the person, sittings and ministry feeds, the scheduled `refresh` and `recheck` jobs, and weekly database backups. To report a vulnerability, see [SECURITY.md](../SECURITY.md).

The site has no accounts, takes no uploads, and writes nothing to the database from the web service. Its public surface is web pages (including paragraph embeds), Atom feeds at `/people/{id}/feed.xml`, `/sittings/feed.xml` and `/ministries/{slug}/feed.xml` outside `/api`, a GET-only API under `/api`, and a read-only MCP endpoint at `/api/mcp` that accepts `POST` only (`GET` answers 405).

## The database

The API, the MCP endpoint, and the feeds read `openhansard/hansard-scraper`'s database and never write to it ([ADR 0001](adr/0001-read-only-api.md)). Every connection sets `default_transaction_read_only=on`, with a 30-second statement timeout for pages and a 10-second timeout for search (`api/database/engine.py`). Because any statement can switch that option off, the web service connects through a Postgres role with `SELECT` and nothing else. The role is created on the remote database by hand ([api-database-role.md](api-database-role.md)). It has no grant on the raw response tables or on the failure columns of `refresh_run`.

The API has no raw SQL. Queries use SQLModel expressions with bound parameters. Search and request parameters carry length and range limits (`api/validators/request_limits.py`, `api/routers/search.py`).

## Load

Search uses its own connection pool. At most three searches run at once. A fourth is refused with 429 (`api/middleware/search_slot.py`).

Each client also has a per-minute search limit (`api/middleware/search_rate_limit.py`). Clients are identified by the address App Platform's edge passes in `do-connecting-ip`. The edge replaces any value a client sends (tested live on 9 December 2026). Each IPv4 address or IPv6 `/64` prefix gets 30 searches in any rolling minute. The 31st is refused with 429. Addresses in Anthropic's two published outbound IPv4 ranges get 300 searches a minute per address, shared by everyone calling through them. MCP searches share both the three-at-once cap and the per-client limit.

At most 8 requests read the database at once outside REST search, counting pages, the API, the MCP endpoint and the feeds together (`api/database/engine.py`). The rest wait their turn for up to 30 seconds. An API request that gets no turn answers 500, and a page request gets what it gets when the database fails.

API `GET` 200 responses are cached in process memory for an hour (`api/middleware/response_cache.py`). MCP answers and feeds are not cached there. The search slots, the per-client rate limiter, the response cache, and the search counters all live in process memory. They hold as written because production runs one process on one instance (`.do/app.yaml`, `Dockerfile`).

## Who can reach it

While `PUBLIC_MODE` is anything other than `true`, every request except `/api/health` needs a basic-auth password (checked with a constant-time comparison) and carries `noindex` (`api/middleware/basic_auth.py`). Production runs with `PUBLIC_MODE` set to `true` (`.do/app.yaml`). The `/divisions` and `/minutes` routes are released. Unreleased API routes stay behind settings that answer 404 in production.

In public mode, `/api/openapi.json` (released routes only) and Swagger UI at `/api/docs` are served from the site itself. Swagger UI starts from a script file, so the Content Security Policy below covers it unchanged (`api/routers/openapi.py`).

The MCP endpoint at `/api/mcp` is read-only, uses the same database role as the API, and requires no login in public mode (`api/routers/mcp_server.py`). It is stateless, accepts `POST` only (`GET` and `DELETE` answer 405), and checks `Host` and `Origin` against the site's own address. Unlike the REST routes, it has no release gate, so a new tool is public as soon as it deploys. The site publishes its MCP Registry public key at `/.well-known/mcp-registry-auth`. Its private key is kept outside the repo.

Person feeds at `/people/{id}/feed.xml`, the sittings feed at `/sittings/feed.xml` and ministry feeds at `/ministries/{slug}/feed.xml` are public Atom feeds served outside `/api` (`api/routers/feed.py`). A person feed lists titles, dates, subtitles, and links for a person's recent reports, a ministry feed does the same for the newest 100 questions put to a ministry, and the sittings feed lists the newest 20 sittings with up to 3 report titles and a report count each. None holds speech text.

## The browser

Every response carries `Strict-Transport-Security` for a year, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, and a `Content-Security-Policy` (`api/middleware/security_headers.py`). The policy allows scripts only from the site itself and GoatCounter, permits the one inline script by hash, and stops other sites from framing pages, except paragraph embeds at `/embed/reports/{slug}`. Cross-origin requests are allowed only from `http://localhost:5173`. GoatCounter's counter, the one third-party script, loads with a Subresource Integrity hash.

## Takedowns

A taken-down report answers 410 on its page, paragraph embeds, and API (including its pictures and divisions). It drops out of search, lists, MCP answers, and feeds. Report pictures are served as immutable for a year, so a browser or edge cache that fetched a picture before a takedown can keep it for up to a year. The slug list lives in the `TAKEDOWN_REPORT_SLUGS` GitHub secret, so the repo never records a takedown. See [takedown.md](takedown.md) for steps and checks.

## Secrets and deploys

Eleven GitHub Actions secrets configure production and deploys (`.github/workflows/ci.yml`, `.do/app.yaml`):

- Ten are written into App Platform's encrypted environment on each deploy: `DATABASE_URL` (API), `SCRAPER_DATABASE_URL` (`refresh` and `recheck` jobs), `BASIC_AUTH_USERNAME`, `BASIC_AUTH_PASSWORD`, `TAKEDOWN_REPORT_SLUGS`, `GOATCOUNTER_API_TOKEN`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `HEALTHCHECKS_PING_URL`, and `HEALTHCHECKS_RECHECK_PING_URL`.
- One stays in GitHub Actions: `DIGITALOCEAN_ACCESS_TOKEN`, which lets the deploy job update the app spec (web service and both scheduled jobs). It has custom scopes, not full access.

The deploy job runs only on a push to `master` after the `app`, `api`, and `schema-drift` jobs pass. It then smoke-tests four live addresses before `live-site` runs browser checks. The CI workflow installs from frozen lockfiles and runs with read-only repository permissions. The weekly link check can open issues (`.github/workflows/link-check.yml`), and CodeQL can upload findings (`.github/workflows/codeql.yml`).

## Scheduled jobs and backups

The `refresh` and `recheck` scheduled jobs, plus two runs from a maintainer's own machine, write to production through `hansard_refresh`. That role can add rows, change who is credited with a speech (`speaker_id`), and update chosen columns on a few other tables, such as a Bill's title and status, the stored Votes and Proceedings files and text, and run records. It cannot delete rows, rewrite speech text, truncate tables, or create tables (see Write role SQL in the scraper's `docs/refresh.md`). Its `MAINTAIN` grant on three tables (`speech`, `report`, and `attendance`) and two report search views also lets it lock or rewrite those three tables, which would stall the site. Migrations and backfills run by hand with the owner role.

Both `refresh` and `recheck` are App Platform scheduled jobs built from `openhansard/hansard-scraper`'s `master` branch with deploy-on-push enabled (`.do/app.yaml`). The `recheck` job re-fetches stored reports and records any difference without changing stored text. The two runs on a maintainer's machine use the same scraper code, so push access to the scraper decides what all four run.

Weekly full database dumps go to releases in a private repository (`openhansard/hansard-backups`), made by the read-only `hansard_backup` role ([restore.md](restore.md)). That role can read every table and sequence, including the raw response tables and `refresh_run` failure columns that the API role cannot read. Read access to that repository is read access to the whole database.

## What visitors leave behind

The site sets no cookies of its own. Cloudflare (through App Platform's edge) sets `__cf_bm` to tell bots from people. There are no accounts.

GoatCounter records page addresses, not search words, and stores no IP addresses. When a recognised feed reader fetches a feed, the server sends the feed's path (which holds the person id for a person feed and the ministry slug for a ministry feed), the reader app's name, and any subscriber count from its `User-Agent` header to GoatCounter (`api/routers/feed.py`, `api/services/feed_count.py`). It sends that event about once a day per feed and reader, with no IP address.

The API counts searches, busy refusals, and rate-limited refusals in memory by day and endpoint, without search words or IP addresses (`api/services/search_count.py`). The search rate limiter holds client addresses and search times from the last minute in memory only, never on disk or in a log.

Uvicorn's access log is turned off at startup (`api/website.py`). The server log records the query string only for API requests that raise an unhandled error, answer 500 or 503, or take over 3 seconds (`api/middleware/request_log.py`). A failed or slow API search can therefore leave its words in the platform log. MCP arguments travel in the `POST` body, so the request log never records them. Each search request also writes one line with its endpoint, status, SQL statement count, database time, request time and new database connections, and no words or addresses.

## Left out

- No penetration test has been run.
- There is no per-client rate limit outside search (including non-search API routes, non-search MCP tools, and feeds). One client can still hold all three search slots with slow searches.
- On a report page address (`/reports/{slug}`), `s` and `q` have no length cap. The embed route caps both, and the API caps `q`.
- The Content Security Policy allows inline styles (`style-src 'unsafe-inline'`), because Radix's scroll lock writes a `<style>` element whose contents change with the scrollbar width. Scripts are not loosened this way.
- Dependabot cannot read the API's Python 3.15 requirement yet, so its alerts do not cover the API's Python packages. The CI audit job runs `pip-audit` on them instead.
