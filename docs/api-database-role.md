# The API's read-only database role

ADR 0001 says the API connects through a Postgres role that can only `SELECT`. This file holds the SQL that creates that role. Royce runs it on the remote database with the owner role. The build never runs it.

Until the role exists, the API's only guard is the `default_transaction_read_only=on` connection option in `api/database/engine.py`, and any statement can switch that option off. The role makes the database itself refuse a write.

## Create the role

Replace `<database>` with the database name and set the password. Confirm each table name on the remote with `\d <table>` first; the names below are those on the scratch copy.

```sql
CREATE ROLE hansard_api LOGIN PASSWORD '<set by Royce>';
ALTER ROLE hansard_api SET default_transaction_read_only = on;
GRANT CONNECT ON DATABASE <database> TO hansard_api;
GRANT USAGE ON SCHEMA public TO hansard_api;
GRANT SELECT ON report, speech, sitting, attendance, speaker, person, personnamespelling, partyaffiliation, report_asker TO hansard_api;
GRANT SELECT (id, website_responses_added, sitting_date_responses_added, sittings_added, reports_added, speeches_added, speeches_linked, speeches_named_unlinked, attendances_added, attendances_linked, reports_held_without_text, reports_without_speech_rows, reports_rechecked, reports_changed, latest_sitting_date_with_text, figures, started_at, finished_at, status) ON refresh_run TO hansard_api;
```

The table grants cover every table the API declares a model for (`api/database/`). The `refresh_run` grant is the column grant from "Write role SQL" in the scraper's `docs/refresh.md`. It leaves out `halt_reason` and `failure_reason`, because a failure reason can carry database host and user names. The API's `RefreshRun` model reads neither column.

The role gets no grant on the raw tables `hansardwebsiteresponse` and `hansardsittingdateresponse`, and no `INSERT`, `UPDATE`, `DELETE`, `TRUNCATE` or `CREATE` anywhere. A table the scraper adds later is not readable until it gets its own `GRANT SELECT`.

## When report links ship

`report_link` is not in the grant above. It exists only after the scraper's migration `e7b2c4d9f1a6` has run on the remote database, so run this once that migration is in place and not before. The API's `ReportLink` model reads five columns and leaves out `rule`, so the grant names them:

```sql
GRANT SELECT (id, link_type, printed_citation, source_report_id, target_report_id) ON report_link TO hansard_api;
```

The scraper's refresh role needs its own grants on the same table; they are under "Write role SQL" in the scraper's `docs/refresh.md`. Check the grant as `hansard_api`: `SELECT id, link_type FROM report_link LIMIT 1;` returns a row, and `SELECT rule FROM report_link LIMIT 1;` fails with "permission denied for table report_link".

## Grants for leave periods and seat history

The unreleased endpoints `GET /people/{person_id}/leave-periods`, `GET /leave-periods/latest-sitting` and `GET /seats` read three tables from scraper migration `e3b7c1d94a62`. Royce runs this as the owner role when the endpoints ship, after the migration is applied and the tables are filled. Until then no grant exists, and the endpoints answer 404 while `IS_LEAVE_ENDPOINTS_ENABLED` (leave) and `IS_UNRELEASED_ENDPOINTS_ENABLED` (seats) are off.

```sql
GRANT SELECT ON leave_period, leave_period_printing, seat_holding TO hansard_api;
```

Check it as `hansard_api` with `SELECT count(*) FROM leave_period_printing;`, which returns a row, and `UPDATE seat_holding SET sitting_count = sitting_count WHERE false;`, which fails with "cannot execute UPDATE in a read-only transaction".

## When the bill and act endpoints ship

The bill and act endpoints read seven tables that the scraper's law links migration creates or rewrites. Royce runs this line with the owner role after that migration is applied, or `GRANT` fails on a missing table. Until then the role cannot read them, and the endpoints stay off behind `IS_UNRELEASED_ENDPOINTS_ENABLED`. The build never runs it.

```sql
GRANT SELECT ON bill, billreport, act, acthistoryentry, billkey, billreportspeaker, billstageline TO hansard_api;
```

After it, connect as `hansard_api` and run `SELECT count(*) FROM billkey;`. It returns a row.

## When the office endpoints ship

The seven tables below back the endpoints under `/offices`, which answer 404 until `IS_UNRELEASED_ENDPOINTS_ENABLED` is turned on. They exist only once the scraper's migration `e7b4c2a9f1d3` has run on the remote and the three `apply_*` scripts have filled them. Run this SQL then, as the owner role, before the setting is switched on in production. Until the SQL runs, the role cannot read them and any `/offices` request would fail.

```sql
GRANT SELECT ON attendance_office, office_printed_range, report_put_to, ministry, office_title_ministry, ministry_see_also, report_participant TO hansard_api;
```

`report_participant` is not read by anything else in the API today. Confirm each name on the remote with `\d <table>` first.

The person endpoint also reads the minutes' attendance titles, so run this too, before the person endpoint deploys with the minutes note:

```sql
GRANT SELECT ON minutes_attendance_office TO hansard_api;
```

Check it as `hansard_api` with `SELECT count(*) FROM minutes_attendance_office;`. The `minutes` column grant under "Votes and minutes" already covers `id` and `sitting_date`.

## Attached files

The attached file endpoints read three tables the scraper adds: `attached_file` and `attached_file_pointer` in migration `81ba3804b972`, and `attached_file_address_check` in migration `a0f307112619` (re-parented when they land). Run this once both migrations have been applied and before `IS_ATTACHED_FILE_ENDPOINTS_ENABLED` is switched on. Without the grant, the role cannot read the tables, so a request to either endpoint fails while the setting is on.

```sql
GRANT SELECT ON attached_file, attached_file_pointer, attached_file_address_check TO hansard_api;
```

Check it as `hansard_api` with `SELECT count(*) FROM attached_file_pointer;`.

## Votes and minutes

The endpoints `GET /divisions` (released 3 Dec 2026), `GET /divisions/{division_id}` and `GET /minutes` read five tables the scraper adds in migrations `7b1f3c9a2e40`, `3e8a6d15c2f7`, `c41b7e2f9a06` and `5fa92d0e8b13` (re-parented when they land). Run this as the owner role once the migrations are applied and the five `apply_*` scripts have filled the tables, and before `IS_UNRELEASED_ENDPOINTS_ENABLED` is switched on. Until it runs, the role cannot read the tables and a request to any of the three endpoints fails while the setting is on. It is not a grant already in place. `GET /reports/{report_slug}` also reads `division`, `division_vote`, `minutes_division` and `minutes`, whatever the setting, for the note and the votes-by-party panel under a division's count line, so every report page fails until the role can read them.

```sql
GRANT SELECT ON division, division_vote, division_party_count, minutes_division TO hansard_api;
GRANT SELECT (id, sitting_date, printed_label, printed_parliament, file_url, archive_timestamp, file_format, status) ON minutes TO hansard_api;
```

`minutes` holds the extracted text of every Votes and Proceedings file, about 4 MB today, plus the file hash and a review note. The API reads none of them, so `minutes` takes a column grant, as `report_link` does, and a query that selects `extracted_text` fails with "permission denied for table minutes". The other four tables hold only values a response shows or harmless counts, so they take a whole-table grant. The API has no model for `minutes_index_capture` and needs no grant on it.

Check it as `hansard_api` with `SELECT count(*) FROM division_vote;` and `SELECT id, status FROM minutes LIMIT 1;`, which return rows, and `SELECT extracted_text FROM minutes LIMIT 1;`, which fails. The scraper's refresh role has its own grants on the same tables; they are in the scraper's `docs/refresh.md`.

## Report pictures

`GET /reports/{report_slug}` sends each report's inline pictures with their typed copies, and `GET /reports/{report_slug}/pictures/{sha256}` serves a picture's bytes. Both read `report_picture`, which the scraper's migration `79cd2ef32c09` creates and `scripts/apply_report_pictures.py` fills. The API reads every column it declares, the bytes included, so the table takes a whole-table grant. This one ran on 21 November 2026, as the owner role, after the migration and the first load, so it is in place:

```sql
GRANT SELECT ON report_picture TO hansard_api;
```

Every report page reads `report_picture`, so a database without this grant fails every report page once the API sends pictures. Check it as `hansard_api` with `SELECT count(*) FROM report_picture;`, which returns a row (974 on 21 November 2026), and `UPDATE report_picture SET kind = kind WHERE false;`, which fails with "cannot execute UPDATE in a read-only transaction".

## Select Committee reports

`GET /reports/{report_slug}` and `GET /acts/{sso_code}` send each linked Bill's Select Committee reports. Both read `select_committee_report` and `select_committee_report_bill`, which the scraper's migration `f5d2b8a7c316` creates and `refresh_select_committee_reports.py` fills. The API reads every column it declares, so both tables take whole-table grants. It ran on production on 30 November 2026, as the owner role, after the migration and before the pushes:

```sql
GRANT SELECT ON select_committee_report TO hansard_api;
GRANT SELECT ON select_committee_report_bill TO hansard_api;
```

Every report page of a Bill debate and every Act page with a Bill reads them, so a database without the grants fails those pages once the API sends the field. Check it as `hansard_api` with `SELECT count(*) FROM select_committee_report;`.

## Person redirects

`/people/{id}` answers a 301 for a person id that a scraper merge removed. The lookup reads `person_redirect`, which the scraper's migration `b5e8d2c4a7f1` creates and stage 9 fills. The API's `PersonRedirect` model reads two columns and leaves out `old_canonical_name` and `created_at`, so the grant names them, as the `report_link` grant does. Run it as the owner role once the migration is applied. Until it runs, the lookup fails and an old address answers 404, as it did before; no other page reads the table.

```sql
GRANT SELECT (old_person_id, person_id) ON person_redirect TO hansard_api;
```

Check it as `hansard_api`: `SELECT old_person_id, person_id FROM person_redirect LIMIT 1;` runs (no rows until a merge), and `SELECT old_canonical_name FROM person_redirect LIMIT 1;` fails with "permission denied for table person_redirect". The scraper's own roles need nothing: only stage 9 writes the table, as the owner, and `hansard_backup` reads it through the owner's default privileges (`docs/restore.md`).

## Repealed Acts

`GET /acts/{sso_code}` marks an Act repealed and links SSO's repealed copy. It reads `act.repealed_act_entry_id`, from the scraper's migration `e69a18459895`, and the row it points to in `repealedactentry`. The `act` table already has a whole-table grant, so the new column needs nothing. The API's `RepealedActEntry` model reads three columns, so the grant names them, as the `person_redirect` grant does. Run it as the owner role after the migration and before the site deploy. Without it, the page of an Act marked repealed fails; every other Act page reads no row of `repealedactentry` and works as before.

```sql
GRANT SELECT (id, printed_title, link) ON repealedactentry TO hansard_api;
```

Check it as `hansard_api`: `SELECT id, printed_title, link FROM repealedactentry LIMIT 1;` runs, and `SELECT sso_code FROM repealedactentry LIMIT 1;` fails with "permission denied for table repealedactentry".

## Acts linked to a Bill by rule

`GET /acts/{sso_code}`, the `act` filter of speech search and a Bill report's `bill.acts` read `act.bill_id`, from the scraper's migration `33a249e16f28`. The `act` table has a whole-table grant, so the column needs no grant. The API's `Act` model selects the column in every read of `act`, so the migration must be on the database before the site deploys. Without it, every Act page, the Acts index, the sitemap, the `act` search filter and the report page of every Bill debate fail.

## Legislative Assembly terms

The API reads the three Legislative Assembly terms the scraper stores in `legislative_assembly`. The table holds only dates and printed text, so it takes a whole-table grant. Run it as the owner role after the scraper's migration is applied:

```sql
GRANT SELECT ON legislative_assembly TO hansard_api;
```

Check it as `hansard_api` with `SELECT count(*) FROM legislative_assembly;`, which returns a row, and `UPDATE legislative_assembly SET election_year = election_year WHERE false;`, which fails with "cannot execute UPDATE in a read-only transaction".

## Report search views

`GET /search/report-matches` reads the scraper's two materialized views, `report_search` (one search vector and one length per report) and `report_search_word` (how many reports hold each word), from the scraper's migration `d4a91c7e5b28`. They hold only search vectors and counts, so they take a whole-view grant. Run it as the owner role after the migration:

```sql
GRANT SELECT ON report_search, report_search_word TO hansard_api;
```

Done on production on 10 December 2026, with the scraper's `MAINTAIN` grant to `hansard_refresh`. Check it as `hansard_api` with `SELECT count(*) FROM report_search;`, which returns one row per report.

## Repeated question marks

The questions asked count and list, and every parliamentary question's report page, read the scraper's table `report_asker_repeat` from migration `c9e3a7d5f2b8`. The API model leaves out `rule`, and the grant covers the whole table. Run it as the owner role after the migration and before the site deploy, because those reads fail without it:

```sql
GRANT SELECT ON report_asker_repeat TO hansard_api;
```

Check it as `hansard_api` with `SELECT count(*) FROM report_asker_repeat;`, which returns one row. The scraper's `hansard_refresh` role needs its own `SELECT` and `INSERT` grants, which are in the scraper's `docs/refresh.md`.

## Check the role

Connect as `hansard_api` and run:

```sql
SELECT count(*) FROM report;
SELECT count(*) FROM report_asker;
SELECT status FROM refresh_run LIMIT 1;
UPDATE report SET title = title WHERE false;
SET default_transaction_read_only = off;
UPDATE report SET title = title WHERE false;
SELECT failure_reason FROM refresh_run LIMIT 1;
```

The three `SELECT`s at the top return rows, or no rows from an empty `refresh_run`. The first `UPDATE` fails with "cannot execute UPDATE in a read-only transaction". The second fails with "permission denied for table report", which shows the grant holds even with the read-only option off. The last `SELECT` fails with "permission denied for table refresh_run".

## Point the API at it

1. Build the connection string from the current `DATABASE_URL`, with `hansard_api` and its password in place of the user and password.
2. Update the `DATABASE_URL` secret in GitHub, under Settings, Secrets and variables, Actions, then deploy. Every deploy writes the secret over the `web` component's `DATABASE_URL`, so a value saved in the DigitalOcean dashboard would last only until the next deploy.
3. Check that `https://{domain}/api/health` answers 200 and a report page loads. Then check that the footer shows "Includes sittings up to", which needs the `refresh_run` grant and a finished refresh run.
