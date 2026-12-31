# Required indexes

For developers changing an API query, reviewing a scraper migration, or diagnosing a slow production read. The API is read-only ([ADR 0001](adr/0001-read-only-api.md)) and cannot create indexes; `openhansard/hansard-scraper` owns every table and index as Alembic migrations ([ADR 0003](adr/0003-search-indexes-in-scraper.md)).

Every index in the register below is live on production (checked 11 December 2026 at `alembic_version` `c9e3a7d5f2b8`). Two superseded expression indexes, `ix_speech_transcript_fts` and `ix_report_title_fts`, were dropped by scraper migration `12a74b358dfc` in December 2026. Which endpoints are live comes from `api/settings.py` and the validators in `api/routers/`, not from this file.

**Adding an index.** Add one row to the register below naming the scraper migration and the endpoints that need it, and put the `EXPLAIN (ANALYZE, BUFFERS)` plan in the commit body. Do not copy `CREATE INDEX` DDL or raw SQL here; those live in `openhansard/hansard-scraper` and `api/crud/`.

**Reproducing plans.** Run `scripts/bench.py --buffers` against the scratch database to re-run one warm request's statements under `EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)`:

```bash
uv run --project api python scripts/bench.py [--rounds 6] [--only substr] [--buffers] [--out results.json]
```

The superseded October plans, timings, and per-table local plans live in the [last full version (`f59057da`)](https://github.com/openhansard/hansard/blob/f59057da/docs/required-indexes.md).

## Extension and migration requirements

- **`rum` extension.** Speech word search requires `rum` 1.3 (offered by DigitalOcean Postgres 17; Debian hosts need `postgresql-17-rum` installed before running migrations).
- **Schema prerequisites.** The API's `Speech` model selects `speech.sitting_date` (scraper migration `c93f77e499cc`) and `speech.report_type` (`82478ba59541`); a database without either fails every speech query.
- **Built-in keys.** Beyond the register below, tables keep their primary keys, unique `report.report_id`, and `speaker.person_id`. The scraper also builds `ix_leave_period_start_date`, `uq_leave_period_period_key`, and `uq_attached_file_sitting_id_kind_sprs_file_id`, which no API statement reads.
- **`ANALYZE speech` after migration.** The `rum` migration (`50505c58da5d`) ends with `ANALYZE speech`. `transcript_tsv` had no statistics since it was added, so the planner took every word for a rare one: 5,258 matches estimated for "government" against 137,788 real. Under a 1975 date range it then scanned the rum index once per report, 222 rescans, and the statement took 23 to 50 s on the clone. After `ANALYZE` it read 4,531 buffers and took 90 ms, and `pg_stats` holds the 1,000 most common lexemes of `transcript_tsv`. A migration that adds a column or an index to `speech` should analyse the table in the same step.

## Required indexes

### Core search, reading, and pictures

| Index | Table | Key and `INCLUDE` columns | Scraper migration | Endpoints and notes |
| --- | --- | --- | --- | --- |
| `ix_speech_report_id` | `speech` | `(report_id)` | `e5a9c3b7d216` | `GET /reports/{report_slug}`, `GET /reports/{report_slug}/matched-words` (inside a `MATERIALIZED` CTE), `GET /search/speeches` joins to `report`, `GET /divisions` (the result lines that name a vote), and `EXISTS` probes in `GET /parliaments`, `GET /sittings/{sitting_date}`, and `GET /search/reports`. |
| `ix_speech_speaker_id` | `speech` | `(speaker_id, sitting_date, id) INCLUDE (report_id, speaker)` | `3733d52d31dc`, `82478ba59541` | `GET /people/{person_id}`, `GET /people/{person_id}/reports`, and `GET /search/speeches` with `person_id` or `constituency` (with or without search words). Index-only scan for counts and keyless page selection. |
| `ix_speech_transcript_tsv` | `speech` | `GIN (transcript_tsv)` | `f2b8d4a6c913` | `GET /search/speeches` with search words and match counts, and the only index that reads a wildcard word, there and on `GET /search/report-matches` (`@@@`, ADR 0014), so it cannot be dropped. Also, since 21 October 2026 the member-filter relevance plan reads this index in a `BitmapAnd` with `ix_speech_speaker_id`. |
| `ix_speech_transcript_tsv_rum` | `speech` | `RUM (transcript_tsv rum_tsvector_ops, report_type rum_varchar_ops)` | `50505c58da5d`, `82478ba59541` | `GET /search/speeches` with search words sorted by relevance (`<=>`). |
| `ix_speech_transcript_tsv_sitting_date_rum` | `speech` | `RUM (transcript_tsv rum_tsvector_addon_ops, report_type rum_varchar_ops, sitting_date) WITH (attach = 'sitting_date', to = 'transcript_tsv')` | `c93f77e499cc`, `82478ba59541` | `GET /search/speeches` with search words sorted oldest (`\|=>`) or newest (`<=\|`) first, date-range filters, and Parliament-scoped match counts. Built at 415 MB on 18 October 2026 (17:52 to 18:21); cut "government" oldest first on a clone from 43.5 s and 508,000 buffers to 0.16 s and 262 buffers. |
| `ix_attendance_sitting_id` | `attendance` | `(sitting_id)` | `e5a9c3b7d216` | `GET /sittings/{sitting_date}`, `GET /reports/{report_slug}` and `GET /divisions/{report_slug}/{division_number}` (each division vote's seat). |
| `ix_attendance_speaker_id` | `attendance` | `(speaker_id) INCLUDE (is_present, sitting_id, location_name)` | `6b3a29f6f809` | `GET /people/{person_id}` (attendance counts and locations) and `GET /search/speeches` seat-filter spans; index-only scan. |
| `ix_attendance_location_name_speaker_id` | `attendance` | `(location_name, speaker_id)` | `b8447a11fda2` | `GET /search/speeches` with `constituency` (`CRUDMembership.get_all_by_location_name`). |
| `ix_report_id_parliament_number` | `report` | `(id) INCLUDE (parliament_number)` | `6b3a29f6f809` | `GET /people/{person_id}` (index-only scan for Parliament numbers) and `GET /people/{person_id}/reports`. |
| `ix_report_sitting_date_parliament_number` | `report` | `(sitting_date, parliament_number)` | `e5a9c3b7d216` | `GET /sittings/{sitting_date}`, `GET /reports/{report_slug}` (prev/next links), `GET /sittings`, `GET /parliaments`, `GET /coverage`, `GET /people/{person_id}`, date-ordered search without words, and Parliament date bounds. |
| `ix_report_parliament_number_sitting_date` | `report` | `(parliament_number, sitting_date) INCLUDE (volume_number, sitting_number, id)` | `cc1b961fb199` | `GET /sittings` with `parliament_number` (index-only scan) and newest-first speech search's Parliament start-date lookup. |
| `ix_report_report_type_id` | `report` | `(report_type, id)` | `91e844f48a2d` | Report-type filter on `GET /search/speeches` without search words (index-only scan). |
| `ix_report_title_tsv` | `report` | `GIN (title_tsv)` | `8281c763bb21` | `GET /search/reports` with search words. |
| `ix_report_picture_report_id` | `report_picture` | `(report_id)` | `79cd2ef32c09` | `GET /reports/{report_slug}`. |
| `ix_report_picture_sha256` | `report_picture` | `(sha256)` | `79cd2ef32c09` | `GET /reports/{report_slug}/pictures/{sha256}`. |

### Parliamentary questions and report search views

| Index | Table | Key columns | Scraper migration | Endpoints and notes |
| --- | --- | --- | --- | --- |
| `uq_report_asker_report_id_ordinal` | `report_asker` | `UNIQUE (report_id, ordinal)` | `52f4f7b77f1f` | `GET /reports/{report_slug}` (returns askers in `ordinal` order with no sort). `ix_report_asker_report_id` sits beside it unused by this read. |
| `ix_report_asker_speaker_id` | `report_asker` | `(speaker_id)` | `52f4f7b77f1f` | `GET /people/{person_id}` and `GET /people/{person_id}/reports` (questions asked count and list; ignores `reader_speaker_id`). |
| `uq_report_asker_repeat_report_asker_id_kept_report_id` | `report_asker_repeat` | `UNIQUE (report_asker_id, kept_report_id)` | `c9e3a7d5f2b8` | `GET /people/{person_id}`, `GET /people/{person_id}/reports` (anti-join), and `GET /reports/{report_slug}`. |
| `ix_report_asker_repeat_kept_report_id` | `report_asker_repeat` | `(kept_report_id)` | `c9e3a7d5f2b8` | `GET /reports/{report_slug}` (reverse continuation note). |
| `ix_report_search_report_id` | `report_search` | `UNIQUE (report_id)` | `d4a91c7e5b28` | Joins report rows and enables `REFRESH MATERIALIZED VIEW CONCURRENTLY`. |
| `ix_report_search_search_tsv` | `report_search` | `GIN (search_tsv)` | `d4a91c7e5b28` | `GET /search/report-matches` prefilter for wildcard groups the `report_search_wildcard_word` view does not answer and for a search with `person_id` that also has a Ministry, Act or asked-by list or leaves a word out of the whole report (a person's other words are checked in that member's paragraphs only); a wildcard the view answers reads the view, and every other search reads `report_search_word` rows. |
| `ix_report_search_word_lexeme` | `report_search_word` | `UNIQUE (lexeme)` | `d4a91c7e5b28`, `f8a4c2e19b37` | `GET /search/report-matches` candidate lookup and mention counts for every search except a wildcard group without plain words beside it or a person search, document frequency, and concurrent refresh. |
| `ix_report_search_fact_report_id` | `report_search_fact` | `UNIQUE (report_id)` | `a7c3e5f1b92d`, `b6e1d9a4c0f2` | `GET /search/report-matches` fact rows (length, date, title, Parliament number, report type) of a word search: one scan of the view, cut by the filters in a CTE or joined on `report_id + 0` when unfiltered, the phrase check's lookup of listed reports' lengths and titles (`report_id = ANY`), and concurrent refresh. |
| `ix_report_search_wildcard_word_word` | `report_search_wildcard_word` | `UNIQUE (word)` | `b3d7e1f90a26` | `GET /search/report-matches` wildcard words: a range of words by their first letters, and concurrent refresh. |
| `report_search_word_mask_pkey` | `report_search_word_mask` | `PRIMARY KEY (lexeme)` | `d7e2a9c4f1b6` | `GET /search/report-matches` phrase masks: one row of the arrays for each word of a quoted phrase, found by the lexeme's stem. |

### Report links, leave, seats, bills, Acts, offices, attached files, divisions, and minutes

| Index | Table | Key columns | Endpoints and notes |
| --- | --- | --- | --- |
| `uq_report_link_source_target_type` | `report_link` | `UNIQUE (source_report_id, target_report_id, link_type)` | `GET /reports/{report_slug}/links` (outgoing links by `source_report_id`), `GET /reports/{report_slug}` (`debate_reports`, with the target index). |
| `ix_report_link_target_report_id` | `report_link` | `(target_report_id)` | `GET /reports/{report_slug}/links` (incoming links by `target_report_id` and `link_type`), `GET /reports/{report_slug}` (`debate_reports`). |
| `leave_period_pkey` | `leave_period` | `UNIQUE (id)` | `GET /people/{person_id}/leave-periods` and `GET /leave-periods/latest-sitting`. |
| `ix_leave_period_printing_speaker_id` | `leave_period_printing` | `(speaker_id)` | `GET /people/{person_id}/leave-periods` (printings of a person's Memberships). |
| `ix_leave_period_printing_leave_period_id` | `leave_period_printing` | `(leave_period_id)` | `GET /people/{person_id}/leave-periods` (printings of named periods). |
| `ix_leave_period_printing_sitting_date` | `leave_period_printing` | `(sitting_date)` | `GET /leave-periods/latest-sitting` (latest date and its printings). |
| `uq_seat_holding_division_key_speaker_id` | `seat_holding` | `UNIQUE (division_key, speaker_id)` | `GET /seats?constituency=` (matches folded seat key against leading `division_key`). |
| `bill_pkey` | `bill` | `UNIQUE (id)` | `GET /acts/{sso_code}`, `GET /people/{person_id}/bills`, and `GET /search/speeches` (`act` filter). |
| `billkey_bill_id_key` | `billkey` | `UNIQUE (bill_id)` | Same endpoints as `bill`, via `middleware/bill.py`. |
| `ix_billreport_report_id` | `billreport` | `(report_id)` | `GET /reports/{report_slug}` and `GET /people/{person_id}/bills`. |
| `ix_billreport_bill_id` | `billreport` | `(bill_id)` | `GET /reports/{report_slug}` (all reports of a bill). |
| `ix_billreportspeaker_speaker_id` | `billreportspeaker` | `(speaker_id)` | `GET /people/{person_id}/bills`. |
| `ix_billreportspeaker_sprs_report_id` | `billreportspeaker` | `(sprs_report_id)` | `GET /reports/{report_slug}` and report page previews (earlier speakers on a Bill, `middleware/bill_part.py`). |
| `ix_billstageline_sprs_report_id` | `billstageline` | `(sprs_report_id)` | `GET /reports/{report_slug}`, search report previews, and `GET /acts/{sso_code}`. |
| `act_sso_code_key`, `act_pkey` | `act` | `UNIQUE (sso_code)`, `UNIQUE (id)` | `GET /acts`, `GET /acts/{sso_code}`, and `GET /search/speeches` (`act` filter). Small table (523 rows); list and multi-id reads scan sequentially. |
| `ix_acthistoryentry_act_id` | `acthistoryentry` | `(act_id)` | `GET /acts/{sso_code}` and `GET /search/speeches` (`act` filter). |
| `ix_acthistoryentry_bill_id` | `acthistoryentry` | `(bill_id)` | `GET /reports/{report_slug}`. |
| `attendance_office_pkey`, `uq_attendance_office_attendance_id` | `attendance_office` | `UNIQUE (id)`, `UNIQUE (attendance_id)` | `GET /people/{person_id}/printed-ranges` (by PK, and the pre-8 December 1965 split via `attendance_id`). |
| `ix_office_printed_range_speaker_id` | `office_printed_range` | `(speaker_id)` | `GET /people/{person_id}/printed-ranges`. |
| `ix_report_put_to_sprs_report_id` | `report_put_to` | `(sprs_report_id)` | No API statement looks rows up by this column since the three unreleased `/offices` routes were removed (`ac745f0c`). The search `ministry` filter and `GET /offices/ministries` join `report_put_to` to `report` on it. |
| `ix_report_put_to_office_printed` | `report_put_to` | `(office_printed)` | Available on `report_put_to`; `GET /offices/ministries` aggregates every row sequentially instead. |
| `ministry_pkey`, `uq_ministry_name` | `ministry` | `UNIQUE (id)`, `UNIQUE (name)` | Every `/offices` endpoint that names a ministry and `GET /people/{person_id}/printed-ranges`. 48 rows; list reads scan sequentially. |
| `ix_office_title_ministry_ministry_id` | `office_title_ministry` | `(ministry_id)` | `GET /offices/ministries/{ministry_slug}` and `GET /offices/ministries` (index-only count). |
| `ix_office_title_ministry_office_printed` | `office_title_ministry` | `(office_printed)` | `GET /people/{person_id}/printed-ranges`. |
| `uq_ministry_see_also_pair` | `ministry_see_also` | `UNIQUE (ministry_id, see_also_ministry_id)` | `GET /offices/ministries/{ministry_slug}` (5 rows; scanned sequentially). |
| `ix_report_participant_report_id` | `report_participant` | `(report_id)` | Report page previews (the answering Minister in a question's description, `services/preview.py`). |
| `ix_attached_file_sitting_id`, `attached_file_pkey` | `attached_file` | `(sitting_id)`, `UNIQUE (id)` | `GET /sittings/{sitting_date}/attached-files` and `GET /reports/{report_slug}/attached-files`. |
| `ix_attached_file_pointer_sprs_report_id` | `attached_file_pointer` | `(sprs_report_id)` | Both attached-file endpoints. |
| `ix_division_sitting_date` | `division` | `(sitting_date)` | `GET /divisions` (date range and newest-first sort). |
| `ix_division_sprs_report_id` | `division` | `(sprs_report_id)` | `GET /divisions` (report filter, and the readings of one report), `GET /divisions/{report_slug}/{division_number}`, and `GET /reports/{report_slug}`. |
| `ix_division_vote_division_id` | `division_vote` | `(division_id)` | `GET /divisions`, `GET /divisions/{report_slug}/{division_number}` and `GET /reports/{report_slug}`. |
| `ix_division_party_count_division_id` | `division_party_count` | `(division_id)` | `GET /divisions/{report_slug}/{division_number}`. |
| `minutes_sitting_date_key`, `minutes_pkey` | `minutes` | `UNIQUE (sitting_date)`, `UNIQUE (id)` | `GET /minutes` (date range and newest-first sort) and `GET /divisions/{report_slug}/{division_number}` (PK). The planner counts an unfiltered `GET /minutes` with an index-only scan of `ix_minutes_index_capture_id`, the smallest index on the table (plans in `8ca8243c`). |
| `ix_minutes_division_division_id` | `minutes_division` | `(division_id)` | `GET /divisions/{report_slug}/{division_number}`. |

Royce's 12 November 2026 ruling requires an explain plan per new table before an unreleased route goes on. The original 12 November local plans for these tables are in the [pinned full version (`f59057da`)](https://github.com/openhansard/hansard/blob/f59057da/docs/required-indexes.md). Because several tables have changed since then, the ruling is now met by re-running `scripts/bench.py --buffers` on a route before its setting goes on. `GET /seats` still waits behind `IS_UNRELEASED_ENDPOINTS_ENABLED`. `GET /minutes` and `GET /divisions/{report_slug}/{division_number}` have their own settings, `IS_MINUTES_ENDPOINT_ENABLED` and `IS_DIVISION_ENDPOINT_ENABLED`.

Findings from the 12 November 2026 check:

- Two statements sequentially scan a table that grows with every question report: `report_put_to_ministry_report_counts` on `report_put_to` and `report_participant_ministry_report_counts` on `report_participant`, both behind `GET /offices/ministries`. Each aggregates every row, so no index removes the scan.
- `minutes_count_filtered` and `divisions_count_filtered` scan `minutes` and `division`, and a `status` filter on `minutes` or a `parliament_number` filter on `division` has no index. `minutes` gains one row per sitting date and `division` one row per recorded vote, so both stay small.
- `acts_by_ids`, `acts_all`, `ministries_by_ids`, `ministries_all`, and `ministry_see_alsos_by_ministry_id` scan tables of 5 to 523 rows that do not grow with the corpus.
- Every other statement uses an index. No migration is proposed.

## Full-text search and planner traps

- **Text search configuration and slash-joined words.** The database default configuration is `simple`, so the API passes `'english'` explicitly (`literal_column("'english'")` in `api/utils/text_search.py`). Stored columns `speech.transcript_tsv` and `report.title_tsv` run `regexp_replace` to insert a space after each slash inside a letter-bearing run (scraper revision `bc992503025f`, 7 December 2026), so `Malay/Muslim` indexes both words instead of one `file` token. Digit-only runs (`1/2`, `24/7`, `12/2020`) stay one token (Royce's ruling of 7 December 2026). The API matches this rule when parsing queries (`_get_query_to_parse` in `api/utils/search_query.py`) and marking headlines (`get_headline` and `get_all_matches_marked_text` in `api/utils/text_search.py`).
- **Quoted words in capitals.** The index holds stems in small letters, so `"CASE"` reads every paragraph that holds case, cases or cased, and the capitals are checked in the printed text. `_get_exact_form_match` in `api/utils/text_search.py` puts a `LIKE '%CASE%'` before the regular expression. Only a quoted term that is one word of two to five capitals takes this path ([ADR 0017](adr/0017-quoted-initials-match-capitals.md)). On 200,000 made-up paragraphs, 141,522 of them with the stem and 502 with the capitals, the count took 0.8 s with it and 5.9 s without (16 December 2026, local Postgres 17). Keep it a `LIKE`: Postgres costs `strpos(...) > 0` as two operations and runs it after the regular expression, which took 5.0 s.
- **Bind `speech.sitting_date` bounds as timestamps.** Date-range bounds on `speech.sitting_date` must bind as midnight `timestamp without time zone`, not `date`. Bound as `date`, `ix_speech_transcript_tsv_sitting_date_rum` rejects the predicate and Postgres filters every GIN match in the heap ("housing" in 2020 read 36,873 buffers vs 1,314 with timestamps). Untyped literals in plain `EXPLAIN` hide the bug.
- **Planner fences (`+ 0` and zero interval) and `WITH TIES`.**
  - Relevance speech search adds `+ 0` to `<=>` for member filters, searches inside a report list (a Ministry, an Act, an asker or one report) unless a word has a quote or in-word punctuation, quoted `OR` searches, distance connectors, wildcard words, a report type with a hyphenated word, and dated searches with quotes or in-word punctuation (`covid-19`, `re-employment`, `5,000`), so Postgres filters before sorting instead of walking the rum index in rank order. Plain-word dated searches omit `+ 0` (since 30 November 2026) so wide ranges can walk the rum index. A plain ASCII search over a Parliament or a date range that spans two to 40 calendar years and starts in 1965 or later also filters the sitting years inside `ix_speech_transcript_tsv_rum` (`ARRAY[...] && ARRAY[...]`, written as the index declares it), and a Parliament search filters by its first and last report dates, read by one extra `min` and `max` statement, instead of joining `report`.
  - Date-ordered `GET /search/reports` and `GET /people/{person_id}/reports` add a zero interval (`_NO_DURATION` in `api/crud/report.py`, shown as `make_interval(secs=>0.0)` in compiled SQL) to `report.sitting_date` so Postgres does not walk `ix_report_sitting_date_parliament_number` and filter rows in the heap. `GET /search/reports` cuts with `FETCH FIRST ... ROWS WITH TIES` before ranking so ties on the boundary date are kept.
  - Member-filtered speech searches sort on `speech.sitting_date` directly rather than walking `ix_speech_transcript_tsv_sitting_date_rum` (57,000 buffers vs 4,400 for person 29).
- **Newest-first two-step Parliament walk.** Since 1 November 2026, newest-first word search queries the newest reached Parliament first (using `ix_report_sitting_date_parliament_number` for its start date), then queries earlier dates in a second step only if the page or the 1,001-row capped count is still short.
- **`rum` 1.3.15 prefix crash.** A prefix that takes in common words can crash the whole database when a rum index reads it. A tsquery that may hold one is written `@@@` instead of `@@`, which the GIN index serves and no rum index does. Never write `@@` against `speech.transcript_tsv` for such a tsquery ([ADR 0014](adr/0014-search-reads-legal-proximity-and-truncation.md)).
- **`rum` 1.3.15 quoted-`OR` bug.** `rum` 1.3.15 drops rows when one scan holds two full-text conditions and one is a phrase. Per-group `OR` checks use `ts_match_vq(...)` (not indexed), and every quoted `OR` search ranks after filtering (`+ 0`).
- **`MATERIALIZED` CTEs.** `GET /reports/{report_slug}/matched-words` reads a report's speeches through `ix_speech_report_id` inside a `MATERIALIZED` CTE so Postgres does not intersect with `ix_speech_transcript_tsv`. Its quoted terms check only the text, so that read uses the index without a CTE. Seat-filtered search folds distinct seat names and computes per-Membership sitting spans inside `MATERIALIZED` CTEs backed by `ix_attendance_speaker_id`.
- **Negation-only queries.** Queries such as `-coe` compile to a `T` (match-all) `querytree` that GIN cannot serve, falling back to a sequential scan. The API does not work around this ([ADR 0003](adr/0003-search-indexes-in-scraper.md)).
- **Match counts and latency.** Match counts cap at 1,001 (`LIMIT 1001`) because exact counts time out on common words; a quoted phrase alone in Report matches, found in more than 500 paragraphs, caps at the first hundred at or above the page's last report, plus one, because proving more costs most of the search; a phrase in 500 paragraphs or fewer is counted exactly. The 500-paragraph question reads the paragraph index up to 501 rows (those of the listed reports only under a filter that leaves 8,000 candidates or fewer) and fetches text only for a phrase with a word the index cannot see: 434 to 1,558 pages for the seven phrases measured that are walked, 75 to 6,734 for the eight that are not (desktop copy). Relevance search takes 0.1 to 6.3 s on production across tested shapes, while date-order search stays under 1 s. On production after the migration, on 18 October 2026 at 18:54, each statement of the API at `b5608fb` ran once under `EXPLAIN (ANALYZE, BUFFERS)` with a 60-second statement timeout: "government" oldest first 0.43 s (34.7 s before), newest first 0.47 s, relevance 0.45 s, count 0.69 s, Parliament 3 oldest first 0.07 s and newest first 0.06 s, 2020 oldest first 0.10 s and 1975 newest first 0.05 s; oldest first, "singapore" 0.82 s, "minister" 0.51 s, "housing" 0.22 s (18.7 s before), "covid" 0.18 s, and "online" 0.08 s. The date-order shapes without a Parliament filter read `ix_speech_transcript_tsv_sitting_date_rum`, and relevance and the count read `ix_speech_transcript_tsv_rum`.

## Production planner settings and the 29 October load test

Checked 11 December 2026 on production (2 GiB plan):

- `shared_buffers`: 390 MB
- `effective_cache_size`: about 1,171 MB
- `work_mem`: 2 MB
- `random_page_cost`: 1
- `max_connections`: 50

The October 2026 measurements ran on the earlier 1 GiB plan (`shared_buffers` 189 MB, `effective_cache_size` 568 MB, `work_mem` 2 MB, `random_page_cost` 1, and `max_connections` 25 with 3 reserved by DigitalOcean).

Session options in `api/database/engine.py`:

- **Main engine.** `default_transaction_read_only=on`, `statement_timeout=30000` (30 s), pool size 5 with max overflow 5.
- **Search engine.** `default_transaction_read_only=on`, `statement_timeout=10000` (10 s), `synchronize_seqscans=off` (capped-count sequential scans always start at block 0 and hit cached pages), `max_parallel_workers_per_gather=0` (avoids workers competing on one shared vCPU), `work_mem=8MB` (prevents rum sort spills at the 2 MB default; worst case 24 MB across 3 running searches), `jit=off` (on the 3 December restore JIT made no search faster and added up to about 0.5 s of compile to report matches with a question part; time drill statements with `SET jit = off` to match), `effective_io_concurrency=64` (a bitmap scan asks the disk for 64 pages at once where the server asks for 4, about 0.14 ms a page against 0.21 on the live database on 24 December 2026), pool size 3 with max overflow 2.

**29 October 2026 load test.** Referenced by [database-upgrade.md](database-upgrade.md). Ran on production (1 GiB plan) from 02:53 to 02:57 UTC with no repeated URLs (46% speech search, 46% report title search, 8% matched words). `_MAX_RUNNING_SEARCHES` stays at 3: at 1, 2, and 3 concurrent searches, speech search 95th percentile was 2.72, 4.17, and 5.31 s (1.10, 1.54, and 1.74 s without a seat filter; seat filtering was optimised later that day). Report pages stayed at or under 0.31 s at the 95th percentile, with zero 429, 503, or 5xx responses. On a 1-CPU / 1-GB scratch container, throughput peaked at 20.7 searches/s at 2 and 3 concurrent searches and dropped to 13.5 at 8, where the first `503 search.timed_out` appeared.

## Deliberately not indexed

- `sitting` (1,719 rows): a sequential scan is cheap, and `sitting_pkey` serves joins.
- `report.report_id` and `speaker.person_id`: already indexed (unique on `report_id`).
- `attendance.location_name` for `GET /people`: `ix_attendance_location_name_speaker_id` serves the search seat filter's exact match (`CRUDMembership.get_all_by_location_name`), while `GET /people`'s `constituency` filter runs `location_name ILIKE '%x%'` (`api/crud/membership.py:75`), which a B-tree index cannot serve.
- `report_put_to` and `report_participant` for `GET /offices/ministries`: the two ministry-count aggregates read every row of each table (`ANSWERER` is 38% of `report_participant`), so no index removes the scan. The ministry pages cache in process until a refresh run (`fill_ministry_caches` in `api/services/office.py`), absorbing the scans.
- `minutes.status` and `division.parliament_number`: both tables stay small (one row per sitting date or recorded vote).
- Small lookup tables (`act`, `ministry`, `ministry_see_also`): 5 to 523 rows, scanned sequentially by Postgres choice.
