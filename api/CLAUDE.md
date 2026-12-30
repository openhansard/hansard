# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`api/` is a FastAPI backend for the hansard web app. It reads a Postgres database of Singapore Parliament Hansard records. That database is owned by a separate scraper repo at `openhansard/hansard-scraper`, and the API is **read-only** against it.

## Setup and commands

Python 3.15 is pinned in `api/.python-version` and in `requires-python`. Dependencies are managed with **uv**. Run everything from `api/`.

```bash
# Install dependencies
uv sync

# Run the development server (localhost:8000)
uv run fastapi dev

# Lint (run before every commit)
uv run ruff check .

# Format (run before every commit)
uv run ruff format .

# Type check (fails only on errors not in .basedpyright/baseline.json)
uv run basedpyright
```

Dependencies: `fastapi[standard]`, `sqlmodel`, `pydantic-settings`, `psycopg` (v3), `mcp`.

Ruff config is `[tool.ruff.lint]` in `pyproject.toml`: import order and unused names (`I`, `F`), annotations (`ANN`, with `ANN204` ignored so `__init__` keeps no return type), `RET504`–`RET508`, `BLE001`, `PLR2004` (ignored under `tests/`), `T201`, `T203`, `DTZ003` and `DTZ005`. `../STYLE.md` says why each is on. `ruff format` is the formatter and is enforced. `uv run python scripts/check_style.py` runs in CI too and checks five `STYLE.md` rules ruff has no rule for (comments, list constants, `except` names, exception tuples, nested `def`s).

**Tests.** `api/tests/` holds the pytest suite. Run it from `api/`:

```bash
# Tests that need no database (what CI runs)
uv run pytest -m "not database"

# Every test, including those marked `database`
uv run pytest
```

The no-database run needs Node and `app/node_modules` (run `pnpm install` in `app/`). `tests/test_api_contract.py`, the contract check, starts `node scripts/api-interfaces.ts` in `app/` to list the frontend's response interfaces and compares their field names and nullability with the API's OpenAPI schemas. It does not compare enum values, so a changed enum member passes it.

The tests marked `database` read real rows, so they need the scratch database: a copy of the scraper's schema and data at `postgresql+psycopg://user:password@localhost:5435/hansard_launch`. `tests/conftest.py` sets `DATABASE_URL` to it before any project import and stops the session if `settings.database_url` resolves anywhere else, so no test can reach the database in `api/.env`. The tests marked `speech_rows` read speech rows, which the scratch copy lacks, so they run only when `TEST_DESKTOP_COPY_DATABASE_URL` names the read-only desktop copy at `localhost:5437/hansard_restore_drill`, the one other database the guard accepts, which also skips every other `database` test: `TEST_DESKTOP_COPY_DATABASE_URL=<desktop copy URL> nice -n 10 uv run pytest -m speech_rows`; each also carries `database`, so CI's `-m "not database"` run never sees them. One database test seeds a `refresh_run` row through a separate writable test engine and deletes it; the API code itself never writes. `tests/test_schema_drift.py` also carries the `schema_drift` marker. It selects every column of each model with `LIMIT 0` and reads no rows. The `schema-drift` job in `.github/workflows/ci.yml` builds the scraper master's tables with its `alembic upgrade head` in an empty Postgres 17 with rum, then runs `pytest -m schema_drift`; the `api` job leaves it out because it carries `database`. Do not write new tests unless explicitly asked; the existing ones must pass.

**No pre-commit hooks.** Do not add any without being asked. The only auth is HTTP basic auth in `website.py`, added on 18 October 2026 for the private launch; the API in `main.py` has none. It has been off on the live site since 20 October 2026, because `.do/app.yaml` sets `PUBLIC_MODE` to `true`, and any other value turns it on.

## The database contract

The scraper repo owns the schema and every Alembic migration. This API only reads.

- **No Alembic here.** The API has no migrations and never changes the schema.
- **Read-only role.** The API connects through a read-only Postgres role. Do not write code that inserts, updates or deletes rows.
- **Own models.** The API declares its own SQLModel classes, one per table it reads, once endpoints exist. It does not import the scraper's models.
- **Tables owned by the scraper:** `hansard_website_response`, `report`, `speech`, `hansard_sitting_date_response`, `sitting`, `attendance`, `speaker`, `person`, `personnamespelling`, `person_redirect`, `partyaffiliation`, `refresh_run`, `report_asker`, `report_asker_repeat`, `report_link`, `bill`, `billreport`, `act`, `acthistoryentry`, `billkey`, `billreportspeaker`, `billstageline`, `attendance_office`, `office_printed_range`, `report_put_to`, `ministry`, `office_title_ministry`, `ministry_see_also`, `report_participant`, `attached_file`, `attached_file_pointer`, `division`, `division_vote`, `division_party_count`, `minutes`, `minutes_division`, `minutes_recorded_dissent`, `recorded_dissent`, `recorded_dissent_member`, `minutes_attendance_office`, `leave_period`, `leave_period_printing`, `seat_holding`, `legislative_assembly`, `report_picture`, `select_committee_report`, `select_committee_report_bill`, `repealedactentry`, `report_recheck`, `put_forward`, `budget_report`, `budget_line`, `amendment`, `amendment_person`, `motion_result`. The scraper's `CLAUDE.md` describes them. `leave_period`, `leave_period_printing` and `seat_holding` hold leave periods and seat history; they exist once the scraper's migration `e3b7c1d94a62` and the API read grant are applied, and only the unreleased endpoints and, while `IS_LEAVE_ENDPOINTS_ENABLED` is on, `GET /sittings/{sitting_date}` read the leave tables. `report_picture` holds the pictures the record prints inside reports; it comes from the scraper's migration `79cd2ef32c09`, and `docs/api-database-role.md` has its grant. `select_committee_report` and `select_committee_report_bill` hold the Select Committee reports Parliament's online list gives and the Bills each is linked to; they come from the scraper's migration `f5d2b8a7c316`, and `hansard_api` needs `SELECT` on both before this ships. A page that carries a Bill reads them, so a database without the tables or the grant fails every report page of a Bill debate and every Act page with a Bill. `refresh_run` holds one row per daily refresh; `GET /refresh` and the `attribution` field of `GET /coverage` read the latest `SUCCEEDED` row and answer as if the table were empty while the table or the API role's `SELECT` grant is missing. `report_asker_repeat` holds one row for each report where a repeated question counts (scraper migration `c9e3a7d5f2b8`, ADR 0024 in the scraper). `CRUDReportAsker.get_all_report_ids_by_membership_ids` skips a credit with a row there, which fixes the questions asked count and list, and the report page reads the rows for each asker's `repeat_of` and for `continued_reports`. A database without the table or the API role's `SELECT` grant (`docs/api-database-role.md`) fails the person page's counts and every parliamentary question's report page. `budget_report` and `budget_line` hold the reports of each year's Budget and the head votes and totals they print (scraper migration `1537cdb1440d`). `GET /budgets/{financial_year}`, `GET /budgets/{financial_year}/heads/{head_code}`, the page preview and page text of `/budgets/{year}` and of one head, and the sitemap read them, and `GET /reports/{report_slug}` reads `budget_report` for a Budget report or Supply Bill reading. `GET /offices/ministries/{ministry_slug}` reads `budget_report` for the ministry page's Budget debates tab. On a database without the tables or the API role's `SELECT` grant (`docs/api-database-role.md`), the endpoint fails, a crawler gets a 503 for a Budget page, those report pages and every ministry page fail, and every sitemap file fails, because they are all built in one pass. `person_redirect` holds one row per person id that a stage 9 merge in the scraper removed (scraper migration `b5e8d2c4a7f1`). Only the old person address redirect reads it, and a database without the table or the API role's column grant (`docs/api-database-role.md`) answers that address 404, as before. `report_recheck` holds one row each time the scraper's nightly recheck job fetches a stored report again and compares it with Parliament's copy. The report page reads its `report_id`, `fetched_content_hash`, `checked_at` and `outcome`, never `fetched_content`, and a database without the API role's column grant (`docs/api-database-role.md`) fails every report page. `report_search`, `report_search_fact` and `report_search_word` are materialized views (scraper migrations `d4a91c7e5b28`, `f8a4c2e19b37`, `a7c3e5f1b92d` and `b6e1d9a4c0f2`): one search vector and length per report, one narrow row per report with its length, sitting date, title, title vector, Parliament number and report type, and each word's report count, ascending `report_ids`, and `mention_counts`. Only `GET /search/report-matches` reads them, and the nightly refresh rebuilds them (a supervised write refreshes them too). A word's candidate reports and mention counts come from its `report_search_word` row, and those reports' length, date and title from `report_search_fact`. A search with a Parliament, date range, report type, `ministry`, `act` or `asked_by` filter first cuts `report_search_fact` by those filters and the takedown list in a `MATERIALIZED` CTE, keeps only the word rows' report ids that the CTE holds before the `GROUP BY`, and reads the report count and mean length from the fact view; an unfiltered search skips the CTE. Every statement of those searches, sorted or counted, takes that path, and the relevance one counts with `count(*) OVER ()` unless a wildcard group is joined by OR, which keeps the totals on `report_search` and the count statement. `report_search_word_mask` is an ordinary table the scraper rebuilds in its nightly refresh and empties before a supervised write (migration `d7e2a9c4f1b6`): for each lexeme of 3,000 reports or more, those reports' ids and four `bigint[]` halves of two 128-bit masks; only a quoted phrase alone on `GET /search/report-matches` reads it, through `_get_report_ids_that_may_hold_phrase`, and a database without the table or the API role's `SELECT` grant (`docs/api-database-role.md`) fails that search, `hansard_api` needs the grant before this ships. `report_search_wildcard_word` is a materialized view of each word that appears in a report's text or title with the reports where it stands plain (`clean_ids`) and beside a mark (`other_ids`), from scraper migration `b3d7e1f90a26`; a wildcard word the view answers reads it, with or without a filter, when it is the only required word, nothing is left out and the other words are plain, and the root's reports do not mostly hold it beside a mark and no word of the root fails the wildcard's prefilter on its own, and no other search does (`hansard_api` needs `SELECT` on it; `docs/api-database-role.md`). Any other wildcard group reads `report_search`. A search with `person_id` reads `report_search` as before. The word row lists every report that holds the word, so the earlier plan that probed each one before a filter cut the list ran a narrow date range several times slower and timed out a broad word with a Ministry filter; a plan that filters the word rows through a join, not a CTE, hit a nested loop on a one-day range.
- **A schema change is a scraper change.** If an endpoint needs a column that does not exist, make the change in the scraper repo, then update the matching model here.

## Architecture

**Request flow:** `routers/` → `services/` → `crud/` → `database/`

`ARCHITECTURE.md` is the module catalogue: what each module under `api/` holds and how each endpoint behaves. Claude Code does not load it on its own, and it is too long to read whole, so search it for the module path or the endpoint. Before you place a new module, find its nearest sibling there, and add the new module's row or endpoint's note there, not here. CI fails when this file, or a file it imports, passes 150,000 characters (`scripts/check_claude_md_size.py`), because Claude Code cuts the end of a longer one.

The layer table below is the full design.

| Layer | Responsibility | Forbidden |
|---|---|---|
| `routers/` | Route handlers. Validate input, call one service function, return the result. | Business logic, calling `crud/` or `database/` directly |
| `database/` | The engine and the SQLModel classes for tables the API reads. | Logic of any kind, importing the scraper's models |
| `settings.py` | All env-based configuration. | Reading `os.environ` elsewhere |
| `main.py` | App construction, router mounting. | Business logic |
| `services/` | Business logic. Module-level functions, one file per domain. | Raw SQL, session handling beyond what a router passes in |
| `crud/` | Database reads through SQLModel sessions. Class-based, one class per table. | Business logic, HTTP calls, writes |
| `schemas/` | Pydantic request and response models. | Database access, logic |
| `exceptions/` | Custom exception hierarchy. `base.py` defines the base types. | Exceptions that take arguments |
| `utils/` | Pure functions with no side effects that more than one module calls; a module's private pure helpers stay beside it (R53). Any layer may import from here. | Database access, HTTP calls, importing from layers above |
| `validators/` | Input validation called from routers or services. | Session use, I/O |
| `middleware/` | Request-path middleware registered in `main.py`, and concerns that compose calls across gateways or services. | Single-service logic |
| `gateway/` | Thin wrappers around one external service each. | Interpreting failures, business logic |

Notes on the layers that matter now:

- **Routers** call one service function and return. A router never calls `crud/` or `database/` directly. The MCP tools in `routers/mcp_server.py` follow the same rule.
- **Terminology.** A row of the `speaker` table is a Membership everywhere outside `database/`: `CRUDMembership`, `membership_ids`, `membership_id_to_person`. The raw name on a speech is `speaker_label`.
- **Indexes are the launch gate.** `docs/required-indexes.md` is the register of every index the API's queries need, with the scraper migration that builds each one and the endpoints that read it. A new index's plan goes in its commit body, not the register. Every index in the register is live on production (checked 11 December 2026). A server that runs those migrations needs the `rum` extension installed (`postgresql-17-rum` on Debian). Without the indexes the queries are sequential scans, and the speech full-text search exceeds the statement timeout and answers `503 search.timed_out`. The index `ix_speech_transcript_tsv_sitting_date_rum` and the column `speech.sitting_date` came with scraper migration `c93f77e499cc`, on production since 18 October 2026. The `Speech` model reads that column and word search orders and filters by it, so this API cannot run against a database without that migration: every statement that selects a speech would fail. The `Speech` model also reads `speech.report_type`, from scraper migration `82478ba59541`, so the API cannot run without it. Scraper migration `6b3a29f6f809`, on production since 21 October 2026, gave `ix_speech_speaker_id` and `ix_attendance_speaker_id` `INCLUDE` columns and added `ix_report_id_parliament_number`, so the person page's reads are index-only scans. The API runs without it, but heavy members' pages read thousands of heap pages each. The `ReportAsker` model reads the table `report_asker`, from scraper migration `52f4f7b77f1f`, so a parliamentary question's report page fails on a database without it. The tables behind the newer endpoints share one section of the register, and their indexes are on production too.
- **`crud/` is read-only here.** The rules in `STYLE.md` about CRUD writes stay in the guide, but this API has no write path.
- **Raw SQL** is limited to the database tests (seeding and reading `refresh_run`, the read-only write checks, the `SHOW statement_timeout` check and the phrase search test's truth query). Everything else goes through SQLModel.
- **`basedpyright` is the type checker; do not run `mypy`.** `ruff` covers lint and format. `uv run basedpyright` runs in CI in `standard` mode (`[tool.basedpyright]` in `pyproject.toml`), against `.basedpyright/baseline.json`, which holds the 226 errors present when the check was added (mostly SQLModel typing, such as `.desc()` on a datetime column). CI fails on an error not in the baseline. After you fix baselined errors, run `uv run basedpyright --writebaseline` and commit the smaller file. Never run it to hide a new error.

## Environment variables

`settings.py` is the authoritative inventory of every setting and its type. Settings are read with `pydantic-settings`.

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | Postgres connection string for the read-only role. |
| `BASIC_AUTH_USERNAME`, `BASIC_AUTH_PASSWORD` | `website.py` only. Required unless `PUBLIC_MODE` is true: the site does not start without them. |
| `PUBLIC_MODE` | Only `true` (any case) turns basic auth and the noindex header off in `website.py`, and in `main.py` turns FastAPI's own `/docs`, `/redoc` and `/openapi.json` (every route) off and the public ones on: `/openapi.json` with only the released routes and a vendored Swagger UI at `/docs` (`routers/openapi.py`, `services/openapi.py`, `static/`); anything else, or unset, keeps FastAPI's own on. |
| `IS_UNRELEASED_ENDPOINTS_ENABLED` | Optional, off unless set to `true`. Turns on every endpoint whose router depends on `validate_can_read_unreleased_endpoint`; off, each answers 404 `endpoint.not_found`. The routes stay in the app, so the API contract test still covers them. A change needs a restart. The leave, report link and attached file endpoints are not behind it (see the next row). Today only `GET /seats` is behind it. `GET /acts`, `GET /acts/{sso_code}`, `GET /divisions`, `GET /people/{person_id}/bills`, `GET /people/{person_id}/printed-ranges`, `GET /offices/ministries`, `GET /offices/ministries/{ministry_slug}` and the `act` parameter of `GET /search/speeches` are not. The page previews and the `noindex` tag of the Act pages do not read the setting. |
| `IS_LEAVE_ENDPOINTS_ENABLED`, `IS_REPORT_LINK_ENDPOINTS_ENABLED`, `IS_ATTACHED_FILE_ENDPOINTS_ENABLED` | Optional, each off unless set to `true`. One per release stream (Royce, 30 Nov 2026): the first turns on `GET /people/{person_id}/leave-periods`, `GET /leave-periods/latest-sitting` and the `leave_note` of each absent row in `GET /sittings/{sitting_date}`, the second `GET /reports/{report_slug}/links`, the third `GET /reports/{report_slug}/attached-files` and `GET /sittings/{sitting_date}/attached-files`. Off, each of those routes answers 404 `endpoint.not_found`, and every `leave_note` is null. A change needs a restart. |
| `IS_DIVISION_QUESTION_ENABLED` | Optional, off unless set to `true`. Its own release stream, like the row above: on, each row of `GET /divisions`, the one-division answer and each entry of a report's `divisions` carry `question`; off, `question` is null on every one, and the site shows no question line. A change needs a restart. |
| `IS_DIVISION_ENDPOINT_ENABLED`, `IS_MINUTES_ENDPOINT_ENABLED` | Optional, each off unless set to `true`. The first turns on `GET /divisions/{report_slug}/{division_number}`, the second `GET /minutes`. Off, each answers 404 `endpoint.not_found` and is left out of the public schema. A change needs a restart. |
| `FRONTEND_DIST_PATH` | `website.py` only. The built frontend; the `Dockerfile` sets it. |
| `TAKEDOWN_REPORT_SLUGS` | Optional. Report slugs separated by commas; each listed report answers 410 and drops out of every list. A secret, because the repo is public. See `docs/takedown.md`. |
| `GOATCOUNTER_SITE_URL`, `GOATCOUNTER_API_TOKEN` | Optional. The GoatCounter site's origin, such as `https://example.goatcounter.com`, and an API token. Preview-bot and feed reader fetches are sent only while both are set. While the site origin is unset, the `/about/policies` text leaves out its GoatCounter paragraphs. |
| `CONTACT_EMAIL` | Optional. The contact address the `/about`, `/about/coverage` and `/about/policies` page text prints, the runtime twin of the app's build-time `VITE_CONTACT_EMAIL`; `.do/app.yaml` sets both. While unset, the lines that name it are left out. |
| `SITE_URL` | Optional. The site's origin, such as `https://example.sg`, for the `og:url` preview tag and the canonical link, which drops the query, and for the absolute URLs of the sitemap and the feeds; the tags and the feed links are left out, and the sitemap and the feeds answer 404, while unset. |

Never put a secret in code or in an example env file.

## Style docs

- **`STYLE.md`** is the resident summary of the coding rules. Follow it when writing or reviewing code. It covers naming, layers, control flow and failure, types and data, the HTTP surface, and comments.
- **`STYLE-RULINGS.md`** is the append-only log of numbered rulings (R1 onward) behind `STYLE.md`. Where the two disagree, the ruling governs. A new convention is recorded there first and propagated to `STYLE.md` in the same commit.

Rules that bite most often:

- Spell names out in full, with `is_` on every boolean (`STYLE.md`, Naming).
- No comments or docstrings, apart from the three licensed shapes (`STYLE.md`, Comments, diffs and deploys).
- Attempt the operation and catch the failure outside `validators/` (`STYLE.md`, Control flow and failure).
- Annotate every signature, but never the return type of `__init__` (`STYLE.md`, Types and data).
- Build only what the current change needs (`STYLE.md`, Layers).

## Git

- Commit straight to `master`. Do not create branches.
- Conventional Commits: `feat:`, `fix:`, `chore:`, `refactor:`, `docs:` followed by a short description.
- No attribution trailers or co-author lines in commits.
- Run `uv run ruff check .` and `uv run ruff format .` before every commit, and confirm `uv run fastapi dev` starts without errors.

@STYLE.md
