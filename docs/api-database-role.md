# The API's read-only database role

[ADR 0001](adr/0001-read-only-api.md) requires the API to connect through a Postgres role that can only `SELECT`. Without it, the API's only guard is `default_transaction_read_only=on` in `api/database/engine.py`, which any statement can switch off. Run every SQL statement below by hand on the remote database with the owner role; the build never runs them.

Every grant in this file is in place on production as of 11 December 2026, the Budget pages grant as of 24 December 2026, the recorded dissents grant as of 26 December 2026, and the amendments and motion results grant as of 30 December 2026. On a fresh database, follow this setup order: create the role, run the additional table grants, check the role, then point the API at it.

## Create the role

Replace `<database>` and the password. Confirm each table name on the remote with `\d <table>` first (the names below match the scratch copy).

```sql
CREATE ROLE hansard_api LOGIN PASSWORD '<set by Royce>';
ALTER ROLE hansard_api SET default_transaction_read_only = on;
GRANT CONNECT ON DATABASE <database> TO hansard_api;
GRANT USAGE ON SCHEMA public TO hansard_api;
GRANT SELECT ON report, speech, sitting, attendance, speaker, person, personnamespelling, partyaffiliation, report_asker TO hansard_api;
GRANT SELECT (id, website_responses_added, sitting_date_responses_added, sittings_added, reports_added, speeches_added, speeches_linked, speeches_named_unlinked, attendances_added, attendances_linked, reports_held_without_text, reports_without_speech_rows, reports_rechecked, reports_changed, latest_sitting_date_with_text, figures, started_at, finished_at, status) ON refresh_run TO hansard_api;
```

The `refresh_run` column grant matches "Write role SQL" in the scraper's `docs/refresh.md` and leaves out `halt_reason` and `failure_reason`, because failure reasons can carry database host and user names. The role gets no grant on `hansardwebsiteresponse` or `hansardsittingdateresponse`, and no `INSERT`, `UPDATE`, `DELETE`, `TRUNCATE`, or `CREATE` anywhere. Tables the scraper adds later stay unreadable until granted below.

## Additional table grants

All grants below are in place on production as of 11 December 2026 (three also record the earlier date they ran). On another database, run each grant as the owner role after its scraper migration has been applied, confirming table names with `\d <table>` first.

### Report rechecks
Requires the scraper's `report_recheck` table. Every report page (`GET /reports/{report_slug}`) reads it for `text_change_found_date`, so this grant runs before the API change that reads it deploys. Ran on production on 11 December 2026. It leaves out `fetched_content`, a whole report page for each changed check, and `recheck_run_id`.
```sql
GRANT SELECT (id, report_id, fetched_content_hash, checked_at, outcome) ON report_recheck TO hansard_api;
```
Check as `hansard_api`: `SELECT id, outcome FROM report_recheck LIMIT 1;` runs; `SELECT fetched_content FROM report_recheck LIMIT 1;` fails with "permission denied for table report_recheck".

### Report links
Requires migration `e7b2c4d9f1a6`; omits `rule`. (`IS_REPORT_LINK_ENDPOINTS_ENABLED` is `"true"` in `.do/app.yaml`.)
```sql
GRANT SELECT (id, link_type, printed_citation, source_report_id, target_report_id) ON report_link TO hansard_api;
```
Check as `hansard_api`: `SELECT id, link_type FROM report_link LIMIT 1;` returns a row; `SELECT rule FROM report_link LIMIT 1;` fails with "permission denied for table report_link". Scraper refresh grants are in the scraper's `docs/refresh.md`.

### Leave periods and seat history
Requires migration `e3b7c1d94a62` and filled tables. `IS_LEAVE_ENDPOINTS_ENABLED` is `"true"` in `.do/app.yaml`; `GET /seats` stays behind `IS_UNRELEASED_ENDPOINTS_ENABLED`.
```sql
GRANT SELECT ON leave_period, leave_period_printing, seat_holding TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM leave_period_printing;` returns a row; `UPDATE seat_holding SET sitting_count = sitting_count WHERE false;` fails with "cannot execute UPDATE in a read-only transaction".

### Bills and Acts
Requires the scraper's law links migration. `GET /acts`, `GET /acts/{sso_code}`, and `GET /people/{person_id}/bills` are live.
```sql
GRANT SELECT ON bill, billreport, act, acthistoryentry, billkey, billreportspeaker, billstageline TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM billkey;` returns a row.

The scraper's `bill.passed_bill_id` column (a lapsed Bill's later Bill that passed) needs no grant, because `bill` has a whole-table grant, but its migration must run before the deploy that reads it: every read of `bill` selects the column, so without it each endpoint that reads `bill` fails.

### Put forward
Requires the scraper's `put_forward` migration. `GET /people/{person_id}/put-forward` reads the table, and a database without the table or this grant fails the call and the person page's Put forward tab.
```sql
GRANT SELECT ON put_forward TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM put_forward;` returns a row.

### Amendments and motion results
Requires the scraper's `amendment`, `amendment_person` and `motion_result` migration. `GET /people/{person_id}/put-forward` reads all three, and a database without a table or this grant fails the call and the person page's Put forward tab, so the grant runs before the deploy that reads them.
```sql
GRANT SELECT ON amendment, amendment_person, motion_result TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM amendment;`, `SELECT count(*) FROM amendment_person;` and `SELECT count(*) FROM motion_result;` each return a row.

### Offices and minutes attendance
Requires migration `e7b4c2a9f1d3` and the three `apply_*` scripts. `GET /offices/ministries`, `GET /offices/ministries/{ministry_slug}`, and `GET /people/{person_id}/printed-ranges` are live. Only the page previews read `report_participant`.
```sql
GRANT SELECT ON attendance_office, office_printed_range, report_put_to, ministry, office_title_ministry, ministry_see_also, report_participant TO hansard_api;
```
For minutes attendance titles on person pages, also run before the person endpoint deploys with the minutes note (in place on production as of 11 December 2026):
```sql
GRANT SELECT ON minutes_attendance_office TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM minutes_attendance_office;` (the `minutes` grant below covers `id` and `sitting_date`).

### Attached files
Requires migrations `81ba3804b972` (`attached_file`, `attached_file_pointer`) and `a0f307112619` (`attached_file_address_check`, re-parented when they land). `IS_ATTACHED_FILE_ENDPOINTS_ENABLED` is `"true"` in `.do/app.yaml`. In place on production as of 11 December 2026.
```sql
GRANT SELECT ON attached_file, attached_file_pointer, attached_file_address_check TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM attached_file_pointer;`.

### Votes and minutes
Requires migrations `7b1f3c9a2e40`, `3e8a6d15c2f7`, `c41b7e2f9a06`, and `5fa92d0e8b13` (re-parented when they land) and the five `apply_*` scripts. Every report page (`GET /reports/{report_slug}`), `GET /divisions` (released 3 Dec 2026) and every person's page (`GET /people/{person_id}/divisions`) read these tables; `GET /divisions/{report_slug}/{division_number}` and `GET /minutes` read them too, while `IS_DIVISION_ENDPOINT_ENABLED` and `IS_MINUTES_ENDPOINT_ENABLED` are `"true"`, as in `.do/app.yaml`. In place on production as of 11 December 2026.
```sql
GRANT SELECT ON division, division_vote, division_party_count, minutes_division TO hansard_api;
GRANT SELECT (id, sitting_date, printed_label, printed_parliament, file_url, archive_timestamp, file_format, status) ON minutes TO hansard_api;
```
`minutes` holds the extracted text of every Votes and Proceedings file (about 4 MB), plus the file hash and a review note, none of which the API reads. `minutes_index_capture` gets no grant. Check as `hansard_api`: `SELECT count(*) FROM division_vote;` and `SELECT id, status FROM minutes LIMIT 1;` return rows; `SELECT extracted_text FROM minutes LIMIT 1;` fails with "permission denied for table minutes". Scraper refresh grants are in the scraper's `docs/refresh.md`.

### Report pictures
Requires migration `79cd2ef32c09` and `scripts/apply_report_pictures.py`; read by every report page. Ran on 21 November 2026.
```sql
GRANT SELECT ON report_picture TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM report_picture;` returns a row (974 on 21 November 2026); `UPDATE report_picture SET kind = kind WHERE false;` fails with "cannot execute UPDATE in a read-only transaction".

### Select Committee reports
Requires migration `f5d2b8a7c316` and `refresh_select_committee_reports.py`; read by Bill debate report pages and Act pages with a Bill. Ran on production on 30 November 2026.
```sql
GRANT SELECT ON select_committee_report TO hansard_api;
GRANT SELECT ON select_committee_report_bill TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM select_committee_report;`.

### Person redirects
Requires migration `b5e8d2c4a7f1` (filled by stage 9); omits `old_canonical_name` and `created_at`. Without it, merged person ids at `/people/{id}` answer 404 instead of 301.
```sql
GRANT SELECT (old_person_id, person_id) ON person_redirect TO hansard_api;
```
Check as `hansard_api`: `SELECT old_person_id, person_id FROM person_redirect LIMIT 1;` runs (no rows until a merge); `SELECT old_canonical_name FROM person_redirect LIMIT 1;` fails with "permission denied for table person_redirect". Scraper roles need nothing (`hansard_backup` reads it via default privileges in [restore.md](restore.md)).

### Repealed Acts
Requires migrations `d5f1a8c3e607` (the commencement columns), `e69a18459895` (`act.repealed_act_entry_id` uses `act`'s existing grant) and `c8d3e1f6a2b9` (`bill.repealed_act_url` uses `bill`'s; every read of `bill` selects it). In place on production as of 11 December 2026; on another database, run before deploy, or the Acts index, the sitemap, the page of an Act marked repealed and every `/acts/{sso_code}` whose code is not in `act`, the pages of Acts off the statute book among them, and the `act` search filter on such a code fail (other Act pages do not read `repealedactentry` and still work).
```sql
GRANT SELECT (id, printed_title, link, commencement_date, commencement_law_number) ON repealedactentry TO hansard_api;
```
Check as `hansard_api`: `SELECT id, printed_title, link, commencement_date, commencement_law_number FROM repealedactentry LIMIT 1;` runs; `SELECT sso_code FROM repealedactentry LIMIT 1;` fails with "permission denied for table repealedactentry".

### Start dates from the Acts Supplement
Requires migration `b7d4e2a91c56` (the `commencement_date` column); `bill.act_number` uses `bill`'s existing grant. Run before deploy, or every page of an Act off the statute book fails (other Act pages do not read `actssupplemententry` and still work).
```sql
GRANT SELECT (id, printed_title, printed_number, act_number, commencement_date) ON actssupplemententry TO hansard_api;
```
Check as `hansard_api`: `SELECT id, printed_title, printed_number, act_number, commencement_date FROM actssupplemententry LIMIT 1;` runs; `SELECT link FROM actssupplemententry LIMIT 1;` fails with "permission denied for table actssupplemententry".

### Acts linked to a Bill by rule
Migration `33a249e16f28` adds `act.bill_id`. No grant is needed because `act` already has a whole-table grant, but the migration must run before deploy because every read of `act` selects `bill_id`. Without it, every Act page, the Acts index, the sitemap, the `act` search filter, and the report page of every Bill debate fail.

### Legislative Assembly terms
In place on production as of 11 December 2026. On another database, run after the scraper's migration is applied:
```sql
GRANT SELECT ON legislative_assembly TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM legislative_assembly;` returns a row; `UPDATE legislative_assembly SET election_year = election_year WHERE false;` fails with "cannot execute UPDATE in a read-only transaction".

### Report search views
Requires migrations `d4a91c7e5b28` (`report_search` and `report_search_word`), `f8a4c2e19b37` (widens `report_search_word` with `report_ids` and `mention_counts`), `a7c3e5f1b92d` (builds `report_search_fact` and copies the grants of `report_search` onto it), `b6e1d9a4c0f2` (adds `parliament_number` and `report_type` to `report_search_fact`, swapping the view and copying its grants) and `b3d7e1f90a26` (`report_search_wildcard_word`) and `d7e2a9c4f1b6` (the table `report_search_word_mask`, with the grants of `report_search_word` copied onto it). Migration `f8a4c2e19b37` swaps the view under short lock tries and copies and checks existing grants via `aclexplode` (`hansard_api`, `hansard_refresh`, `hansard_apply`, and default-privilege roles). On a fresh setup, run:
```sql
GRANT SELECT ON report_search, report_search_fact, report_search_word, report_search_wildcard_word, report_search_word_mask TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM report_search;` returns one row per report, `SELECT count(*) FROM report_search_fact;` returns about as many, `SELECT report_ids, mention_counts FROM report_search_word LIMIT 1;` runs, `SELECT word, clean_ids, other_ids FROM report_search_wildcard_word LIMIT 1;` runs, and `SELECT lexeme, report_ids FROM report_search_word_mask LIMIT 1;` runs (empty until the first nightly refresh builds it).

### Repeated question marks
Requires migration `c9e3a7d5f2b8`. In place on production as of 11 December 2026; on another database, run before deploy, because parliamentary question report pages and question lists read `report_asker_repeat` (the API model omits `rule`, and the grant covers the whole table).
```sql
GRANT SELECT ON report_asker_repeat TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM report_asker_repeat;` returns one row. `hansard_refresh` needs its own `SELECT` and `INSERT` grants (see the scraper's `docs/refresh.md`).

### Budget pages
Requires the scraper's migration `1537cdb1440d` and `scripts/apply_budget_reports.py`. `GET /budgets`, `GET /budgets/{financial_year}`, `GET /budgets/{financial_year}/heads/{head_code}`, the page preview and page text of `/budgets`, `/budgets/{year}` and `/budgets/{year}/head-{code}`, and the sitemap read these tables, `GET /reports/{report_slug}` reads `budget_report` for a Budget report or Supply Bill reading, and `GET /offices/ministries/{ministry_slug}` reads it for the ministry page's Budget debates tab. On a database without them or this grant, those three endpoints fail, a crawler gets a 503 for a Budget page, those report pages and every ministry page fail, and every sitemap file fails, because they are all built in one pass. In place on production as of 24 December 2026.
```sql
GRANT SELECT ON budget_report, budget_line TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM budget_report;` returns a row.

### Recorded dissents
Requires the scraper's migration `e7d2a5c9b314` and the two fills, `scripts/apply_recorded_dissents.py` and `scripts/apply_minutes_recorded_dissents.py`. `GET /dissents` and `GET /search/divisions` read these tables, so without them or this grant the Dissents and abstentions tab and the debate search on `/divisions` both fail. The grant runs before the API change that reads the tables deploys.
```sql
GRANT SELECT ON recorded_dissent, recorded_dissent_member, minutes_recorded_dissent TO hansard_api;
```
Check as `hansard_api`: `SELECT count(*) FROM recorded_dissent_member;` returns a row.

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

The top three `SELECT`s return rows (or none from an empty `refresh_run`). The first `UPDATE` fails with "cannot execute UPDATE in a read-only transaction". The second fails with "permission denied for table report", confirming the grant holds with the read-only option off. The last `SELECT` fails with "permission denied for table refresh_run".

## Point the API at it

1. Build the connection string from the current `DATABASE_URL`, replacing the user and password with `hansard_api` and its password.
2. Update the `DATABASE_URL` secret in GitHub (Settings, Secrets and variables, Actions) and deploy. Every deploy writes the secret over the `web` component's `DATABASE_URL`, so a value saved in the DigitalOcean dashboard lasts only until the next deploy.
3. Check that `https://{domain}/api/health` answers 200 and a report page loads, then check that the footer shows "Includes sittings up to" (which needs the `refresh_run` grant and a finished refresh run).
