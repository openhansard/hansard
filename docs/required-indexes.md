# Required indexes

The API is read-only (ADR 0001) and cannot create indexes. ADR 0003 gives the scraper ownership of every index the API relies on, as Alembic migrations. This file lists them: thirteen indexes and the `rum` extension, each with the exact definition, the endpoints that need it, the SQL the API sends, and the plan Postgres chooses for that SQL on the production database. Two more, `ix_speech_transcript_fts` and `ix_report_title_fts`, indexed `to_tsvector('english', ...)` over the raw text, which no API statement writes, and scraper migration `12a74b358dfc` dropped them in December 2026. The ninth, `ix_speech_transcript_tsv_sitting_date_rum`, reads the column `speech.sitting_date`. Scraper migration `c93f77e499cc` added both to production on 18 October 2026; see its section below. The SQL was captured by compiling each SQLModel statement from `api/crud/` with the Postgres dialect and literal parameters. The plans dated 14 October 2026 are plain `EXPLAIN`s taken read-only after the indexes were built, so no query was executed. The speech word search changed on 17 and 18 October 2026, and its date order changes again with the sitting-date index; "Ranking cost" holds its order clauses and timings. Five scraper migrations of 30 October 2026 change or add more indexes; they reached production on 31 October 2026 and are listed under "Indexes added on 31 October 2026". One more scraper migration, `52f4f7b77f1f` on the scraper's `feat/asked-by` branch, adds the table `report_asker`; production does not have it yet, and its indexes are listed under "Indexes of report_asker". The scraper's migration `c9e3a7d5f2b8` adds the table `report_asker_repeat`, listed under "Indexes of report_asker_repeat". The indexes of the tables behind the unreleased endpoints (report links, leave and seats, bills and Acts, offices, attached files, divisions and minutes) are in the sections from "Tables of the unreleased endpoints"; they were checked on the local copy `hansard_positions` only, not on production.

Every index here except `ix_speech_transcript_tsv_sitting_date_rum` and the indexes of `report_asker` exists and is valid on production, and `alembic check` is clean against production. The scraper declares each one on its SQLModel classes. Five migrations built them:

- Scraper commit `1f0d8ef` (`feat: add the indexes the read API relies on`, Alembic revision `e5a9c3b7d216`) created seven on 14 October 2026, from 11:01 to 11:07 SGT (392 seconds in total).
- Commit `e856c26` (revision `f2b8d4a6c913`) added the stored column `speech.transcript_tsv` and `ix_speech_transcript_tsv`. Production took the upgrade on 17 October from 13:44 to 14:00 SGT, together with the attendance constraint (23 minutes; the column rewrites `speech`).
- Commit `aed4137` (revision `50505c58da5d`, after `641870b78b3f`) created the `rum` extension and `ix_speech_transcript_tsv_rum`, then ran `ANALYZE speech`. Production took it on 18 October 2026 from 08:00:34 to 08:04:26 SGT (3 minutes 52 seconds). The index is valid at 222 MB, on `rum` 1.3 (DigitalOcean Postgres 17).
- Commit `7dbfc78` (revision `8281c763bb21`) added the stored column `report.title_tsv` and `ix_report_title_tsv`. Production took it on 21 October 2026 from 02:06 to 02:09 UTC (202 seconds).
- Commit `d0ffc82` (revision `6b3a29f6f809`) rebuilt `ix_speech_speaker_id` and `ix_attendance_speaker_id` under the same names and key columns with `INCLUDE` columns, and added `ix_report_id_parliament_number`, so the reads behind `GET /people/{person_id}` are index-only scans. Production took it on 21 October 2026 from 13:13:26 to 13:13:45 SGT (19 seconds). Postgres does not deduplicate an index with `INCLUDE` columns, so the two rebuilt indexes are three to six times their old size.

| Index | Table | Size on production |
|---|---|---|
| `ix_speech_report_id` | `speech` | 8152 kB |
| `ix_speech_speaker_id` | `speech` | 25 MB (8448 kB before `INCLUDE`) |
| `ix_attendance_sitting_id` | `attendance` | 944 kB |
| `ix_attendance_speaker_id` | `attendance` | 6072 kB (1056 kB before `INCLUDE`) |
| `ix_report_id_parliament_number` | `report` | 1040 kB |
| `ix_report_sitting_date_parliament_number` | `report` | 352 kB |
| `ix_report_title_tsv` | `report` | 1768 kB on the scratch copy |
| `ix_speech_transcript_tsv` | `speech` | 94 MB on the rehearsal copy, not read on production |
| `ix_speech_transcript_tsv_rum` | `speech` | 222 MB |
| `ix_speech_transcript_tsv_sitting_date_rum` | `speech` | 415 MB |

The API no longer waits on any listed index. B1 and B2 are verified: on 14 October 2026 `GET /search/speeches` answered 200 with results against production for "housing estate" and for "housing" filtered to person 149. One limit remains, in the "Ranking cost" section: relevance search takes 0.1 to 6.3 s on production in every shape tested, against the 300 ms target. Oldest-first search on one of the ten most common words passed the 30-second timeout until the sitting-date index reached production on 18 October 2026. Since then every date-order shape measured there takes under 1 s.

Facts that apply to every plan below:

- Besides these indexes, the tables keep their primary keys, `report.report_id` (unique) and `speaker.person_id`.
- `speech` holds about 1.07 million rows and `report` 41,809 on 14 October 2026.
- The database default text search configuration is `simple`. The API names `english` explicitly as a SQL literal (`literal_column("'english'")` in `api/crud/text_search.py`). Neither search builds the vector. Report title search reads the stored column `report.title_tsv` and speech search reads `speech.transcript_tsv`, which hold `to_tsvector('english'::regconfig, CASE WHEN strpos(title, '/') = 0 THEN title ELSE regexp_replace(title, '(?<=[[:alnum:]])(?<=[[:alpha:]][[:alnum:]/]*)/(?=[[:alnum:]])|(?<=[[:alnum:]])/(?=[[:alnum:]])(?=[[:alnum:]/]*[[:alpha:]])', '/ ', 'g') END)` and the same expression over `transcript`, so only the query side, `websearch_to_tsquery('english', ...)`, names `english`. The `regexp_replace` puts a space after each slash between letters or digits whose run of letters, digits and slashes holds a letter, because Postgres's parser reads `Malay/Muslim` as one word of type `file` that no search for Muslim finds (scraper revision `bc992503025f`, 7 December 2026). A run with no letter, such as `1/2`, `24/7` or `12/2020`, stays one word, so a typed number pair finds only the pair as printed (Royce's ruling of 7 December 2026). The API matches it on the query side: a typed slash-joined word with a letter in it becomes a quoted phrase of its parts (`_get_query_to_parse` in `api/utils/search_query.py`), and headlines parse the text split the same way (`get_headline` and `get_all_matches_marked_text` in `api/utils/text_search.py`).
- The API sets a 30-second statement timeout. Before the GIN index existed, the speech full-text query exceeded it on the shared database, so `GET /search/speeches` answered `503 search.timed_out`. Run once through psql with no timeout on 13 October 2026, the relevance-sorted speech query for "housing estate" in Parliament 8 took 394 seconds.
- Production analysed `speech` on 18 October 2026, as the last step of the rum migration. Until then `transcript_tsv` had no statistics: production held no `pg_stats` row for it, and the last autoanalyse ran on 16 October, before the column existed. The plans dated 14 October were taken earlier still, and their full-text row estimates are far too low (27 estimated against 4,822 matches for "housing estate").

## ix_speech_report_id

```sql
CREATE INDEX ix_speech_report_id ON speech (report_id);
```

Needed by `GET /reports/{report_slug}` and `GET /reports/{report_slug}/matched-words`. The second reads the report's speeches through this index in a `MATERIALIZED` CTE before it tests them against the search words, because without the CTE the planner joins the bitmap with `ix_speech_transcript_tsv`, and for a common word that index scan alone took 180 to 500 ms on the scratch copy, against 10 to 15 ms this way. `GET /search/speeches` also joins `speech` to `report` on this column when a filter reads `report`: a Parliament, and for a member's speeches without search words a date range or a report type too. `GET /parliaments`, `GET /sittings/{sitting_date}` and `GET /search/reports` decide whether a Report has text with an `EXISTS` on `speech.report_id`, one index probe per Report.

Before the index existed, `speech_by_report_id` scanned all of `speech` for one report's speeches. It now reads the report's rows through the index.

```sql
-- speech_by_report_id (GET /reports/{report_slug})
SELECT speech.id, speech.ordinal, speech.speaker, speech.transcript, speech.report_id, speech.speaker_id  FROM speech  WHERE speech.report_id = 27549 ORDER BY speech.ordinal;
```

```text
-- speech_by_report_id (GET /reports/{report_slug})
Sort  (cost=72.03..72.25 rows=87 width=405)
  Sort Key: ordinal
  ->  Index Scan using ix_speech_report_id on speech  (cost=0.43..69.23 rows=87 width=405)
        Index Cond: (report_id = 27549)
```

## ix_speech_speaker_id

```sql
CREATE INDEX ix_speech_speaker_id ON speech (speaker_id) INCLUDE (report_id);
```

Needed by `GET /people/{person_id}`, `GET /people/{person_id}/reports` and `GET /search/speeches` when `person_id` is given, with or without search words.

Both endpoints start with `speech_counts_by_report`, which filters `speech.speaker_id`. Before the index existed it scanned the whole table.

```sql
-- speech_counts_by_report (GET /people/{person_id} and GET /people/{person_id}/reports)
SELECT speech.report_id, count(*) AS count_1  FROM speech  WHERE speech.speaker_id IN (1349) GROUP BY speech.report_id;
```

On 20 October 2026 `speech_counts_by_parliament` changed to count speeches per report before joining `report`, so the join reads each report once instead of once per speech. Before, it joined every speech to `report`: 4,412 primary-key lookups and two parallel workers for person 383, 112 ms on production. For a member with many speeches the planner overestimated the reports (4,463 expected for 1349) and hashed a sequential scan of `report`, as the old statement did for person 29 (see "Ranking cost"). Every person's counts were identical before and after the change. On 21 October 2026 the join went. Both endpoints now count the member's speeches per report in this statement, and the service sums them per Parliament (`GET /people/{person_id}`) or pages through them (`GET /people/{person_id}/reports`) with the next statements, which read `report` only. Every person's `GET /people/{person_id}` and every page of `GET /people/{person_id}/reports` were identical before and after the change.

Until scraper revision `6b3a29f6f809` the index held `speaker_id` only, so this statement read each of the member's speech rows from the heap for its `report_id`, scattered across a table larger than production's memory. With `INCLUDE (report_id)` it is an index-only scan with no heap fetches. `EXPLAIN (ANALYZE, BUFFERS)` on production, second run, 21 October 2026, shared buffers and time before and after: person 29 6,647 to 112 buffers (75 to 9.0 ms), person 137 3,304 to 53 (9.1 to 4.4 ms), person 170 8,115 to 108 (178 to 12 ms), person 383 2,671 to 31 (16 to 3.6 ms). The builds had just loaded the new indexes into memory, so these are warm timings. On the scratch copy with every shared buffer of the database evicted first, person 170's statement went from 1,125 to 7.9 ms, and its `GET /people/{person_id}` statements from 1,236 to 477 ms in total, before the attendance indexes were rebuilt. The day before, heavy members' pages took 2.2 to 5.3 s on the live site. Plain `EXPLAIN` on the scratch copy:

```text
-- speech_counts_by_report, scratch copy
HashAggregate  (cost=223.17..273.14 rows=4997 width=12)
  Group Key: report_id
  ->  Index Only Scan using ix_speech_speaker_id on speech  (cost=0.43..190.56 rows=6522 width=4)
        Index Cond: (speaker_id = 1349)
```

```sql
-- person_reports (GET /people/{person_id}/reports)
SELECT report.id  FROM report  WHERE report.id = ANY (ARRAY[...]) ORDER BY report.sitting_date + make_interval(secs=>0.0) DESC, report.speech_number DESC, report.id   LIMIT 21 OFFSET 0;
```

The array holds the report ids that `speech_counts_by_report` returned; `...` stands for the 583 ids of member 1349. This statement reads no `speech` row. The sort key has zero added so the planner cannot walk `ix_report_sitting_date_parliament_number` backward and test each report against the id list, which it chose for member 1349 and person 29 when the key was the plain column: 14,453 buffers for person 29's first page against 639 with the zero added. The sort reads `sitting_date` and `speech_number` from the heap, so the planner now finds the rows through the smaller `ix_report_id_parliament_number` instead of `report_pkey`. Plain `EXPLAIN` on the scratch copy, not yet captured on production:

```text
-- person_reports (GET /people/{person_id}/reports), scratch copy
Limit  (cost=1905.76..1905.82 rows=21 width=16)
  ->  Sort  (cost=1905.76..1907.22 rows=583 width=16)
        Sort Key: ((sitting_date + '00:00:00'::interval)) DESC, speech_number DESC, id
        ->  Bitmap Heap Scan on report  (cost=153.30..1890.05 rows=583 width=16)
              Recheck Cond: (id = ANY ('{...}'::integer[]))
              ->  Bitmap Index Scan on ix_report_id_parliament_number  (cost=0.00..151.70 rows=583 width=0)
                    Index Cond: (id = ANY ('{...}'::integer[]))
```

```sql
-- report_parliament_numbers (GET /people/{person_id})
SELECT report.id, report.parliament_number  FROM report  WHERE report.id = ANY (ARRAY[...]);
```

The array holds the report ids from `speech_counts_by_report`; `...` stands for the 583 ids of member 1349. Since scraper revision `6b3a29f6f809` the planner answers it from `ix_report_id_parliament_number` alone, an index-only scan with no heap fetches; before, it read `report` by primary key. `EXPLAIN (ANALYZE, BUFFERS)` on production, second run, 21 October 2026, before and after: person 29 687 to 89 buffers (115 to 1.1 ms), person 137 1,058 to 71 (54 to 1.5 ms), person 170 1,714 to 181 (879 to 2.8 ms), person 383 983 to 125 (456 to 3.3 ms). Before, this statement read 229 to 790 buffers from disk even on a second run. Plain `EXPLAIN` on the scratch copy:

```text
-- report_parliament_numbers (GET /people/{person_id}), scratch copy
Index Only Scan using ix_report_id_parliament_number on report  (cost=0.29..157.53 rows=583 width=8)
  Index Cond: (id = ANY ('{...}'::integer[]))
```

`GET /search/speeches` with a `person_id` and no search words also uses this index. The statement filters `speech.speaker_id`, keeps the Parliament, date and report type filters through the join to `report` (with none of them set it has no join, see below), and orders by `speech.sitting_date`, newest first or oldest first, then `speech.id`. The sort key is the speech's own date, which equals its report's date on every row. Until 21 October 2026 it was a scalar subquery on `report`, because with the joined column `report.sitting_date` the planner walks `ix_report_sitting_date_parliament_number` backward and filters speeches one at a time: 9.2 seconds for person 29 against 127 ms for the subquery form on 14 October 2026. That reason does not apply to `speech.sitting_date`: no index orders speeches by it without search words, so the planner reads the member's speeches through `ix_speech_speaker_id` and keeps the top 21 in a sort. The subquery ran once for each of the member's speeches (12,457 times and 37,371 buffers for person 29), the join still hashed a sequential scan of `report`, and the plan's cost for the heavy members crossed `jit_above_cost`, so JIT fired. `EXPLAIN (ANALYZE, BUFFERS)` on the scratch copy, third run, not yet captured on production, for person 29 (12 Memberships, 12,457 speeches), page 1:

```sql
-- speech_search_filters_person (GET /search/speeches?person_id=29)
SELECT speech.id, speech.ordinal, speech.speaker, speech.transcript, speech.kind, speech.sitting_date, speech.report_id, speech.speaker_id FROM speech WHERE speech.report_id IS NOT NULL AND speech.speaker_id IN (30, 91, 158, 229, 308, 382, 462, 552, 644, 743, 846, 956) ORDER BY speech.sitting_date DESC, speech.id LIMIT 21 OFFSET 0;
```

```text
-- speech_search_filters_person (GET /search/speeches?person_id=29), scratch copy, not yet captured on production
Limit  (cost=41874.18..41874.23 rows=21 width=408) (actual time=5.221..5.224 rows=21 loops=1)
  Buffers: shared hit=3913
  ->  Sort  (cost=41874.18..41912.06 rows=15155 width=408) (actual time=5.221..5.222 rows=21 loops=1)
        Sort Key: sitting_date DESC, id
        Sort Method: top-N heapsort  Memory: 42kB
        Buffers: shared hit=3913
        ->  Bitmap Heap Scan on speech  (cost=218.62..41465.57 rows=15155 width=408) (actual time=0.873..3.459 rows=12457 loops=1)
              Recheck Cond: (speaker_id = ANY ('{30,91,158,229,308,382,462,552,644,743,846,956}'::integer[]))
              Filter: (report_id IS NOT NULL)
              Heap Blocks: exact=3867
              Buffers: shared hit=3913
              ->  Bitmap Index Scan on ix_speech_speaker_id  (cost=0.00..214.80 rows=15155 width=0) (actual time=0.523..0.523 rows=12457 loops=1)
                    Index Cond: (speaker_id = ANY ('{30,91,158,229,308,382,462,552,644,743,846,956}'::integer[]))
                    Buffers: shared hit=46
Planning Time: 0.054 ms
Execution Time: 5.258 ms
```

Before and after on the scratch copy, interleaved, 10 rounds, medians: person 170 55 to 38 ms and 59,003 to 4,617 buffers, with JIT gone; person 170 oldest first 47 to 23 ms; person 170 page 50 (`OFFSET 980`) 56 to 37 ms; person 29 53 to 42 ms and 48,552 to 3,949 buffers; person 349 43 to 24 ms and 66,579 to 3,372 buffers; person 547 (14 speeches) 1.4 to 1.1 ms. The pages were identical for all 573 people with memberships, 14,161 inputs over both sorts, no filter, Parliament 14, 2020, written answers and one report.

On 21 October 2026 the join to `report` went from this statement, its count and its per-report count whenever no Parliament, date or report type filter is set. The join only checked that the speech has a report, and `speech.report_id` is a foreign key to `report`, so `speech.report_id IS NOT NULL` keeps the same rows (the scratch copy has no null `report_id`). With the join, the planner chose between two plans: for 304 of the 532 people with speeches a parallel plan (Gather Merge, then one `report_pkey` probe per row on the page), and otherwise a hash join over a sequential scan of all of `report` (6,208 buffers). Without it, no person's page or count plans a parallel worker, and the plan above reads only the member's speeches. Interleaved on the scratch copy, 10 rounds, warm medians, page 1: person 152 (346 speeches) 4.9 to 1.7 ms, person 348 10.8 to 1.8, person 221 10.1 to 4.4, person 29 9.6 to 5.8, person 170 10.9 to 7.1, person 170 page 50 11.3 to 8.2; the capped counts 1.8 to 4.9 ms before, 0.9 to 2.0 after, and person 29's count 909 to 422 buffers. With every shared buffer of the database evicted first (3 rounds), the pages were within noise of each other, but without the join a plan can no longer fall back to the hash join, which took person 221 to 204 ms when workers were off. A 3-round sweep of page 1 for all 532 people took 1,910 ms in total before and 971 after (median person 3.6 to 1.3 ms), and no person got slower by more than 1 ms. 7,798 inputs were identical before and after: every person with Memberships over both sorts and pages 1, 2 and 50, with and without excluded reports, their counts and one report each, and the word search pages and counts listed under "Ranking cost". The earlier statement measured on production on 14 October 2026, warm, third run: page 1 for person 29 124 ms, page 50 144 ms, person 568 (39 speeches) 1.3 ms, person 29 with Parliament 5 19 ms.

Also on 21 October 2026 the search engine's connection options gained `-c max_parallel_workers_per_gather=0`, so no search statement plans parallel workers. Production's database has one shared vCPU, where two workers and their leader take turns on the one core, and it did launch workers: the old `speech_counts_by_parliament` ran two for person 383 (above). After the join went, the only search statements that still planned workers on the scratch copy were a member's speeches with a Parliament or a date range, which keep the join. Even with eight cores the workers lost: the page statement for person 29 in Parliament 12 took 12.1 ms with them and 6.3 ms without, person 170 in 2020 13.5 and 8.8 ms (10 interleaved rounds, warm medians). Under `EXPLAIN ANALYZE` each of the three processes spent about 5.6 ms in its share of the sort, so on one core the parallel plan would need about 17 ms of CPU before the join, against 5.2 ms for the whole serial plan. Through the API, interleaved, two passes of 8 rounds, warm medians: those two searches 18.6 to 13.0 ms and 26.5 to 16.0 ms. The other 52 search cases, speech search with and without words and with each filter, report title search and the counts inside them, plan no workers and stayed within noise; the largest move was plain "government" at 103 and 93 ms. The main engine keeps the default: its only statements that plan workers are the two whole-table counts of `GET /coverage`, which run at startup and then after each refresh run, and there the workers win on the scratch copy (40 against 88 ms for one count under `EXPLAIN ANALYZE`, 129 against 143 ms for the endpoint). On one core they would cost about the same as the serial plan (three processes of 31 ms against 76 to 88 ms), which is not worth a setting.

On 29 October 2026 a load test found no room above three searches at once, so `_MAX_RUNNING_SEARCHES` stays at 3. It ran on production through the public API from 02:53 to 02:57 UTC. The test sent no URL twice, Cloudflare served none from its cache, and the mix was 46% speech search, 46% report title search and 8% matched words. At one, two and three searches at once, speech search took 2.72, 4.17 and 5.31 s at the 95th percentile, and 1.10, 1.54 and 1.74 s without a seat filter. The seat filter (`constituency`, about a tenth of the speech searches) sets that tail. Its median was 2.5 s at one search at once, 3.8 s at two and 5.3 s at three, and the slowest took 11.6 s in all, each statement inside the 10-second timeout. It is slow with nothing else running, so the fix there is its query plan, not the limit. Report pages took at most 0.31 s at the 95th percentile for the HTML and `GET /reports/{report_slug}` together, and no request answered 429, 503 or a 5xx. Levels above three ran on the scratch copy, with its container limited to 1 CPU and 1 GB and the API's sessions set to production's `work_mem` of 2 MB and `random_page_cost` of 1. Throughput peaked at 20.7 searches a second at two and three at once and fell to 13.5 at eight, where the first `503 search.timed_out` came. Over all searches, production's 95th percentile was 2.5 to 4.3 times the copy's at one to three, which puts four at 4.3 to 7.3 s. A higher limit would also need connections. The main engine's default pool of 5 with an overflow of 10, the search pool of 3 with an overflow of 2 and the refresh job's one or two come to 21 or 22. DigitalOcean allows 22 on the 1 GiB plan. That plan was confirmed on 29 October 2026, when `SHOW max_connections` on production returned 25, of which DigitalOcean reserves 3. After the test the main engine was capped at a pool of 5 with an overflow of 5, which brings the worst case to 17.

Later on 29 October 2026 the seat filter stopped folding the seat name of every one of the 139,189 attendance rows, which it had done in each of a seat search's four statements. The Membership lookup now folds each distinct name once, 149 names and the null, in a `MATERIALIZED` CTE and matches attendance rows to the names that fold to the seat. The page, the count and the per-report counts read each Membership's first and last sitting at the seat from a `MATERIALIZED` CTE limited to the search's own Memberships, which `ix_attendance_speaker_id` serves. Without `MATERIALIZED` the planner misjudged how many speeches a phrase matched and recomputed the spans for each one. `EXPLAIN (ANALYZE, BUFFERS)` on the scratch copy with production's session settings, warm, median of three runs, statement by statement (Membership lookup, page, count, per-report counts):

| Search | Before | After |
|---|---|---|
| "haze", Bishan-Toa Payoh | 170, 168, 175, 163 ms | 68, 30, 28, 21 ms |
| No words, Hougang | 168, 241, 177, 191 ms | 69, 93, 16, 8 ms |
| "public transport", Potong Pasir, newest first | 165, 165, 166, 172 ms | 69, 16, 15, 18 ms |

Shared buffer hits rose, to 12,336 from 1,619 for the Bishan-Toa Payoh page, because the span CTE probes `sitting_pkey` once for each of the Memberships' attendance rows, where the old plan hashed all 1,758 sittings. Those probes hit the same few pages of a small table. 55 seat searches gave the same answers before and after: the page, the next page flag, the capped and uncapped counts, the per-report counts and the full ordered list of up to 1,001 matches. They covered renamed and split seats, 8 of the 12 Memberships that sat for two seats in one Parliament, Speakers' seats, a seat with a person, with words, with no words, with dates, a Parliament, a report type and one report, and a seat that does not exist.

## ix_attendance_sitting_id

```sql
CREATE INDEX ix_attendance_sitting_id ON attendance (sitting_id);
```

Needed by `GET /sittings/{sitting_date}`, and by `GET /reports/{report_slug}` for the seat on each division vote, which joins `sitting` by date and reads that sitting's rows through this index.

```sql
-- attendance_by_sitting_id (GET /sittings/{sitting_date})
SELECT attendance.id, attendance.speaker_name, attendance.location_name, attendance.is_present, attendance.sitting_id, attendance.speaker_id  FROM attendance  WHERE attendance.sitting_id = 5852 ORDER BY attendance.is_present DESC, attendance.speaker_name;
```

```text
-- attendance_by_sitting_id (GET /sittings/{sitting_date})
Sort  (cost=79.97..80.16 rows=76 width=40)
  Sort Key: is_present DESC, speaker_name
  ->  Index Scan using ix_attendance_sitting_id on attendance  (cost=0.29..77.59 rows=76 width=40)
        Index Cond: (sitting_id = 5852)
```

## ix_attendance_speaker_id

```sql
CREATE INDEX ix_attendance_speaker_id ON attendance (speaker_id) INCLUDE (is_present, sitting_id, location_name);
```

Needed by `GET /people/{person_id}`, for `attendance_counts_by_parliament` (twice, present and absent) and for the Membership's location names (`SELECT DISTINCT speaker_id, location_name FROM attendance WHERE speaker_id IN (...) AND location_name IS NOT NULL`). Since scraper revision `6b3a29f6f809` the `INCLUDE` columns let all three read the index alone. Since 29 October 2026 the seat filter on `GET /search/speeches` reads its Memberships' sittings at the seat through it too, as an index-only scan. `EXPLAIN (ANALYZE, BUFFERS)` on production, second run, 21 October 2026, shared buffers and time before and after:

| Person | Location names | Present count | Absent count |
|---|---|---|---|
| 29 | 1,341 to 49 (44 to 1.9 ms) | 3,280 to 1,988 (45 to 16 ms) | 3,754 to 2,462 (13 to 17 ms) |
| 137 | 678 to 22 (16 to 1.0 ms) | 2,097 to 1,441 (10 to 9.8 ms) | 824 to 168 (2.6 to 1.0 ms) |
| 170 | 988 to 32 (68 to 1.6 ms) | 2,493 to 1,537 (96 to 18 ms) | 2,679 to 1,723 (28 to 6.7 ms) |
| 383 | 289 to 12 (3.1 to 0.7 ms) | 1,070 to 793 (25 to 12 ms) | 305 to 28 (0.8 to 0.5 ms) |

What the counts still read is one probe of `ix_report_sitting_date_parliament_number` per attended sitting, plus `sitting` (the absent count also probes `sitting_pkey`). Cutting that further means changing the statement, not adding an index.

```sql
-- attendance_counts_by_parliament (GET /people/{person_id})
SELECT anon_1.parliament_number, count(*) AS count_1  FROM attendance JOIN sitting ON sitting.id = attendance.sitting_id JOIN LATERAL (SELECT DISTINCT report.parliament_number AS parliament_number  FROM report  WHERE report.sitting_date = to_date(sitting.sitting_date, 'DD-MM-YYYY')) AS anon_1 ON true  WHERE attendance.speaker_id IN (1349) AND attendance.is_present IS true GROUP BY anon_1.parliament_number;
```

On 20 October 2026 this statement changed to find each attended sitting's Parliament with a range on `report.sitting_date`, one probe of `ix_report_sitting_date_parliament_number` per sitting. Before, it built `DISTINCT sitting_date, parliament_number` over every report and joined through `CAST(sitting_date AS DATE)`, which no index serves. That read all 46,649 index entries for each of the endpoint's two attendance statements, 43 to 301 ms each on production for person 383. A member present at every one of the 1,719 sittings would probe about as many entries as the old statement read.

On 21 October 2026 the range became an equality, `report.sitting_date = to_date(sitting.sitting_date, 'DD-MM-YYYY')`. Every report's `sitting_date` is midnight (41,838 of 41,838 on the scratch copy, and `GET /sittings/{sitting_date}` already assumes it), so the same reports match: the counts are identical for all 573 people, present and absent. For the present count of 177 of those people the range estimated a cost of 107,973 to 396,184, above the default `jit_above_cost` of 100,000, so Postgres compiled the statement: 9.6 ms of a 21.5 ms run for person 29, 18.0 of 53.5 for person 170. The equality estimates at most 55,246, 4 to 7 times lower, so nothing compiles. The probe per attended sitting and its buffers are the same. The plan below is a plain `EXPLAIN` on the scratch copy, after scraper revision `6b3a29f6f809`.

```text
-- attendance_counts_by_parliament (GET /people/{person_id}), scratch copy
HashAggregate  (cost=915.34..915.46 rows=12 width=12)
  Group Key: report.parliament_number
  ->  Nested Loop  (cost=17.15..906.10 rows=1848 width=4)
        ->  Hash Join  (cost=16.86..149.58 rows=154 width=9)
              Hash Cond: (sitting.id = attendance.sitting_id)
              ->  Seq Scan on sitting  (cost=0.00..128.19 rows=1719 width=13)
              ->  Hash  (cost=14.94..14.94 rows=154 width=4)
                    ->  Index Only Scan using ix_attendance_speaker_id on attendance  (cost=0.42..14.94 rows=154 width=4)
                          Index Cond: (speaker_id = 1349)
                          Filter: (is_present IS TRUE)
        ->  Unique  (cost=0.29..4.79 rows=12 width=4)
              ->  Index Only Scan using ix_report_sitting_date_parliament_number on report  (cost=0.29..4.73 rows=25 width=4)
                    Index Cond: (sitting_date = to_date((sitting.sitting_date)::text, 'DD-MM-YYYY'::text))
```

## ix_report_id_parliament_number

```sql
CREATE INDEX ix_report_id_parliament_number ON report (id) INCLUDE (parliament_number);
```

Needed by `GET /people/{person_id}`, for `report_parliament_numbers` (see `ix_speech_speaker_id`, which holds its statement, plan and production numbers). It sits beside `report_pkey` on the same key, because rebuilding the primary key with `INCLUDE` would mean dropping and revalidating the foreign keys that point at it. `person_reports` (`GET /people/{person_id}/reports`) also finds its rows through it, though it reads the heap for the sort.

## ix_report_sitting_date_parliament_number

```sql
CREATE INDEX ix_report_sitting_date_parliament_number ON report (sitting_date, parliament_number);
```

Needed by `GET /sittings/{sitting_date}`, `GET /reports/{report_slug}` (its previous and next links), `GET /sittings`, `GET /parliaments`, `GET /coverage`, `GET /people/{person_id}` (the attendance counts by Parliament) and the date filters and newest-first order of `GET /search/reports` and of `GET /search/speeches`, both without search words. With search words, a date-ordered title search adds zero to its sort key so that the planner cannot walk this index for the order (see `ix_report_title_tsv`), and a date-ordered speech search and the speech match count read it only for a Parliament's first and last sitting dates and for the Parliament of the latest sitting on or before the search's end date; the dates themselves filter `speech.sitting_date` (see `ix_speech_transcript_tsv_sitting_date_rum`).

The first version of this list named a single-column index on `report (sitting_date)`. The scraper builds this composite instead. On the rehearsal copy it served every statement the single column served. It also turned the per-Parliament statements (the Parliament list, the sittings list, the `DISTINCT sitting_date, parliament_number` subquery under the attendance counts) into index-only scans of 44 pages instead of 6,309 heap pages. On production a heap scan of `report` costs 0.4 to 1.4 seconds per statement, so that is the larger gain. A `(parliament_number, sitting_date)` index served fewer statements and was no better on any of them. The composite is 352 kB.

The date-ordered title search is repeated under `ix_report_title_tsv`, because the text predicate decides its plan and the sort key is kept off this index. The speech word search under a date range is in "Ranking cost". The `title_search_date` plans here and under `ix_report_title_tsv` are plain `EXPLAIN`s on the scratch copy, not yet captured on production.

```sql
-- report_by_sitting_date (GET /sittings/{sitting_date}, GET /reports/{report_slug})
SELECT report.id, report.volume_number, report.parliament_number, report.sitting_number, report.sitting_date, report.speech_number, report.title, report.subtitle, report.report_id, report.report_type, report.html_file_name, report.report_version  FROM report  WHERE report.sitting_date = '1993-10-12 00:00:00' ORDER BY report.speech_number, report.id;
```

```text
-- report_by_sitting_date (GET /sittings/{sitting_date}, GET /reports/{report_slug})
Sort  (cost=85.72..85.77 rows=21 width=192)
  Sort Key: speech_number, id
  ->  Bitmap Heap Scan on report  (cost=4.45..85.25 rows=21 width=192)
        Recheck Cond: (sitting_date = '1993-10-12 00:00:00'::timestamp without time zone)
        ->  Bitmap Index Scan on ix_report_sitting_date_parliament_number  (cost=0.00..4.45 rows=21 width=0)
              Index Cond: (sitting_date = '1993-10-12 00:00:00'::timestamp without time zone)
```

```sql
-- title_search_date (GET /search/reports)
SELECT anon_1.id, anon_1.volume_number, anon_1.parliament_number, anon_1.sitting_number, anon_1.sitting_date, anon_1.speech_number, anon_1.title, anon_1.subtitle, anon_1.report_id, anon_1.report_type, anon_1.html_file_name, anon_1.report_version  FROM (SELECT report.id AS id, report.volume_number AS volume_number, report.parliament_number AS parliament_number, report.sitting_number AS sitting_number, report.sitting_date AS sitting_date, report.speech_number AS speech_number, report.title AS title, report.title_tsv AS title_tsv, report.subtitle AS subtitle, report.report_id AS report_id, report.report_type AS report_type, report.html_file_name AS html_file_name, report.report_version AS report_version  FROM report  WHERE (report.title_tsv @@ websearch_to_tsquery('english', 'housing estate')) AND report.parliament_number = 14 ORDER BY report.sitting_date + make_interval(secs=>0.0) DESC  FETCH FIRST (21) ROWS WITH TIES) AS anon_1 ORDER BY anon_1.sitting_date DESC, ts_rank(anon_1.title_tsv, websearch_to_tsquery('english', 'housing estate')) DESC, anon_1.id  LIMIT 21 OFFSET 0;
```

```text
-- title_search_date (GET /search/reports)
Limit  (cost=68.28..68.29 rows=3 width=194)
  ->  Sort  (cost=68.28..68.29 rows=3 width=194)
        Sort Key: anon_1.sitting_date DESC, (ts_rank(anon_1.title_tsv, '''hous'' & ''estat'''::tsquery)) DESC, anon_1.id
        ->  Subquery Scan on anon_1  (cost=68.21..68.25 rows=3 width=194)
              ->  Limit  (cost=68.21..68.22 rows=3 width=286)
                    ->  Sort  (cost=68.21..68.22 rows=3 width=286)
                          Sort Key: ((report.sitting_date + '00:00:00'::interval)) DESC
                          ->  Bitmap Heap Scan on report  (cost=21.58..68.19 rows=3 width=286)
                                Recheck Cond: (title_tsv @@ '''hous'' & ''estat'''::tsquery)
                                Filter: (parliament_number = 14)
                                ->  Bitmap Index Scan on ix_report_title_tsv  (cost=0.00..21.58 rows=12 width=0)
                                      Index Cond: (title_tsv @@ '''hous'' & ''estat'''::tsquery)
```

`GET /search/speeches` without search words and without a `person_id`, and `GET /search/reports` without search words, order by `report.sitting_date` descending and filter by the Parliament, dates and report type. The planner walks this index backward and stops after the first few reports, so a page costs about 1 ms. These statements use the joined `report.sitting_date` as the sort key. A scalar subquery as the sort key, which the person shape used until 21 October 2026, took 480 ms for Parliament 9 on 14 October 2026. `EXPLAIN (ANALYZE, BUFFERS)` on production, warm, third run:

```sql
-- speech_filters_parliament (GET /search/speeches?parliament_number=9)
SELECT speech.id, speech.ordinal, speech.speaker, speech.transcript, speech.report_id, speech.speaker_id  FROM speech JOIN report ON report.id = speech.report_id  WHERE report.parliament_number = 9 ORDER BY report.sitting_date DESC, speech.id  LIMIT 21 OFFSET 0;
```

```text
-- speech_filters_parliament (GET /search/speeches?parliament_number=9)
Limit  (cost=61.05..89.95 rows=21 width=412) (actual time=0.772..0.777 rows=21 loops=1)
  ->  Incremental Sort  (cost=61.05..75096.54 rows=54529 width=412) (actual time=0.768..0.771 rows=21 loops=1)
        Sort Key: report.sitting_date DESC, speech.id
        Presorted Key: report.sitting_date
        ->  Nested Loop  (cost=0.72..72920.08 rows=54529 width=412) (actual time=0.259..0.567 rows=222 loops=1)
              ->  Index Scan Backward using ix_report_sitting_date_parliament_number on report  (cost=0.29..2042.99 rows=2135 width=12) (actual time=0.229..0.236 rows=7 loops=1)
                    Index Cond: (parliament_number = 9)
              ->  Index Scan using ix_speech_report_id on speech  (cost=0.43..32.28 rows=92 width=404) (actual time=0.008..0.032 rows=32 loops=7)
                    Index Cond: (report_id = report.id)
Execution Time: 0.844 ms
```

```sql
-- report_filters_parliament (GET /search/reports?parliament_number=13)
SELECT report.id, report.volume_number, report.parliament_number, report.sitting_number, report.sitting_date, report.speech_number, report.title, report.subtitle, report.report_id, report.report_type, report.html_file_name, report.report_version  FROM report  WHERE report.parliament_number = 13 ORDER BY report.sitting_date DESC, report.id  LIMIT 21 OFFSET 0;
```

```text
-- report_filters_parliament (GET /search/reports?parliament_number=13)
Limit  (cost=2.70..18.05 rows=21 width=190) (actual time=0.263..0.268 rows=21 loops=1)
  ->  Incremental Sort  (cost=2.70..4093.86 rows=5598 width=190) (actual time=0.260..0.263 rows=21 loops=1)
        Sort Key: sitting_date DESC, id
        Presorted Key: sitting_date
        ->  Index Scan Backward using ix_report_sitting_date_parliament_number on report  (cost=0.29..3941.57 rows=5598 width=190) (actual time=0.086..0.202 rows=46 loops=1)
              Index Cond: (parliament_number = 13)
Execution Time: 0.311 ms
```

The speech statement measured the same way: report type `oral-answer` only 0.9 ms, a date range only (1 January to 31 March 2020) 1.0 ms.

## ix_speech_transcript_fts

```sql
CREATE INDEX ix_speech_transcript_fts ON speech USING gin (to_tsvector('english', transcript));
```

Dropped by scraper migration `12a74b358dfc` in December 2026, with `ix_report_title_fts`, before the slash split copied speech; production's `pg_stat_user_indexes` showed 0 scans for both on 7 December 2026. No API statement used it. It indexed the same vector as `transcript_tsv` did before the split, so it duplicated `ix_speech_transcript_tsv`. Scraper commit `1f0d8ef` built it for `GET /search/speeches` (B1, B2). Since API commit `1f8248d` (17 October 2026) the speech statements filter the stored column `transcript_tsv` and never write `to_tsvector('english', transcript)`, so the planner cannot match this expression. The index took 92 MB, and every insert, delete and update of `transcript` on `speech` maintained it.

## ix_speech_transcript_tsv

```sql
ALTER TABLE speech ADD COLUMN transcript_tsv tsvector
    GENERATED ALWAYS AS (to_tsvector('english'::regconfig, transcript)) STORED;
CREATE INDEX ix_speech_transcript_tsv ON speech USING gin (transcript_tsv);
```

Needed by `GET /search/speeches` with search words, and by its match count. The statements filter `transcript_tsv @@ websearch_to_tsquery('english', ...)`. Scraper commit `e856c26`, revision `f2b8d4a6c913`. The API has read the column since commit `1f8248d`.

The column stores each vector once. A GIN expression index does not hold a vector Postgres can read back, so `ts_rank` recomputed `to_tsvector('english', transcript)` for every matched row, and a common word ranked every one of its matches. The column costs a table rewrite on creation and 94 MB of index (measured on the rehearsal copy, the same size as the expression index). The two rum indexes below serve the same `@@` predicate, so the planner chooses among the three for each statement. On a clone with the sitting-date index, hiding this one changed no plan in 61 search and count shapes: the two member-filtered shapes that read it in a bitmap read the relevance rum index instead, at 80 against 48 ms and 1.16 against 1.05 ms (the clone was under load from another job). Dropping it would save 94 MB and its upkeep on every write; that is Royce's call.

`speech_headlines` reads at most one page of rows by primary key and needs no index of its own, but it only runs after a search has returned ids.

```sql
-- speech_headlines (GET /search/speeches)
SELECT speech.id, ts_headline('english', speech.transcript, websearch_to_tsquery('english', 'housing estate'), 'StartSel=<mark>, StopSel=</mark>, MaxWords=35, MinWords=15') AS ts_headline_1  FROM speech  WHERE speech.id IN (1, 2, 3);
```

```text
-- speech_headlines (GET /search/speeches)
Index Scan using speech_pkey on speech  (cost=0.43..7.08 rows=3 width=36)
  Index Cond: (id = ANY ('{1,2,3}'::integer[]))
```

## ix_speech_transcript_tsv_rum

```sql
CREATE EXTENSION IF NOT EXISTS rum;
CREATE INDEX CONCURRENTLY ix_speech_transcript_tsv_rum ON speech USING rum (transcript_tsv rum_tsvector_ops);
ANALYZE speech;
```

Needed by `GET /search/speeches` with search words, sorted by relevance. The statement orders by `transcript_tsv <=> websearch_to_tsquery('english', ...)`. A rum index returns matches in that distance order, so the first page reads a few hundred buffers and the planner never ranks the rest. On a clone set like production, "government" read 136,400 buffers with `ts_rank` and about 410 with the rum index (0.24 to 0.34 s warm against 0.09 s). Production timings are in "Ranking cost". Scraper commit `aed4137`, revision `50505c58da5d`.

The index needs the `rum` extension, which DigitalOcean's Postgres 17 offers as version 1.3. Any other server that runs the migration needs the package first (`postgresql-17-rum` on Debian). The local replica container needed it installed with apt; its index is 200 MB.

The distance order is not the `ts_rank` order. In a clone test the top 20 matched `ts_rank` on 20 results for "government", "housing" and "CPF", on 18 for "Lee Kuan Yew", on 10 for "water agreement Malaysia" and on 6 for "national service". On a phrase, rum puts speeches whose words sit close together first.

On 30 October 2026 a quoted search stopped writing its full-text match twice and began to rank by the quoted words alone, without their order. Written twice, the match made Postgres count its rows twice, and the rum scan then returned the wrong rows: "mr speaker" in Parliament 14, newest first, had 17 of its 20. The phrase's `<=>` order also disagreed with the order the rum index returned, so the page depended on the plan. Now the page follows the index's own ordering, whichever plan Postgres picks. On the scratch copy "mr speaker" fell from 782 to 177 ms. The rum scan now sorts every match of the phrase before it returns the first, so a quoted search writes temp pages at the server's 2MB `work_mem`.

Search connections set `work_mem` to 8MB (`-c work_mem=8MB` in `api/database/engine.py`), because rum sorts every match of a common word before it returns the first, and at 2MB that sort spills to disk. "government" took 245 ms at 2MB, 154 at 8MB and 144 at 16MB. Three searches run at once, so the worst case is 24MB, 18MB more than before.

The migration ends with `ANALYZE speech`. `transcript_tsv` had no statistics since it was added, so the planner took every word for a rare one: 5,258 matches estimated for "government" against 137,788 real. Under a 1975 date range it then scanned the rum index once per report, 222 rescans, and the statement took 23 to 50 s on the clone. After `ANALYZE` it read 4,531 buffers and took 90 ms, and `pg_stats` holds the 1,000 most common lexemes of `transcript_tsv`. A migration that adds a column or an index to `speech` should analyse the table in the same step.

## ix_speech_transcript_tsv_sitting_date_rum

```sql
-- inside scraper migration c93f77e499cc, which copies speech with its report's sitting date and swaps the copy in
ALTER TABLE speech_new ADD COLUMN sitting_date timestamp without time zone NOT NULL;
CREATE INDEX ix_speech_new_transcript_tsv_sitting_date_rum ON speech_new
    USING rum (transcript_tsv rum_tsvector_addon_ops, sitting_date) WITH (attach = 'sitting_date', to = 'transcript_tsv');
-- the copy is analysed before the swap, which renames this index to ix_speech_transcript_tsv_sitting_date_rum
```

On production since 18 October 2026, when scraper migration `c93f77e499cc` ran there from 17:52 to 18:21. Needed by `GET /search/speeches` with search words, sorted oldest first or newest first, and by its match count under a date range. The index stores each match's sitting date in place of the word positions, so it returns the matches of a query in order of distance from a date. The API orders oldest first by `speech.sitting_date |=> '1900-01-01'` and newest first by `speech.sitting_date <=| '2100-01-01'`, then by `speech.id`, so the first page reads a few hundred buffers however common the word is. Date filters on word search read `speech.sitting_date`, and the API binds their bounds as midnight timestamps. Bound as `date` values, as it did until 21 October 2026, the statement compares the timestamp column with a date, which this index cannot take as an index condition: the planner read every match of the word from `ix_speech_transcript_tsv` and tested the dates in the heap. For "housing" in 2020 the count read 67,018 matches, removed 53,531 on the date filter and took 36,873 buffers, against 1,314 buffers and the dates in the index condition with timestamps. A date written into the SQL text is untyped and gets the index, so a plain `EXPLAIN` with the dates written in does not show the problem. In date order and in the match count a Parliament filter also adds that Parliament's first and last sitting dates as a range on it, so the index reads only that span, and the exact Parliament filter on `report` stays. Relevance does not get the range: with it, relevance in Parliament 14 read 159,000 buffers against 6,500. The count gained the range on 21 October 2026 (see "Match counts"). A member filter keeps a plain sort on `speech.sitting_date`, because a member's matches are few: walking the index until 20 of theirs turn up read 57,000 buffers for person 29 against 4,400 for the sort.

Since 1 November 2026 a word search sorted newest first reads the newest Parliament it reaches before anything older. The service reads the Parliament of the latest sitting on or before the search's end date from `ix_report_sitting_date_parliament_number`, and that Parliament's first sitting date. It searches from that date to the end date, then from the start date to the day before that date in one more step. A Parliament filter reads only that Parliament, and a date range that starts inside the newest Parliament it reaches takes one step. Every other filter applies in each step. The order is the sitting date newest first and then `speech.id`, so every match of the first step comes before every match of the second, and the page takes its rows from the steps its offset reaches. Each step counts its matches up to what is left of the 1,001 the count shows, or of the page's end when that is further, and the search stops once it holds the page and the capped count. Relevance and oldest-first searches count their matches the same way and order their pages as before. Walking each older Parliament on its own took up to 54 statements and a median of 218 ms for a word last common before 1965, against 5 statements and 35 ms for the two steps.

Before the walk, only a search with no filter read the current Parliament first, and it read the older speeches too when the page or the count came back short. Page plus count fell then from 90 to 19 ms for "government", 83 to 36 for "mr speaker" and 42 to 10 for housing. The walk keeps those times for a search with no filter (27 newest-first requests took 1,908 ms before it and 1,937 after) and gives every filter the same rule, at a median of 2 to 19 ms more for a filtered newest-first page; oral answers paid the most. A truth query that sorts the matches on the heap agreed with every newest-first page from 1 to 50 and every count of 585 searches on the replica, 32,760 requests: 255 searches of 17 queries under 15 filters, 205 of common, rare and older-only words under 20 filters, and 125 with no filter, 52 of them with OR.

The same fault hit a quoted OR search with a date range or a Parliament until a later fix on 1 November 2026. Its WHERE checks the whole query and then each OR group, and Postgres gave each bitmap scan of this index both checks at once. rum 1.3.15 drops rows from a scan that holds two full-text conditions when one of them is a phrase. Each group is now checked with `ts_match_vq(...)`, the function `@@` calls, which Postgres never reads as an index condition, so a scan of this index carries one full-text condition. A quoted OR search with a hyphenated word is also ranked after filtering now, because without the per-group scans Postgres can take its relevance order from `ix_speech_transcript_tsv_rum`, which orders a phrase such as covid-19 differently from its distance. On the replica, 47 of 70 quoted OR searches with a date range or a Parliament were wrong before the fix, losing a median of 2.4% of their matches and 24% for `"prime minister" OR covid` in 2019. After it, every page, capped count and per-report count of 255 searches matched a truth query that never reads a rum index.

That fix let Postgres take a quoted OR search's relevance order from `ix_speech_transcript_tsv_rum`, with the whole query as the scan's condition and the ranking query as its order, and that scan dropped rows the same way: `"prime minister" OR "deputy prime minister"` lost speech 1355063 from page 1, and 3 of 18 quoted OR searches were wrong on 13 of 162 relevance pages. A second fix the same day ranks every quoted OR search after filtering, and all 162 pages then matched the truth. Relevance with no filter or a Parliament pays for it: page 1 of `"government" OR housing` went from 213 to 1,015 ms, `"government" OR "minister"` from 283 to 1,243 ms and `"mr speaker" OR sir` from 305 to 722 ms, medians on the replica. With a report type the difference stays within 50 ms.

The index cannot order by relevance: it holds no word positions, so `<=>` against the query is not an index order. Relevance keeps `ix_speech_transcript_tsv_rum`. The scraper's ADR 0010 records why the date is a copy on `speech` and how the copy is kept in step.

The API's `Speech` model reads `speech.sitting_date`, so the API must not deploy before migration `c93f77e499cc` has run on production: every statement that selects a speech would fail on the missing column. It ran there on 18 October 2026.

`EXPLAIN (ANALYZE, BUFFERS)` on a clone of the replica with production's planner settings (`random_page_cost` 1, `work_mem` 2MB, `effective_cache_size` 568MB), second run, 18 October 2026. Before is the API at `613c795` on the same clone with this index hidden; after is the API with the index. The clone was under load from another job for some runs, so the buffer counts compare better than the times:

| Shape | Before | After |
|---|---|---|
| "government", oldest first | 43.5 s, 508,000 buffers | 0.16 s, 262 |
| "singapore", oldest first | 39.7 s, 603,000 buffers | 0.13 s, 416 |
| "minister", oldest first | 17.8 s, 544,000 buffers | 0.11 s, 392 |
| "housing", oldest first | 5.8 s, 259,000 buffers | 0.06 s, 261 |
| "covid", oldest first | 0.31 s | 0.007 s |
| "government", newest first | 0.002 s | 0.14 to 0.18 s |
| "government", Parliament 3, newest first | 0.001 s | 0.02 to 0.03 s |
| "government", Parliament 14, oldest first | 26.8 s | 0.04 to 0.06 s |
| "government", 1975, newest first | 0.001 s | 0.01 s |
| "government", 2020, oldest first | 0.03 s | 0.02 to 0.03 s |
| "government", person 29, newest first | 0.10 s | 0.05 s |
| "government", count capped at 1,001 | 0.09 s | 0.17 to 0.34 s |
| "government", relevance | 0.19 s | 0.26 to 0.36 s |

Relevance and the count still use `ix_speech_transcript_tsv_rum`; their times moved with the load, not the plan.

The same statements on a server with production's memory and WAL settings as well (`shared_buffers` 189MB, `maintenance_work_mem` 89MB, `max_wal_size` 481MB), after the whole migration had run there, first run with a cold cache: "government" oldest first 0.13 s, newest first 0.10 s, relevance 0.15 s, count 0.11 s, Parliament 14 oldest first 0.03 s, Parliament 3 newest first 0.02 s, 1975 newest first 0.01 s, 2020 oldest first 0.02 s; "singapore" 0.14 s, "minister" 0.12 s, "housing" 0.06 s, "covid" 0.01 s and "online" 0.04 s oldest first. For "government" with each Parliament filter from 0 to 15 and with the years 1975 and 2020, oldest and newest first, page 1 and the page at offset 1,000 (offset 200 for 1975, which has fewer matches), the API before and after returned the same ids in the same order. So did person 29, alone, in Parliament 9 and in 1990, at offsets 0 and 200.

On production after the migration, on 18 October 2026 at 18:54, each statement of the API at `b5608fb` ran once under `EXPLAIN (ANALYZE, BUFFERS)` with a 60-second statement timeout: "government" oldest first 0.43 s (34.7 s before), newest first 0.47 s, relevance 0.45 s, count 0.69 s, Parliament 3 oldest first 0.07 s and newest first 0.06 s, 2020 oldest first 0.10 s and 1975 newest first 0.05 s; oldest first, "singapore" 0.82 s, "minister" 0.51 s, "housing" 0.22 s (18.7 s before), "covid" 0.18 s and "online" 0.08 s. The date-order shapes without a Parliament filter read this index, and relevance and the count read `ix_speech_transcript_tsv_rum`.

## ix_report_title_tsv

```sql
ALTER TABLE report ADD COLUMN title_tsv tsvector
    GENERATED ALWAYS AS (to_tsvector('english'::regconfig, title)) STORED;
CREATE INDEX ix_report_title_tsv ON report USING gin (title_tsv);
```

Needed by `GET /search/reports` (B1). Scraper commit `7dbfc78`, revision `8281c763bb21`.

The title query was cheap before any index existed (about a second) but scanned the whole table. Until 21 October 2026 it filtered through the expression index `ix_report_title_fts` (`USING gin (to_tsvector('english', title))`). An expression index holds no vector Postgres can read back, so `ts_rank` recomputed `to_tsvector('english', title)` for every match, as it did for speeches before `speech.transcript_tsv`. The API now filters and ranks on the stored column. On the scratch copy, warm, interleaved twice, relevance pages fell from 12.1 to 12.6 ms to 4.9 to 7.5 ms for "bill", 24.6 to 8.3 to 9.3 ms for "bill" at offset 980, 20.4 to 4.3 to 4.7 ms for "singapor" and 5.1 to 7.1 to 1.6 to 1.8 ms for "housing". The date orders and the match count only filter, which the expression index did as well, and did not change. Pages, row order and counts were identical over 2,268 pages and 1,342 counts. Scraper migration `12a74b358dfc` dropped `ix_report_title_fts` in December 2026. The plans below are on the scratch copy, not yet captured on production.

On 21 October 2026 the newest-first and oldest-first orders of the title search changed. Ordering by `report.sitting_date` with the title match as a filter let the planner walk `ix_report_sitting_date_parliament_number` from one end and test every report against the title, because it expects matches to be spread evenly through time. For "covid" oldest first the plan returned 22 rows after removing 30,300 by filter, 15,474 buffers and 173 ms on the scratch copy (second block below). The statement now finds the matches through this index, keeps the first `limit + offset` of them by sitting date with `FETCH FIRST ... ROWS WITH TIES`, and ranks and orders only that cut. The sort key inside the cut is the sitting date plus a zero interval, so no index can supply the order. `WITH TIES` keeps every match on the cut-off date, because the ranking breaks ties within a date, and a plain `LIMIT` could drop one that belongs on the page. The cut selects every column of `report` except `markdown_content`. The relevance order is unchanged. The API binds the zero as an interval parameter; the compiled text below shows it as `make_interval(secs=>0.0)`.

On the scratch copy, over 57 words newest and oldest first, interleaved on one connection, the median page statement fell from 7.4 to 1.9 ms and the slowest from 159 to 9 ms. A common word oldest first got slower, because the old plan stopped after its first few hundred reports and the cut reads every match: "bill" 1.4 to 7.7 ms, "amend" 1.7 to 5.3 ms. psycopg prepares a statement on its sixth execution on a connection and Postgres may then switch to a generic plan. For the new statement the generic plan has the same shape as the custom one: a bitmap scan of this index, a sort and the cut. The two date-order plans below are plain `EXPLAIN`s on the scratch copy, not yet captured on production.

```sql
-- title_search_relevance (GET /search/reports)
SELECT report.id, report.volume_number, report.parliament_number, report.sitting_number, report.sitting_date, report.speech_number, report.title, report.subtitle, report.report_id, report.report_type, report.html_file_name, report.report_version  FROM report  WHERE report.title_tsv @@ websearch_to_tsquery('english', 'housing estate') ORDER BY ts_rank(report.title_tsv, websearch_to_tsquery('english', 'housing estate')) DESC, report.sitting_date DESC, report.id  LIMIT 21 OFFSET 0;
```

```text
-- title_search_relevance (GET /search/reports)
Limit  (cost=68.40..68.43 rows=12 width=194)
  ->  Sort  (cost=68.40..68.43 rows=12 width=194)
        Sort Key: (ts_rank(title_tsv, '''hous'' & ''estat'''::tsquery)) DESC, sitting_date DESC, id
        ->  Bitmap Heap Scan on report  (cost=21.58..68.18 rows=12 width=194)
              Recheck Cond: (title_tsv @@ '''hous'' & ''estat'''::tsquery)
              ->  Bitmap Index Scan on ix_report_title_tsv  (cost=0.00..21.58 rows=12 width=0)
                    Index Cond: (title_tsv @@ '''hous'' & ''estat'''::tsquery)
```

```sql
-- title_search_date (GET /search/reports)
SELECT anon_1.id, anon_1.volume_number, anon_1.parliament_number, anon_1.sitting_number, anon_1.sitting_date, anon_1.speech_number, anon_1.title, anon_1.subtitle, anon_1.report_id, anon_1.report_type, anon_1.html_file_name, anon_1.report_version  FROM (SELECT report.id AS id, report.volume_number AS volume_number, report.parliament_number AS parliament_number, report.sitting_number AS sitting_number, report.sitting_date AS sitting_date, report.speech_number AS speech_number, report.title AS title, report.title_tsv AS title_tsv, report.subtitle AS subtitle, report.report_id AS report_id, report.report_type AS report_type, report.html_file_name AS html_file_name, report.report_version AS report_version  FROM report  WHERE (report.title_tsv @@ websearch_to_tsquery('english', 'housing estate')) AND report.parliament_number = 14 ORDER BY report.sitting_date + make_interval(secs=>0.0) DESC  FETCH FIRST (21) ROWS WITH TIES) AS anon_1 ORDER BY anon_1.sitting_date DESC, ts_rank(anon_1.title_tsv, websearch_to_tsquery('english', 'housing estate')) DESC, anon_1.id  LIMIT 21 OFFSET 0;
```

```text
-- title_search_date (GET /search/reports)
Limit  (cost=68.28..68.29 rows=3 width=194)
  ->  Sort  (cost=68.28..68.29 rows=3 width=194)
        Sort Key: anon_1.sitting_date DESC, (ts_rank(anon_1.title_tsv, '''hous'' & ''estat'''::tsquery)) DESC, anon_1.id
        ->  Subquery Scan on anon_1  (cost=68.21..68.25 rows=3 width=194)
              ->  Limit  (cost=68.21..68.22 rows=3 width=286)
                    ->  Sort  (cost=68.21..68.22 rows=3 width=286)
                          Sort Key: ((report.sitting_date + '00:00:00'::interval)) DESC
                          ->  Bitmap Heap Scan on report  (cost=21.58..68.19 rows=3 width=286)
                                Recheck Cond: (title_tsv @@ '''hous'' & ''estat'''::tsquery)
                                Filter: (parliament_number = 14)
                                ->  Bitmap Index Scan on ix_report_title_tsv  (cost=0.00..21.58 rows=12 width=0)
                                      Index Cond: (title_tsv @@ '''hous'' & ''estat'''::tsquery)
```

```sql
-- title_search_oldest, before 21 October 2026 (GET /search/reports?q=covid&sort=oldest)
SELECT report.id, report.volume_number, report.parliament_number, report.sitting_number, report.sitting_date, report.speech_number, report.title, report.subtitle, report.report_id, report.report_type, report.html_file_name, report.report_version  FROM report  WHERE to_tsvector('english', report.title) @@ websearch_to_tsquery('english', 'covid') ORDER BY report.sitting_date ASC, ts_rank(to_tsvector('english', report.title), websearch_to_tsquery('english', 'covid')) DESC, report.id   LIMIT 21 OFFSET 0;
```

```text
-- title_search_oldest, before 21 October 2026 (GET /search/reports?q=covid&sort=oldest)
Limit  (cost=78.61..1466.74 rows=21 width=194) (actual time=173.425..173.428 rows=21 loops=1)
  Buffers: shared hit=15474
  ->  Incremental Sort  (cost=78.61..40664.95 rows=614 width=194) (actual time=173.424..173.425 rows=21 loops=1)
        Sort Key: sitting_date, (ts_rank(to_tsvector('english'::regconfig, (title)::text), '''covid'''::tsquery)) DESC, id
        Presorted Key: sitting_date
        Full-sort Groups: 1  Sort Method: quicksort  Average Memory: 30kB  Peak Memory: 30kB
        Buffers: shared hit=15474
        ->  Index Scan using ix_report_sitting_date_parliament_number on report  (cost=0.29..40640.65 rows=614 width=194) (actual time=171.522..173.306 rows=22 loops=1)
              Filter: (to_tsvector('english'::regconfig, (title)::text) @@ '''covid'''::tsquery)
              Rows Removed by Filter: 30300
              Buffers: shared hit=15474
Planning:
  Buffers: shared hit=1
Planning Time: 0.098 ms
Execution Time: 173.451 ms
```

```sql
-- title_search_oldest (GET /search/reports?q=covid&sort=oldest)
SELECT anon_1.id, anon_1.volume_number, anon_1.parliament_number, anon_1.sitting_number, anon_1.sitting_date, anon_1.speech_number, anon_1.title, anon_1.subtitle, anon_1.report_id, anon_1.report_type, anon_1.html_file_name, anon_1.report_version  FROM (SELECT report.id AS id, report.volume_number AS volume_number, report.parliament_number AS parliament_number, report.sitting_number AS sitting_number, report.sitting_date AS sitting_date, report.speech_number AS speech_number, report.title AS title, report.title_tsv AS title_tsv, report.subtitle AS subtitle, report.report_id AS report_id, report.report_type AS report_type, report.html_file_name AS html_file_name, report.report_version AS report_version  FROM report  WHERE report.title_tsv @@ websearch_to_tsquery('english', 'covid') ORDER BY report.sitting_date + make_interval(secs=>0.0) ASC  FETCH FIRST (21) ROWS WITH TIES) AS anon_1 ORDER BY anon_1.sitting_date ASC, ts_rank(anon_1.title_tsv, websearch_to_tsquery('english', 'covid')) DESC, anon_1.id  LIMIT 21 OFFSET 0;
```

```text
-- title_search_oldest (GET /search/reports?q=covid&sort=oldest)
Limit  (cost=1883.75..1883.80 rows=21 width=194) (actual time=2.576..2.580 rows=21 loops=1)
  Buffers: shared hit=457
  ->  Sort  (cost=1883.75..1883.80 rows=21 width=194) (actual time=2.575..2.577 rows=21 loops=1)
        Sort Key: anon_1.sitting_date, (ts_rank(anon_1.title_tsv, '''covid'''::tsquery)) DESC, anon_1.id
        Sort Method: quicksort  Memory: 30kB
        Buffers: shared hit=457
        ->  Subquery Scan on anon_1  (cost=1882.97..1883.29 rows=21 width=194) (actual time=2.512..2.527 rows=21 loops=1)
              Buffers: shared hit=448
              ->  Limit  (cost=1882.97..1883.03 rows=21 width=286) (actual time=2.507..2.514 rows=21 loops=1)
                    Buffers: shared hit=448
                    ->  Sort  (cost=1882.97..1884.55 rows=630 width=286) (actual time=2.506..2.509 rows=22 loops=1)
                          Sort Key: ((report.sitting_date + '00:00:00'::interval))
                          Sort Method: quicksort  Memory: 244kB
                          Buffers: shared hit=448
                          ->  Bitmap Heap Scan on report  (cost=16.13..1865.99 rows=630 width=286) (actual time=0.222..2.103 rows=634 loops=1)
                                Recheck Cond: (title_tsv @@ '''covid'''::tsquery)
                                Heap Blocks: exact=445
                                Buffers: shared hit=448
                                ->  Bitmap Index Scan on ix_report_title_tsv  (cost=0.00..15.97 rows=630 width=0) (actual time=0.147..0.148 rows=634 loops=1)
                                      Index Cond: (title_tsv @@ '''covid'''::tsquery)
                                      Buffers: shared hit=3
Planning:
  Buffers: shared hit=279
Planning Time: 2.056 ms
Execution Time: 2.701 ms
```

## Indexes added on 31 October 2026

Five scraper migrations of 30 October 2026 change or add the indexes below. They ran on production on 31 October 2026, which is now at `alembic_version` `82478ba59541`. The plans and timings elsewhere in this file were taken before them. The API's `Speech` model reads `speech.report_type`, so a database without `82478ba59541` fails every statement that selects a speech.

```sql
-- scraper migration 3733d52d31dc builds this beside ix_speech_speaker_id, drops the old index and renames the new one
CREATE INDEX CONCURRENTLY ix_speech_speaker_id_new ON speech (speaker_id, sitting_date, id) INCLUDE (report_id, speaker);
-- scraper migration 91e844f48a2d
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_report_report_type_id ON report (report_type, id);
-- scraper migration cc1b961fb199
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_report_parliament_number_sitting_date ON report (parliament_number, sitting_date) INCLUDE (volume_number, sitting_number, id);
-- scraper migration b8447a11fda2
CREATE INDEX CONCURRENTLY IF NOT EXISTS ix_attendance_location_name_speaker_id ON attendance (location_name, speaker_id);
-- scraper migration 82478ba59541, which copies speech with each report's type and swaps the copy in
ALTER TABLE speech_new ADD COLUMN report_type character varying NOT NULL;
CREATE INDEX ix_speech_new_transcript_tsv_rum ON speech_new
    USING rum (transcript_tsv rum_tsvector_ops, report_type rum_varchar_ops);
CREATE INDEX ix_speech_new_transcript_tsv_sitting_date_rum ON speech_new
    USING rum (transcript_tsv rum_tsvector_addon_ops, report_type rum_varchar_ops, sitting_date) WITH (attach = 'sitting_date', to = 'transcript_tsv');
-- the copy is analysed before the swap, which renames these two indexes to ix_speech_transcript_tsv_rum and ix_speech_transcript_tsv_sitting_date_rum
```

- `ix_speech_speaker_id` replaces the definition under its own heading above, and `82478ba59541` builds the same definition in its copy of `speech`. Needed by `GET /search/speeches` with a `person_id` or a `constituency` and no search words. `CRUDSpeech.get_all_by_membership_ids_filtered` picks the page's `speech.id` values first, in `sitting_date`, `id` order, from columns this index holds, then reads only those rows from `speech` by primary key.
- `ix_report_report_type_id` holds `report_type` and `id`, the two columns a report type filter reads when it joins `report` to `speech`. Word search no longer joins `report` for a type, but a page without search words does (a person's speeches under a report type, for one), and on the replica the planner reads this index as an Index Only Scan for it.
- `ix_report_parliament_number_sitting_date` is needed by `GET /sittings` with a `parliament_number`. Its three statements (the highest `volume_number` and `sitting_number` and the report count for each `sitting_date`) filter `report.parliament_number`; this index holds every column they read. Word search reads it for the first sitting date of the Parliament it starts from (see `ix_speech_transcript_tsv_sitting_date_rum`).
- `ix_attendance_location_name_speaker_id` is needed by `CRUDMembership.get_all_by_location_name`, which `GET /search/speeches` calls for a `constituency`. It lists the `speaker_id` values for the seat names that match, and the index holds both columns.
- `ix_speech_transcript_tsv_rum` and `ix_speech_transcript_tsv_sitting_date_rum` keep their names and gain `report_type`, so a report type filter on word search can be an index condition instead of a join to `report`. In the sitting-date index `report_type` comes before the attached `sitting_date`, so a type filter narrows the matches the index returns in date order.

## Indexes of report_asker

Scraper migration `52f4f7b77f1f`, on the scraper's `feat/asked-by` branch, creates the table `report_asker` and its indexes. Production does not have it yet, so `GET /reports/{report_slug}` for a parliamentary question (an oral answer, a written answer or a written answer to an oral question) fails until it does. Any other report type never reads the table. The API's `ReportAsker` model reads `id`, `ordinal`, `printed_name`, `report_id`, `speaker_id` and `reader_speaker_id`.

```sql
-- scraper migration 52f4f7b77f1f
CREATE UNIQUE INDEX uq_report_asker_report_id_ordinal ON report_asker (report_id, ordinal);
CREATE INDEX ix_report_asker_report_id ON report_asker (report_id);
CREATE INDEX ix_report_asker_speaker_id ON report_asker (speaker_id);
```

Needed by `GET /reports/{report_slug}`, which reads a parliamentary question's askers in the order the record prints them. The planner reads `uq_report_asker_report_id_ordinal`, which holds the filter column and the sort column, so the rows come back in `ordinal` order with no sort step. `ix_report_asker_report_id` sits beside it on the first column alone, and the planner does not choose it for this statement. The statement and its plan, with the table's 34,837 rows on the scratch copy `hansard_asked_by` and the oral answer `oral-answer-3845` (report 156, three askers); production has no `report_asker` table to plan against. Plain `EXPLAIN`:

```sql
-- report_askers_by_report_id (GET /reports/{report_slug})
SELECT report_asker.id, report_asker.ordinal, report_asker.printed_name, report_asker.report_id, report_asker.speaker_id, report_asker.reader_speaker_id  FROM report_asker  WHERE report_asker.report_id = 156 ORDER BY report_asker.ordinal;
```

```text
-- report_askers_by_report_id (GET /reports/{report_slug}), scratch copy
Index Scan using uq_report_asker_report_id_ordinal on report_asker  (cost=0.29..8.31 rows=1 width=38)
  Index Cond: (report_id = 156)
```

Needed by `GET /people/{person_id}`, which counts the questions a person asked in each Parliament. `CRUDReportAsker.get_all_report_ids_by_membership_ids` lists the distinct reports where one of the person's Memberships is in `speaker_id`. It does not read `reader_speaker_id`, so a member who read out an absent member's question is not counted. The statement and its plan for person 399, Louis Ng Kok Kwang (Memberships 1093 and 1199, 999 reports), plain `EXPLAIN` on the scratch copy `hansard_asked_by`:

```sql
-- report_ids_by_membership_ids (GET /people/{person_id})
SELECT DISTINCT report_asker.report_id  FROM report_asker  WHERE report_asker.speaker_id IN (1093, 1199);
```

```text
-- report_ids_by_membership_ids (GET /people/{person_id}), scratch copy
HashAggregate  (cost=335.22..345.15 rows=993 width=4)
  Group Key: report_id
  ->  Bitmap Heap Scan on report_asker  (cost=16.30..332.74 rows=995 width=4)
        Recheck Cond: (speaker_id = ANY ('{1093,1199}'::integer[]))
        ->  Bitmap Index Scan on ix_report_asker_speaker_id  (cost=0.00..16.05 rows=995 width=0)
              Index Cond: (speaker_id = ANY ('{1093,1199}'::integer[]))
```

## Indexes of report_asker_repeat

Scraper migration `c9e3a7d5f2b8` creates the table `report_asker_repeat` and its two indexes. It holds one row for each report where a repeated question counts, so a credit whose question is kept in three reports has three rows. Production does not have it yet. Until it does, a person's questions asked count and list and every parliamentary question's report page fail, because each reads the table. The API's `ReportAskerRepeat` model reads `id`, `kind`, `report_asker_id` and `kept_report_id`, and leaves out `rule`.

```sql
-- scraper migration c9e3a7d5f2b8
CREATE UNIQUE INDEX uq_report_asker_repeat_report_asker_id_kept_report_id ON report_asker_repeat (report_asker_id, kept_report_id);
CREATE INDEX ix_report_asker_repeat_kept_report_id ON report_asker_repeat (kept_report_id);
```

Three statements read the table:

```sql
-- report_ids_by_membership_ids (GET /people/{person_id}, GET /people/{person_id}/reports)
SELECT DISTINCT report_asker.report_id  FROM report_asker  WHERE report_asker.speaker_id IN (1093, 1199) AND NOT (EXISTS (SELECT *  FROM report_asker_repeat  WHERE report_asker_repeat.report_asker_id = report_asker.id));

-- report_asker_repeats_by_report_asker_ids (GET /reports/{report_slug})
SELECT report_asker_repeat.id, report_asker_repeat.kind, report_asker_repeat.report_asker_id, report_asker_repeat.kept_report_id  FROM report_asker_repeat  WHERE report_asker_repeat.report_asker_id IN (101, 102, 103);

-- continued_report_ids_by_kept_report_id (GET /reports/{report_slug})
SELECT DISTINCT report_asker.report_id  FROM report_asker JOIN report_asker_repeat ON report_asker_repeat.report_asker_id = report_asker.id  WHERE report_asker_repeat.kept_report_id = 5 AND report_asker_repeat.kind = 'CONTINUED';
```

- The anti-join on the person page looks up `report_asker_repeat.report_asker_id` once for each credit of the person. The unique index starts with that column, so the lookup is an index probe and the table needs no third index.
- The report page's first statement filters on `report_asker_id` for the few askers of one report, which the same unique index serves.
- The reverse note filters on `kept_report_id`, which `ix_report_asker_repeat_kept_report_id` serves. The table is small (about 100 rows when filled), so the planner may read it with a sequential scan, which is cheap at that size.

No plan is quoted here, because no local copy holds the filled table yet. The first `EXPLAIN` of each statement goes here after the scraper's supervised fill.

## Tables of the unreleased endpoints

Before `IS_UNRELEASED_ENDPOINTS_ENABLED` goes on, each table behind the unreleased endpoints has a section below: report links, leave and seats, bills and Acts, offices and ministries, attached files, and divisions and minutes. Each section lists the indexes the table has, the statements `api/crud/` sends to it, and the plan Postgres chose for each, so a table the API reads without an index shows up as a `Seq Scan`.

How the plans were taken:

- On 12 November 2026, in read-only transactions on the local copy `hansard_positions` (3.7 GB; `speech` holds 1,115,837 rows). I did not run anything against production. Each statement was compiled from its `crud/` method with the Postgres dialect and literal parameters, using ids that exist in the copy, and run twice with `EXPLAIN (ANALYZE, BUFFERS)`; the second plan is the one quoted, trimmed to its nodes, index conditions and execution time.
- The tables are small next to `speech` (row counts are in each section; the largest, `report_participant`, holds 84,084 rows), so the planner reads a table of under a few hundred rows with a `Seq Scan` by choice. Where it did, the section also shows the plan with `SET LOCAL enable_seqscan = off`, which shows the index it would use.
- The desktop has two cores and other work was running (load average about 2), so a time can vary by half between runs. Compare plan shapes, not milliseconds.

Index definitions against the scraper: I replayed the `upgrade()` of every migration on the scraper's local master (`848b80f`) with the table and index calls recorded, and compared the result with `pg_indexes` of the copy for these 25 tables. Both hold the same 84 indexes, with the same key columns. None is missing and none is extra. `RUN/apply-feature-ddl.sh` built the Votes tables from the migrations' SQL, so they match too. The copy is behind the scraper by one column that is not an index: `minutes.file_bytes` (commit `51ad5b2`). The API's `Minutes` model does not read it.

Findings:

- Two statements `Seq Scan` a table that grows with every question report: `report_put_to_ministry_report_counts` on `report_put_to` and `report_participant_ministry_report_counts` on `report_participant`, both behind `GET /offices/ministries`. Each aggregates every row, so no index removes the scan. See their sections.
- `minutes_count_filtered` and `divisions_count_filtered` scan `minutes` and `division`, and a `status` filter on `minutes` or a `parliament_number` filter on `division` has no index. `minutes` gains a row per sitting date and `division` a row per recorded vote, so both stay small; their sections say what the plan does.
- `acts_by_ids`, `acts_all`, `ministries_by_ids`, `ministries_all` and `ministry_see_alsos_by_ministry_id` scan tables of 5 to 523 rows that do not grow with the corpus.
- Every other statement uses an index. No migration is proposed.

## Indexes of report_link

```sql
CREATE UNIQUE INDEX uq_report_link_source_target_type ON report_link (source_report_id, target_report_id, link_type);
CREATE INDEX ix_report_link_target_report_id ON report_link (target_report_id);
```

Rows in the copy (planner estimate): 1,752. Index sizes there: `uq_report_link_source_target_type` 296 kB, `ix_report_link_target_report_id` 136 kB.

Needed by `GET /reports/{report_slug}/links` (unreleased). `CRUDReportLink` reads the links the report prints by `source_report_id`, and the links that point at it by `target_report_id` with a link type. The first statement uses `uq_report_link_source_target_type`, whose first column is the source. The second uses `ix_report_link_target_report_id`. Both statements finish with a sort on `id`, over at most a few dozen rows. Both keys are the SPRS `report_id` text, not the integer `report.id`.

```sql
-- report_links_by_source_report_id (GET /reports/{report_slug}/links; report written-answer-24513#, 5 rows)
SELECT report_link.id, report_link.link_type, report_link.printed_citation, report_link.source_report_id, report_link.target_report_id FROM report_link WHERE report_link.source_report_id = 'written-answer-24513#' ORDER BY report_link.id;
```

```text
-- report_links_by_source_report_id (GET /reports/{report_slug}/links), hansard_positions
Sort  (cost=15.57..15.59 rows=5 width=219) (actual time=0.018..0.018 rows=5 loops=1)
  ->  Index Scan using uq_report_link_source_target_type on report_link  (cost=0.28..15.52 rows=5 width=219) (actual time=0.012..0.013 rows=5 loops=1)
        Index Cond: ((source_report_id)::text = 'written-answer-24513#'::text)
Execution Time: 0.024 ms
```

```sql
-- report_links_by_target_report_id_and_link_type (GET /reports/{report_slug}/links; report oral-answer-3323#, REPLY, 13 rows)
SELECT report_link.id, report_link.link_type, report_link.printed_citation, report_link.source_report_id, report_link.target_report_id FROM report_link WHERE report_link.target_report_id = 'oral-answer-3323#' AND report_link.link_type = 'REPLY' ORDER BY report_link.id;
```

```text
-- report_links_by_target_report_id_and_link_type (GET /reports/{report_slug}/links), hansard_positions
Sort  (cost=41.27..41.29 rows=7 width=219) (actual time=0.021..0.021 rows=13 loops=1)
  ->  Index Scan using ix_report_link_target_report_id on report_link  (cost=0.28..41.17 rows=7 width=219) (actual time=0.012..0.015 rows=13 loops=1)
        Index Cond: ((target_report_id)::text = 'oral-answer-3323#'::text)
        Filter: (link_type = 'REPLY'::reportlinktype)
Execution Time: 0.027 ms
```

## Indexes of leave_period

```sql
CREATE UNIQUE INDEX leave_period_pkey ON leave_period (id);
```

Rows in the copy (planner estimate): 27,866. Index sizes there: `leave_period_pkey` 1848 kB.

Needed by `GET /people/{person_id}/leave-periods` and `GET /leave-periods/latest-sitting` (both unreleased). Each endpoint reads the periods its printings point at, by primary key. `ix_leave_period_start_date` and `uq_leave_period_period_key` are not read by any API statement; the sort on `start_date` runs over the few periods one page names.

```sql
-- leave_periods_by_ids (GET /people/{person_id}/leave-periods; 8 periods of person 893's Membership)
SELECT leave_period.id, leave_period.name, leave_period.start_date, leave_period.end_date, leave_period.end_text FROM leave_period WHERE leave_period.id IN (73500, 73164, 72847, 72675, 71109, 72641, 72640, 73209) ORDER BY leave_period.start_date DESC NULLS LAST, leave_period.id;
```

```text
-- leave_periods_by_ids (GET /people/{person_id}/leave-periods), hansard_positions
Sort  (cost=38.56..38.58 rows=8 width=50) (actual time=0.020..0.020 rows=8 loops=1)
  ->  Index Scan using leave_period_pkey on leave_period  (cost=0.29..38.44 rows=8 width=50) (actual time=0.006..0.017 rows=8 loops=1)
        Index Cond: (id = ANY ('{73500,73164,72847,72675,71109,72641,72640,73209}'::integer[]))
Execution Time: 0.025 ms
```

## Indexes of leave_period_printing

```sql
CREATE INDEX ix_leave_period_printing_speaker_id ON leave_period_printing (speaker_id);
CREATE INDEX ix_leave_period_printing_leave_period_id ON leave_period_printing (leave_period_id);
CREATE INDEX ix_leave_period_printing_sitting_date ON leave_period_printing (sitting_date);
```

Rows in the copy (planner estimate): 28,773. Index sizes there: `ix_leave_period_printing_speaker_id` 552 kB, `ix_leave_period_printing_leave_period_id` 1888 kB, `ix_leave_period_printing_sitting_date` 480 kB.

Four statements read this table. `GET /people/{person_id}/leave-periods` lists the printings of the person's Memberships by `speaker_id` (`ix_leave_period_printing_speaker_id`), then the printings of the periods those name by `leave_period_id` (`ix_leave_period_printing_leave_period_id`). `GET /leave-periods/latest-sitting` finds the latest sitting date with `max(sitting_date)`, which is a one-row backward read of `ix_leave_period_printing_sitting_date`, then lists that date's printings that cover a sitting (`is_covering_sitting` is filtered in the heap, after the date index narrows the rows). `ix_leave_period_printing_sitting_id` and `uq_leave_period_printing_sitting_id_ordinal` are not read by any API statement.

```sql
-- leave_printings_by_membership_ids (GET /people/{person_id}/leave-periods; Membership 893, 175 rows)
SELECT leave_period_printing.id, leave_period_printing.ordinal, leave_period_printing.sitting_date, leave_period_printing.printed_name, leave_period_printing.carried_name, leave_period_printing.printed_from, leave_period_printing.printed_to, leave_period_printing.printed_line, leave_period_printing.printed_heading_from, leave_period_printing.printed_heading_to, leave_period_printing.office_printed, leave_period_printing.entry_format, leave_period_printing.name_source, leave_period_printing.year_source, leave_period_printing.office_source, leave_period_printing.is_covering_sitting, leave_period_printing.leave_period_id, leave_period_printing.speaker_id FROM leave_period_printing WHERE leave_period_printing.speaker_id IN (893);
```

```text
-- leave_printings_by_membership_ids (GET /people/{person_id}/leave-periods), hansard_positions
Index Scan using ix_leave_period_printing_speaker_id on leave_period_printing  (cost=0.29..100.69 rows=175 width=212) (actual time=0.007..0.065 rows=175 loops=1)
  Index Cond: (speaker_id = 893)
Execution Time: 0.074 ms
```

```sql
-- leave_printings_by_leave_period_ids (GET /people/{person_id}/leave-periods; 8 periods)
SELECT leave_period_printing.id, leave_period_printing.ordinal, leave_period_printing.sitting_date, leave_period_printing.printed_name, leave_period_printing.carried_name, leave_period_printing.printed_from, leave_period_printing.printed_to, leave_period_printing.printed_line, leave_period_printing.printed_heading_from, leave_period_printing.printed_heading_to, leave_period_printing.office_printed, leave_period_printing.entry_format, leave_period_printing.name_source, leave_period_printing.year_source, leave_period_printing.office_source, leave_period_printing.is_covering_sitting, leave_period_printing.leave_period_id, leave_period_printing.speaker_id FROM leave_period_printing WHERE leave_period_printing.leave_period_id IN (73500, 73164, 72847, 72675, 71109, 72641, 72640, 73209) ORDER BY leave_period_printing.sitting_date, leave_period_printing.ordinal;
```

```text
-- leave_printings_by_leave_period_ids (GET /people/{person_id}/leave-periods), hansard_positions
Sort  (cost=39.25..39.27 rows=8 width=212) (actual time=0.031..0.032 rows=8 loops=1)
  ->  Index Scan using ix_leave_period_printing_leave_period_id on leave_period_printing  (cost=0.29..39.13 rows=8 width=212) (actual time=0.011..0.025 rows=8 loops=1)
        Index Cond: (leave_period_id = ANY ('{73500,73164,72847,72675,71109,72641,72640,73209}'::integer[]))
Execution Time: 0.042 ms
```

```sql
-- leave_printings_max_sitting_date (GET /leave-periods/latest-sitting)
SELECT max(leave_period_printing.sitting_date) AS max_1 FROM leave_period_printing;
```

```text
-- leave_printings_max_sitting_date (GET /leave-periods/latest-sitting), hansard_positions
Result  (cost=0.31..0.32 rows=1 width=4) (actual time=0.022..0.022 rows=1 loops=1)
    ->  Limit  (cost=0.29..0.31 rows=1 width=4) (actual time=0.020..0.021 rows=1 loops=1)
          ->  Index Only Scan Backward using ix_leave_period_printing_sitting_date on leave_period_printing  (cost=0.29..671.88 rows=28773 width=4) (actual time=0.020..0.020 rows=1 loops=1)
Execution Time: 0.028 ms
```

```sql
-- leave_printings_by_sitting_date_and_is_covering_sitting (GET /leave-periods/latest-sitting; 2025-01-07, 204 of 221 rows)
SELECT leave_period_printing.id, leave_period_printing.ordinal, leave_period_printing.sitting_date, leave_period_printing.printed_name, leave_period_printing.carried_name, leave_period_printing.printed_from, leave_period_printing.printed_to, leave_period_printing.printed_line, leave_period_printing.printed_heading_from, leave_period_printing.printed_heading_to, leave_period_printing.office_printed, leave_period_printing.entry_format, leave_period_printing.name_source, leave_period_printing.year_source, leave_period_printing.office_source, leave_period_printing.is_covering_sitting, leave_period_printing.leave_period_id, leave_period_printing.speaker_id FROM leave_period_printing WHERE leave_period_printing.sitting_date = '2025-01-07' AND leave_period_printing.is_covering_sitting = false ORDER BY leave_period_printing.ordinal;
```

```text
-- leave_printings_by_sitting_date_and_is_covering_sitting (GET /leave-periods/latest-sitting), hansard_positions
Sort  (cost=48.80..49.25 rows=180 width=212) (actual time=0.118..0.123 rows=204 loops=1)
  ->  Index Scan using ix_leave_period_printing_sitting_date on leave_period_printing  (cost=0.29..42.06 rows=180 width=212) (actual time=0.010..0.055 rows=204 loops=1)
        Index Cond: (sitting_date = '2025-01-07'::date)
        Filter: (NOT is_covering_sitting)
Execution Time: 0.135 ms
```

## Indexes of seat_holding

```sql
CREATE UNIQUE INDEX uq_seat_holding_division_key_speaker_id ON seat_holding (division_key, speaker_id);
```

Rows in the copy (planner estimate): 1,269. Index sizes there: `uq_seat_holding_division_key_speaker_id` 88 kB.

Needed by `GET /seats?constituency=` (unreleased). The statement folds the typed seat name with the scraper's rule (separators to one space, a trailing GRC or SMC dropped, lower case) and compares it with `division_key`, the first column of `uq_seat_holding_division_key_speaker_id`. The rows come back through a bitmap scan and a sort on `first_sitting_date` and `speaker_id`. `ix_seat_holding_speaker_id` is not read by any API statement.

```sql
-- seat_holdings_by_division_key (GET /seats; constituency Sembawang, 53 rows)
SELECT seat_holding.id, seat_holding.division_key, seat_holding.location_name, seat_holding.first_sitting_date, seat_holding.last_sitting_date, seat_holding.sitting_count, seat_holding.speaker_id FROM seat_holding WHERE seat_holding.division_key = lower(regexp_replace(btrim(regexp_replace('Sembawang', '[[:space:]-]+', ' ', 'g')), '[[:space:]](GRC|SMC)$', '', 'i')) ORDER BY seat_holding.first_sitting_date, seat_holding.speaker_id;
```

```text
-- seat_holdings_by_division_key (GET /seats), hansard_positions
Sort  (cost=18.87..19.00 rows=53 width=42) (actual time=0.045..0.047 rows=53 loops=1)
  ->  Bitmap Heap Scan on seat_holding  (cost=4.69..17.35 rows=53 width=42) (actual time=0.013..0.028 rows=53 loops=1)
        Recheck Cond: (division_key = 'sembawang'::text)
        ->  Bitmap Index Scan on uq_seat_holding_division_key_speaker_id  (cost=0.00..4.67 rows=53 width=0) (actual time=0.010..0.010 rows=53 loops=1)
              Index Cond: (division_key = 'sembawang'::text)
Execution Time: 0.053 ms
```

## Indexes of bill

```sql
CREATE UNIQUE INDEX bill_pkey ON bill (id);
```

Rows in the copy (planner estimate): 2,811. Index sizes there: `bill_pkey` 80 kB.

Needed by `GET /bills/{report_slug}`, `GET /acts/{sso_code}`, `GET /acts/{sso_code}/people`, `GET /people/{person_id}/bills` and the `act` filter of `GET /search/speeches` (`GET /bills/{report_slug}` and `GET /acts/{sso_code}/people` are unreleased), through `middleware/bill.py`, which reads the bills of the reports it has found and keeps those with a `billkey` row and a visible report. The statement reads `bill` by primary key. `ix_bill_bill_number` and `ix_bill_title_key` are not read by any API statement.

```sql
-- bills_by_ids (middleware/bill.py; 2 bills)
SELECT bill.id, bill.title, bill.first_sitting_date, bill.last_sitting_date, bill.is_passed FROM bill WHERE bill.id IN (1489, 2540) ORDER BY bill.id;
```

```text
-- bills_by_ids (middleware/bill.py), hansard_positions
Index Scan using bill_pkey on bill  (cost=0.28..12.62 rows=2 width=58) (actual time=0.009..0.012 rows=2 loops=1)
  Index Cond: (id = ANY ('{1489,2540}'::integer[]))
Execution Time: 0.016 ms
```

## Indexes of billkey

```sql
CREATE UNIQUE INDEX billkey_bill_id_key ON billkey (bill_id);
```

Rows in the copy (planner estimate): 2,811. Index sizes there: `billkey_bill_id_key` 80 kB.

Needed by the same endpoints as `bill`: `middleware/bill.py` reads the key row of each bill through the unique index on `bill_id`. The unique index on `bill_key` is not read by the API.

```sql
-- bill_keys_by_bill_ids (middleware/bill.py; 2 bills)
SELECT billkey.id, billkey.act_count, billkey.bill_key, billkey.bill_id FROM billkey WHERE billkey.bill_id IN (1489, 2540) ORDER BY billkey.bill_id;
```

```text
-- bill_keys_by_bill_ids (middleware/bill.py), hansard_positions
Index Scan using billkey_bill_id_key on billkey  (cost=0.28..12.66 rows=2 width=59) (actual time=0.010..0.013 rows=2 loops=1)
  Index Cond: (bill_id = ANY ('{1489,2540}'::integer[]))
Execution Time: 0.018 ms
```

## Indexes of billreport

```sql
CREATE INDEX ix_billreport_report_id ON billreport (report_id);
CREATE INDEX ix_billreport_bill_id ON billreport (bill_id);
```

Rows in the copy (planner estimate): 5,827. Index sizes there: `ix_billreport_report_id` 144 kB, `ix_billreport_bill_id` 128 kB.

Three statements read this table. `GET /bills/{report_slug}` finds the bill of a report by `report_id` (`ix_billreport_report_id`) and lists a bill's reports by `bill_id` (`ix_billreport_bill_id`). `GET /reports/{report_slug}` makes the same two reads: the `report_id` lookup for every report, and the bill's reports for a Bill debate. `GET /people/{person_id}/bills` and `GET /acts/{sso_code}/people` go from SPRS report ids to `billreport` rows by joining `report` on its unique `report_id`, then probing `ix_billreport_report_id`. The taken-down exclusion is `report_id NOT IN (...)` over a short list, applied as a filter.

```sql
-- bill_report_by_report_id (GET /bills/{report_slug}; report 12665)
SELECT billreport.id, billreport.role, billreport.bill_id, billreport.report_id FROM billreport WHERE billreport.report_id = 12665 ORDER BY billreport.id;
```

```text
-- bill_report_by_report_id (GET /bills/{report_slug}), hansard_positions
Sort  (cost=8.31..8.32 rows=1 width=16) (actual time=0.010..0.010 rows=1 loops=1)
  ->  Index Scan using ix_billreport_report_id on billreport  (cost=0.28..8.30 rows=1 width=16) (actual time=0.007..0.008 rows=1 loops=1)
        Index Cond: (report_id = 12665)
Execution Time: 0.017 ms
```

```sql
-- bill_reports_by_bill_ids_excluding_report_ids (GET /bills/{report_slug}; 2 bills)
SELECT billreport.id, billreport.role, billreport.bill_id, billreport.report_id FROM billreport WHERE billreport.bill_id IN (1489, 2540) AND (billreport.report_id NOT IN (7)) ORDER BY billreport.bill_id, billreport.id;
```

```text
-- bill_reports_by_bill_ids_excluding_report_ids (GET /bills/{report_slug}), hansard_positions
Incremental Sort  (cost=3.38..12.82 rows=4 width=16) (actual time=0.013..0.014 rows=4 loops=1)
  ->  Index Scan using ix_billreport_bill_id on billreport  (cost=0.28..12.64 rows=4 width=16) (actual time=0.007..0.011 rows=4 loops=1)
        Index Cond: (bill_id = ANY ('{1489,2540}'::integer[]))
        Filter: (report_id <> 7)
Execution Time: 0.022 ms
```

```sql
-- bill_reports_by_sprs_report_ids_excluding_report_ids (GET /people/{person_id}/bills; report bill-366#)
SELECT billreport.id, billreport.role, billreport.bill_id, billreport.report_id FROM billreport JOIN report ON report.id = billreport.report_id WHERE report.report_id IN ('bill-366#') AND (report.id NOT IN (7)) ORDER BY billreport.bill_id, billreport.id;
```

```text
-- bill_reports_by_sprs_report_ids_excluding_report_ids (GET /people/{person_id}/bills), hansard_positions
Sort  (cost=16.76..16.76 rows=1 width=16) (actual time=0.019..0.019 rows=1 loops=1)
  ->  Nested Loop  (cost=0.70..16.75 rows=1 width=16) (actual time=0.016..0.017 rows=1 loops=1)
        ->  Index Scan using report_report_id_key on report  (cost=0.41..8.43 rows=1 width=4) (actual time=0.010..0.011 rows=1 loops=1)
              Index Cond: ((report_id)::text = 'bill-366#'::text)
              Filter: (id <> 7)
        ->  Index Scan using ix_billreport_report_id on billreport  (cost=0.28..8.30 rows=1 width=16) (actual time=0.005..0.005 rows=1 loops=1)
              Index Cond: (report_id = report.id)
Execution Time: 0.027 ms
```

## Indexes of billreportspeaker

```sql
CREATE INDEX ix_billreportspeaker_speaker_id ON billreportspeaker (speaker_id);
CREATE INDEX ix_billreportspeaker_sprs_report_id ON billreportspeaker (sprs_report_id);
```

Rows in the copy (planner estimate): 13,833. Index sizes there: `ix_billreportspeaker_speaker_id` 192 kB, `ix_billreportspeaker_sprs_report_id` 448 kB.

Needed by `GET /people/{person_id}/bills` (the rows of the person's Memberships, by `speaker_id`), and by `GET /bills/{report_slug}` and `GET /acts/{sso_code}/people` (the rows of given reports, by `sprs_report_id`). Both statements join `report` on its unique `report_id` for the taken-down exclusion. The per-Membership statement is the heaviest of the law reads: 1.4 ms for the busiest Member's 407 rows, most of it the 407 `report` lookups, which the planner caches with a Memoize node.

```sql
-- bill_report_speakers_by_membership_ids_excluding_report_ids (GET /people/{person_id}/bills; Membership 1352, 407 rows)
SELECT billreportspeaker.id, billreportspeaker.speech_count, billreportspeaker.printed_speaker, billreportspeaker.sprs_report_id, billreportspeaker.speaker_id FROM billreportspeaker JOIN report ON report.report_id = billreportspeaker.sprs_report_id WHERE billreportspeaker.speaker_id IN (1352) AND (report.id NOT IN (7)) ORDER BY billreportspeaker.id;
```

```text
-- bill_report_speakers_by_membership_ids_excluding_report_ids (GET /people/{person_id}/bills), hansard_positions
Sort  (cost=2913.62..2914.64 rows=407 width=85) (actual time=1.364..1.375 rows=407 loops=1)
  ->  Nested Loop  (cost=7.86..2895.98 rows=407 width=85) (actual time=0.028..1.313 rows=407 loops=1)
        ->  Bitmap Heap Scan on billreportspeaker  (cost=7.44..219.02 rows=407 width=85) (actual time=0.015..0.078 rows=407 loops=1)
              Recheck Cond: (speaker_id = 1352)
              ->  Bitmap Index Scan on ix_billreportspeaker_speaker_id  (cost=0.00..7.34 rows=407 width=0) (actual time=0.009..0.009 rows=407 loops=1)
                    Index Cond: (speaker_id = 1352)
        ->  Memoize  (cost=0.42..6.88 rows=1 width=38) (actual time=0.003..0.003 rows=1 loops=407)
              ->  Index Scan using report_report_id_key on report  (cost=0.41..6.87 rows=1 width=38) (actual time=0.002..0.002 rows=1 loops=407)
                    Index Cond: ((report_id)::text = billreportspeaker.sprs_report_id)
                    Filter: (id <> 7)
Execution Time: 1.401 ms
```

```sql
-- bill_report_speakers_by_sprs_report_ids_excluding_report_ids (GET /bills/{report_slug}; report bill-366#, 30 rows)
SELECT billreportspeaker.id, billreportspeaker.speech_count, billreportspeaker.printed_speaker, billreportspeaker.sprs_report_id, billreportspeaker.speaker_id FROM billreportspeaker JOIN report ON report.report_id = billreportspeaker.sprs_report_id WHERE billreportspeaker.sprs_report_id IN ('bill-366#') AND (report.id NOT IN (7)) ORDER BY billreportspeaker.id;
```

```text
-- bill_report_speakers_by_sprs_report_ids_excluding_report_ids (GET /bills/{report_slug}), hansard_positions
Sort  (cost=70.05..70.12 rows=30 width=85) (actual time=0.032..0.033 rows=30 loops=1)
  ->  Nested Loop  (cost=0.70..69.31 rows=30 width=85) (actual time=0.018..0.024 rows=30 loops=1)
        ->  Index Scan using report_report_id_key on report  (cost=0.41..8.43 rows=1 width=38) (actual time=0.012..0.012 rows=1 loops=1)
              Index Cond: ((report_id)::text = 'bill-366#'::text)
              Filter: (id <> 7)
        ->  Index Scan using ix_billreportspeaker_sprs_report_id on billreportspeaker  (cost=0.29..60.58 rows=30 width=85) (actual time=0.004..0.008 rows=30 loops=1)
              Index Cond: (sprs_report_id = 'bill-366#'::text)
Execution Time: 0.046 ms
```

## Indexes of billstageline

```sql
CREATE INDEX ix_billstageline_sprs_report_id ON billstageline (sprs_report_id);
```

Rows in the copy (planner estimate): 10,673. Index sizes there: `ix_billstageline_sprs_report_id` 648 kB.

Needed by `GET /bills/{report_slug}`, `GET /reports/{report_slug}` (a Bill debate's `bill`), the search preview of a report page and `GET /acts/{sso_code}`: the printed stage lines of the bill's reports, by `sprs_report_id` (`ix_billstageline_sprs_report_id`), joined to `report` for the taken-down exclusion and sorted by report, ordinal and stage.

```sql
-- bill_stage_lines_by_sprs_report_ids_excluding_report_ids (GET /bills/{report_slug}; 6 lines)
SELECT billstageline.id, billstageline.stage, billstageline.printed_text, billstageline.ordinal, billstageline.sprs_report_id FROM billstageline JOIN report ON report.report_id = billstageline.sprs_report_id WHERE billstageline.sprs_report_id IN ('00069250-ZZ.00054837-ZZ_1#id047_19711019_S0002_T00081-bill#') AND (report.id NOT IN (7)) ORDER BY billstageline.sprs_report_id, billstageline.ordinal, billstageline.stage;
```

```text
-- bill_stage_lines_by_sprs_report_ids_excluding_report_ids (GET /bills/{report_slug}), hansard_positions
Sort  (cost=31.94..31.96 rows=6 width=176) (actual time=0.027..0.027 rows=6 loops=1)
  ->  Nested Loop  (cost=0.70..31.86 rows=6 width=176) (actual time=0.019..0.023 rows=6 loops=1)
        ->  Index Scan using report_report_id_key on report  (cost=0.41..8.43 rows=1 width=38) (actual time=0.012..0.013 rows=1 loops=1)
              Index Cond: ((report_id)::text = '00069250-ZZ.00054837-ZZ_1#id047_19711019_S0002_T00081-bill#'::text)
              Filter: (id <> 7)
        ->  Index Scan using ix_billstageline_sprs_report_id on billstageline  (cost=0.29..23.37 rows=6 width=176) (actual time=0.006..0.009 rows=6 loops=1)
              Index Cond: (sprs_report_id = '00069250-ZZ.00054837-ZZ_1#id047_19711019_S0002_T00081-bill#'::text)
Execution Time: 0.036 ms
```

## Indexes of act

```sql
CREATE UNIQUE INDEX act_sso_code_key ON act (sso_code);
CREATE UNIQUE INDEX act_pkey ON act (id);
```

Rows in the copy (planner estimate): 523. Index sizes there: `act_sso_code_key` 32 kB, `act_pkey` 32 kB.

Needed by `GET /acts`, `GET /acts/{sso_code}` and the `act` filter of `GET /search/speeches`, which the Act pages read without the release setting. The code lookups use the unique index on `sso_code`. `get_all` lists every Act with no filter, and `get_by_ids` names a few Acts of a bill. Both sequentially scan the table, and Postgres is right to: `act` holds 523 rows in 48 kB.

**Finding.** `acts_by_ids` and `acts_all` run a `Seq Scan` on `act`. The table is one row per current Act of the SSO harvest, so it grows by the Acts SSO adds. `acts_all` has no filter and no index could serve it. `acts_by_ids` reads `act_pkey` once sequential scans are off.

```sql
-- act_by_sso_code (GET /acts/{sso_code}; CYPA1993)
SELECT act.id, act.sso_code, act.title FROM act WHERE act.sso_code = 'CYPA1993';
```

```text
-- act_by_sso_code (GET /acts/{sso_code}), hansard_positions
Index Scan using act_sso_code_key on act  (cost=0.28..8.29 rows=1 width=47) (actual time=0.006..0.006 rows=1 loops=1)
  Index Cond: (sso_code = 'CYPA1993'::text)
Execution Time: 0.010 ms
```

```sql
-- acts_by_ids (GET /bills/{report_slug}; 2 Acts)
SELECT act.id, act.sso_code, act.title FROM act WHERE act.id IN (237, 238) ORDER BY act.sso_code;
```

```text
-- acts_by_ids (GET /bills/{report_slug}), hansard_positions
Sort  (cost=12.55..12.55 rows=2 width=47) (actual time=0.037..0.037 rows=2 loops=1)
  ->  Seq Scan on act  (cost=0.00..12.54 rows=2 width=47) (actual time=0.017..0.032 rows=2 loops=1)
        Filter: (id = ANY ('{237,238}'::integer[]))
Execution Time: 0.041 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- acts_by_ids (GET /bills/{report_slug}), sequential scans off
Sort  (cost=12.60..12.60 rows=2 width=47) (actual time=0.187..0.188 rows=2 loops=1)
  ->  Index Scan using act_pkey on act  (cost=0.28..12.59 rows=2 width=47) (actual time=0.020..0.021 rows=2 loops=1)
        Index Cond: (id = ANY ('{237,238}'::integer[]))
Execution Time: 0.194 ms
```

```sql
-- acts_all (GET /acts; 523 rows)
SELECT act.id, act.sso_code, act.title FROM act ORDER BY act.title, act.id;
```

```text
-- acts_all (GET /acts), hansard_positions
Sort  (cost=34.85..36.15 rows=523 width=47) (actual time=0.291..0.304 rows=523 loops=1)
  ->  Seq Scan on act  (cost=0.00..11.23 rows=523 width=47) (actual time=0.005..0.027 rows=523 loops=1)
Execution Time: 0.320 ms
```

## Indexes of acthistoryentry

```sql
CREATE INDEX ix_acthistoryentry_act_id ON acthistoryentry (act_id);
CREATE INDEX ix_acthistoryentry_bill_id ON acthistoryentry (bill_id);
```

Rows in the copy (planner estimate): 9,905. Index sizes there: `ix_acthistoryentry_act_id` 96 kB, `ix_acthistoryentry_bill_id` 120 kB.

Needed by `GET /acts/{sso_code}` (the Act's entries, by `act_id`), `GET /bills/{report_slug}` and `GET /reports/{report_slug}` (the entries that link to the bill, by `bill_id`) and the `act` filter of `GET /search/speeches`. The first reads `ix_acthistoryentry_act_id` and sorts on `ordinal`; `uq_acthistoryentry_act_id_ordinal` could return the rows in order, and at 226 rows the planner prefers the cheaper index and a sort. The second reads `ix_acthistoryentry_bill_id` and hash-joins `act` for the code sort.

```sql
-- act_history_entries_by_act_id (GET /acts/{sso_code}; Act 237, 226 rows)
SELECT acthistoryentry.id, acthistoryentry.ordinal, acthistoryentry.printed_law_number, acthistoryentry.printed_title, acthistoryentry.printed_bill_number, acthistoryentry.first_reading_date, acthistoryentry.second_reading_date, acthistoryentry.third_reading_date, acthistoryentry.commencement_date, acthistoryentry.kind, acthistoryentry.bill_link_source, acthistoryentry.act_id, acthistoryentry.bill_id FROM acthistoryentry WHERE acthistoryentry.act_id = 237 ORDER BY acthistoryentry.ordinal DESC;
```

```text
-- act_history_entries_by_act_id (GET /acts/{sso_code}), hansard_positions
Sort  (cost=77.06..77.62 rows=226 width=112) (actual time=0.106..0.112 rows=226 loops=1)
  ->  Index Scan using ix_acthistoryentry_act_id on acthistoryentry  (cost=0.29..68.22 rows=226 width=112) (actual time=0.007..0.062 rows=226 loops=1)
        Index Cond: (act_id = 237)
Execution Time: 0.124 ms
```

```sql
-- act_history_entries_by_bill_id (GET /bills/{report_slug}; bill 2540, 171 rows)
SELECT acthistoryentry.id, acthistoryentry.ordinal, acthistoryentry.printed_law_number, acthistoryentry.printed_title, acthistoryentry.printed_bill_number, acthistoryentry.first_reading_date, acthistoryentry.second_reading_date, acthistoryentry.third_reading_date, acthistoryentry.commencement_date, acthistoryentry.kind, acthistoryentry.bill_link_source, acthistoryentry.act_id, acthistoryentry.bill_id FROM acthistoryentry JOIN act ON act.id = acthistoryentry.act_id WHERE acthistoryentry.bill_id = 2540 ORDER BY act.sso_code, acthistoryentry.ordinal;
```

```text
-- act_history_entries_by_bill_id (GET /bills/{report_slug}), hansard_positions
Sort  (cost=404.25..404.67 rows=171 width=120) (actual time=0.343..0.348 rows=171 loops=1)
  ->  Hash Join  (cost=23.38..397.90 rows=171 width=120) (actual time=0.111..0.254 rows=171 loops=1)
        ->  Bitmap Heap Scan on acthistoryentry  (cost=5.61..379.69 rows=171 width=112) (actual time=0.022..0.126 rows=171 loops=1)
              Recheck Cond: (bill_id = 2540)
              ->  Bitmap Index Scan on ix_acthistoryentry_bill_id  (cost=0.00..5.57 rows=171 width=0) (actual time=0.010..0.011 rows=171 loops=1)
                    Index Cond: (bill_id = 2540)
        ->  Hash  (cost=11.23..11.23 rows=523 width=12) (actual time=0.085..0.085 rows=523 loops=1)
              ->  Seq Scan on act  (cost=0.00..11.23 rows=523 width=12) (actual time=0.003..0.035 rows=523 loops=1)
Execution Time: 0.369 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- act_history_entries_by_bill_id (GET /bills/{report_slug}), sequential scans off
Sort  (cost=426.14..426.56 rows=171 width=120) (actual time=0.368..0.373 rows=171 loops=1)
  ->  Hash Join  (cost=45.27..419.79 rows=171 width=120) (actual time=0.141..0.280 rows=171 loops=1)
        ->  Bitmap Heap Scan on acthistoryentry  (cost=5.61..379.69 rows=171 width=112) (actual time=0.021..0.122 rows=171 loops=1)
              Recheck Cond: (bill_id = 2540)
              ->  Bitmap Index Scan on ix_acthistoryentry_bill_id  (cost=0.00..5.57 rows=171 width=0) (actual time=0.009..0.009 rows=171 loops=1)
                    Index Cond: (bill_id = 2540)
        ->  Hash  (cost=33.12..33.12 rows=523 width=12) (actual time=0.116..0.116 rows=523 loops=1)
              ->  Index Scan using act_pkey on act  (cost=0.28..33.12 rows=523 width=12) (actual time=0.005..0.051 rows=523 loops=1)
Execution Time: 0.397 ms
```

The join in `act_history_entries_by_bill_id` reads `act` with a `Seq Scan` and hashes all 523 rows; with sequential scans off it reads `act_pkey` in 0.40 ms against 0.37 ms. Same finding as the `act` section: the table is small and bounded by the number of Acts.

## Indexes of attendance_office

```sql
CREATE UNIQUE INDEX attendance_office_pkey ON attendance_office (id);
```

Rows in the copy (planner estimate): 55,391. Index sizes there: `attendance_office_pkey` 2440 kB.

Needed by `GET /offices/memberships/{membership_id}/printed-ranges` (unreleased), which reads the first and last attendance line of each printed range by primary key. `GET /people/{person_id}/printed-ranges` also reads the attendance lines of a Parliament 1 range that starts before 8 December 1965, to split it at that date. That read reaches `attendance_office` through `uq_attendance_office_attendance_id`, the scraper's key to `attendance`, and `attendance` through `uq_attendance_sitting_id_speaker_id`. It scans `sitting` (1,758 rows) because the sitting date is stored as text, and no index covers `to_date`. It runs once for each such range, and for a Member there are at most a few.

```sql
-- attendance_offices_of_a_range (GET /people/{person_id}/printed-ranges; the longest range, 186 rows)
SELECT to_date(sitting.sitting_date, 'DD-MM-YYYY'), attendance_office.* FROM attendance_office JOIN attendance ON attendance.id = attendance_office.attendance_id JOIN sitting ON sitting.id = attendance.sitting_id WHERE attendance.speaker_id = 30 AND attendance_office.office_printed = 'Prime Minister' AND to_date(sitting.sitting_date, 'DD-MM-YYYY') >= '1959-07-01' AND to_date(sitting.sitting_date, 'DD-MM-YYYY') <= '1965-12-31';
```

```text
-- attendance_offices_of_a_range (GET /people/{person_id}/printed-ranges), hansard_positions
Nested Loop  (cost=0.71..228.74 rows=1 width=168) (actual time=0.161..4.369 rows=186 loops=1)
  ->  Nested Loop  (cost=0.42..215.17 rows=2 width=13) (actual time=0.144..2.848 rows=186 loops=1)
        ->  Seq Scan on sitting  (cost=0.00..139.16 rows=9 width=13) (actual time=0.121..1.352 rows=187 loops=1)
        ->  Index Scan using uq_attendance_sitting_id_speaker_id on attendance  (actual time=0.007..0.007 rows=1 loops=187)
  ->  Index Scan using uq_attendance_office_attendance_id on attendance_office  (actual time=0.007..0.007 rows=1 loops=186)
Execution Time: 4.486 ms
```

```sql
-- attendance_offices_by_ids (GET /offices/memberships/{membership_id}/printed-ranges; 2 rows)
SELECT attendance_office.id, attendance_office.entry_line_printed, attendance_office.source, attendance_office.extracted_at FROM attendance_office WHERE attendance_office.id IN (75395, 75396);
```

```text
-- attendance_offices_by_ids (GET /offices/memberships/{membership_id}/printed-ranges), hansard_positions
Index Scan using attendance_office_pkey on attendance_office  (cost=0.29..12.63 rows=2 width=105) (actual time=0.007..0.008 rows=2 loops=1)
  Index Cond: (id = ANY ('{75395,75396}'::integer[]))
Execution Time: 0.012 ms
```

## Indexes of office_printed_range

```sql
CREATE INDEX ix_office_printed_range_speaker_id ON office_printed_range (speaker_id);
```

Rows in the copy (planner estimate): 1,522. Index sizes there: `ix_office_printed_range_speaker_id` 72 kB.

Needed by `GET /offices/memberships/{membership_id}/printed-ranges`, which lists a Membership's ranges in date order, and by the member timeline, which reads the ranges of every Membership of a person in one statement (`royce/member-timeline`, `CRUDOfficePrintedRange.get_all_by_membership_ids`). Both filter `speaker_id` and use `ix_office_printed_range_speaker_id`, then sort the rows on `first_sitting_date` and `id`. The timeline statement is not on this branch; its SQL below is compiled from that branch's method, and person 5's six Memberships hold 34 ranges. `uq_office_printed_range_first_attendance_office_id` is the scraper's key and no API statement reads it.

```sql
-- office_printed_ranges_by_membership_id (GET /offices/memberships/{membership_id}/printed-ranges; Membership 330, 16 rows)
SELECT office_printed_range.id, office_printed_range.office_printed, office_printed_range.office_class, office_printed_range.sitting_count, office_printed_range.first_sitting_date, office_printed_range.last_sitting_date, office_printed_range.speaker_id, office_printed_range.first_attendance_office_id, office_printed_range.last_attendance_office_id FROM office_printed_range WHERE office_printed_range.speaker_id = 330 ORDER BY office_printed_range.first_sitting_date, office_printed_range.id;
```

```text
-- office_printed_ranges_by_membership_id (GET /offices/memberships/{membership_id}/printed-ranges), hansard_positions
Sort  (cost=8.96..9.00 rows=16 width=96) (actual time=0.012..0.012 rows=16 loops=1)
  ->  Index Scan using ix_office_printed_range_speaker_id on office_printed_range  (cost=0.28..8.64 rows=16 width=96) (actual time=0.005..0.008 rows=16 loops=1)
        Index Cond: (speaker_id = 330)
Execution Time: 0.018 ms
```

```sql
-- office_printed_ranges_by_membership_ids (member timeline; person 5, Memberships 135, 200, 276, 352, 5 and 68, 34 rows)
SELECT office_printed_range.id, office_printed_range.office_printed, office_printed_range.office_class, office_printed_range.sitting_count, office_printed_range.first_sitting_date, office_printed_range.last_sitting_date, office_printed_range.speaker_id, office_printed_range.first_attendance_office_id, office_printed_range.last_attendance_office_id FROM office_printed_range WHERE office_printed_range.speaker_id IN (135, 200, 276, 352, 5, 68) ORDER BY office_printed_range.first_sitting_date, office_printed_range.id;
```

```text
-- office_printed_ranges_by_membership_ids (member timeline), hansard_positions
Sort  (cost=19.44..19.52 rows=34 width=96) (actual time=0.027..0.028 rows=34 loops=1)
  ->  Index Scan using ix_office_printed_range_speaker_id on office_printed_range  (cost=0.28..18.57 rows=34 width=96) (actual time=0.009..0.019 rows=34 loops=1)
        Index Cond: (speaker_id = ANY ('{135,200,276,352,5,68}'::integer[]))
Execution Time: 0.035 ms
```

## Indexes of report_put_to

```sql
CREATE INDEX ix_report_put_to_sprs_report_id ON report_put_to (sprs_report_id);
CREATE INDEX ix_report_put_to_office_printed ON report_put_to (office_printed);
```

Rows in the copy (planner estimate): 31,884. Index sizes there: `ix_report_put_to_sprs_report_id` 2592 kB, `ix_report_put_to_office_printed` 312 kB.

Three statements read this table. `GET /offices/reports/{report_slug}` and `GET /offices/ministries/{ministry_id}/questions` read the rows of one report or a page of reports by `sprs_report_id` (`ix_report_put_to_sprs_report_id`; `uq_report_put_to_sprs_report_id_ordinal` also starts with that column and the planner prefers the single-column index). `GET /offices/ministries` counts, for every ministry, the reports put to it. That count joins `report_put_to` to `office_title_ministry` on the printed office title and reads every row of `report_put_to`.

**Finding.** `report_put_to_ministry_report_counts` runs a `Seq Scan` on `report_put_to`, 31,883 rows, and takes 69 ms. The table grows with each new question report, so the time grows with the corpus. No index helps an aggregate over every row: with sequential scans off the planner reads `ix_report_put_to_office_printed` and `ix_office_title_ministry_office_printed` for a merge join and takes 89 ms. The counts are what the endpoint exists to show, so the choice is to cache the answer or accept the scan; the API's response cache already holds each GET for an hour.

```sql
-- report_put_to_by_sprs_report_id (GET /offices/reports/{report_slug}; oral-answer-3362#, 8 rows)
SELECT report_put_to.id, report_put_to.ordinal, report_put_to.office_printed, report_put_to.printed_text, report_put_to.sprs_report_id FROM report_put_to WHERE report_put_to.sprs_report_id = 'oral-answer-3362#' ORDER BY report_put_to.ordinal;
```

```text
-- report_put_to_by_sprs_report_id (GET /offices/reports/{report_slug}), hansard_positions
Sort  (cost=37.49..37.51 rows=9 width=116) (actual time=0.016..0.017 rows=8 loops=1)
  ->  Bitmap Heap Scan on report_put_to  (cost=4.48..37.35 rows=9 width=116) (actual time=0.011..0.012 rows=8 loops=1)
        Recheck Cond: ((sprs_report_id)::text = 'oral-answer-3362#'::text)
        ->  Bitmap Index Scan on ix_report_put_to_sprs_report_id  (cost=0.00..4.48 rows=9 width=0) (actual time=0.008..0.008 rows=8 loops=1)
              Index Cond: ((sprs_report_id)::text = 'oral-answer-3362#'::text)
Execution Time: 0.023 ms
```

```sql
-- report_put_to_by_sprs_report_ids (GET /offices/ministries/{ministry_id}/questions)
SELECT report_put_to.id, report_put_to.ordinal, report_put_to.office_printed, report_put_to.printed_text, report_put_to.sprs_report_id FROM report_put_to WHERE report_put_to.sprs_report_id IN ('oral-answer-3362#') ORDER BY report_put_to.sprs_report_id, report_put_to.ordinal;
```

```text
-- report_put_to_by_sprs_report_ids (GET /offices/ministries/{ministry_id}/questions), hansard_positions
Sort  (cost=37.49..37.51 rows=9 width=116) (actual time=0.022..0.022 rows=8 loops=1)
  ->  Bitmap Heap Scan on report_put_to  (cost=4.48..37.35 rows=9 width=116) (actual time=0.015..0.016 rows=8 loops=1)
        Recheck Cond: ((sprs_report_id)::text = 'oral-answer-3362#'::text)
        ->  Bitmap Index Scan on ix_report_put_to_sprs_report_id  (cost=0.00..4.48 rows=9 width=0) (actual time=0.010..0.010 rows=8 loops=1)
              Index Cond: ((sprs_report_id)::text = 'oral-answer-3362#'::text)
Execution Time: 0.029 ms
```

```sql
-- report_put_to_ministry_report_counts (GET /offices/ministries)
SELECT office_title_ministry.ministry_id, count(distinct(report_put_to.sprs_report_id)) AS count_1 FROM report_put_to JOIN office_title_ministry ON office_title_ministry.office_printed = report_put_to.office_printed WHERE (report_put_to.sprs_report_id NOT IN ('oral-answer-1#')) GROUP BY office_title_ministry.ministry_id;
```

```text
-- report_put_to_ministry_report_counts (GET /offices/ministries), hansard_positions
GroupAggregate  (cost=5445.66..5797.00 rows=48 width=12) (actual time=65.221..68.505 rows=41 loops=1)
  ->  Sort  (cost=5445.66..5562.62 rows=46781 width=38) (actual time=64.668..65.707 rows=34089 loops=1)
        ->  Hash Join  (cost=89.46..1816.95 rows=46781 width=38) (actual time=0.323..6.790 rows=34089 loops=1)
              ->  Seq Scan on report_put_to  (cost=0.00..1020.55 rows=31883 width=66) (actual time=0.004..2.296 rows=31883 loops=1)
                    Filter: ((sprs_report_id)::text <> 'oral-answer-1#'::text)
              ->  Hash  (cost=67.54..67.54 rows=1754 width=74) (actual time=0.316..0.316 rows=1754 loops=1)
                    ->  Seq Scan on office_title_ministry  (cost=0.00..67.54 rows=1754 width=74) (actual time=0.002..0.135 rows=1754 loops=1)
Execution Time: 68.726 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- report_put_to_ministry_report_counts (GET /offices/ministries), sequential scans off
GroupAggregate  (cost=7624.92..7976.26 rows=48 width=12) (actual time=85.464..88.860 rows=41 loops=1)
  ->  Sort  (cost=7624.92..7741.87 rows=46781 width=38) (actual time=84.903..85.924 rows=34089 loops=1)
        ->  Merge Join  (cost=0.56..3996.20 rows=46781 width=38) (actual time=0.010..13.386 rows=34089 loops=1)
              ->  Index Scan using ix_office_title_ministry_office_printed on office_title_ministry  (cost=0.28..196.26 rows=1754 width=74) (actual time=0.003..0.188 rows=1062 loops=1)
              ->  Materialize  (cost=0.29..3252.60 rows=31883 width=66) (actual time=0.005..9.056 rows=34490 loops=1)
                    ->  Index Scan using ix_report_put_to_office_printed on report_put_to  (cost=0.29..3172.90 rows=31883 width=66) (actual time=0.005..6.324 rows=31883 loops=1)
                          Filter: ((sprs_report_id)::text <> 'oral-answer-1#'::text)
Execution Time: 89.129 ms
```

## Indexes of ministry

```sql
CREATE UNIQUE INDEX ministry_pkey ON ministry (id);
CREATE UNIQUE INDEX uq_ministry_name ON ministry (name);
```

Rows in the copy (planner estimate): 48. Index sizes there: `ministry_pkey` 16 kB, `uq_ministry_name` 16 kB.

Needed by every `/offices` endpoint that names a ministry, and by `GET /people/{person_id}/printed-ranges`. `get_by_ids` and `get_all` read 48 rows; Postgres sequentially scans the table (`ministry_pkey` once sequential scans are off), which is correct for 8 kB. `get` is a primary key lookup.

**Finding.** `ministries_by_ids` and `ministries_all` run a `Seq Scan` on `ministry`. The table holds the names of `data/ministry_names.json` and changes by hand, so it does not grow.

```sql
-- ministries_by_ids (GET /offices/ministries/{ministry_id}; 2 rows)
SELECT ministry.id, ministry.name FROM ministry WHERE ministry.id IN (2, 24);
```

```text
-- ministries_by_ids (GET /offices/ministries/{ministry_id}), hansard_positions
Seq Scan on ministry  (cost=0.00..1.60 rows=2 width=25) (actual time=0.003..0.005 rows=2 loops=1)
  Filter: (id = ANY ('{2,24}'::integer[]))
Execution Time: 0.008 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- ministries_by_ids (GET /offices/ministries/{ministry_id}), sequential scans off
Index Scan using ministry_pkey on ministry  (cost=0.14..8.18 rows=2 width=25) (actual time=0.005..0.006 rows=2 loops=1)
  Index Cond: (id = ANY ('{2,24}'::integer[]))
Execution Time: 0.009 ms
```

```sql
-- ministries_all (GET /offices/ministries; 48 rows)
SELECT ministry.id, ministry.name FROM ministry ORDER BY ministry.name, ministry.id;
```

```text
-- ministries_all (GET /offices/ministries), hansard_positions
Sort  (cost=2.82..2.94 rows=48 width=25) (actual time=0.025..0.027 rows=48 loops=1)
  ->  Seq Scan on ministry  (cost=0.00..1.48 rows=48 width=25) (actual time=0.002..0.004 rows=48 loops=1)
Execution Time: 0.031 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- ministries_all (GET /offices/ministries), sequential scans off
Incremental Sort  (cost=0.42..15.02 rows=48 width=25) (actual time=0.021..0.029 rows=48 loops=1)
  ->  Index Scan using uq_ministry_name on ministry  (cost=0.14..12.86 rows=48 width=25) (actual time=0.005..0.011 rows=48 loops=1)
Execution Time: 0.037 ms
```

## Indexes of office_title_ministry

```sql
CREATE INDEX ix_office_title_ministry_ministry_id ON office_title_ministry (ministry_id);
CREATE INDEX ix_office_title_ministry_office_printed ON office_title_ministry (office_printed);
```

Rows in the copy (planner estimate): 1,754. Index sizes there: `ix_office_title_ministry_ministry_id` 56 kB, `ix_office_title_ministry_office_printed` 232 kB.

Three statements read this table. `GET /offices/ministries/{ministry_id}` lists a ministry's printed titles by `ministry_id` (`ix_office_title_ministry_ministry_id`). `GET /offices/ministries/{ministry_id}/questions`, `GET /offices/reports/{report_slug}` and both printed-ranges endpoints (`GET /people/{person_id}/printed-ranges` and `GET /offices/memberships/{membership_id}/printed-ranges`) look up the ministries of printed titles by `office_printed` (`ix_office_title_ministry_office_printed`). `GET /offices/ministries` counts titles per ministry with an index-only scan of the `ministry_id` index.

```sql
-- office_title_ministries_by_ministry_id (GET /offices/ministries/{ministry_id}; ministry 2, 134 rows)
SELECT office_title_ministry.id, office_title_ministry.office_printed, office_title_ministry.ordinal, office_title_ministry.source, office_title_ministry.ministry_id FROM office_title_ministry WHERE office_title_ministry.ministry_id = 2 ORDER BY office_title_ministry.office_printed;
```

```text
-- office_title_ministries_by_ministry_id (GET /offices/ministries/{ministry_id}), hansard_positions
Sort  (cost=61.73..62.06 rows=134 width=86) (actual time=0.205..0.209 rows=134 loops=1)
  ->  Bitmap Heap Scan on office_title_ministry  (cost=5.32..56.99 rows=134 width=86) (actual time=0.011..0.040 rows=134 loops=1)
        Recheck Cond: (ministry_id = 2)
        ->  Bitmap Index Scan on ix_office_title_ministry_ministry_id  (cost=0.00..5.28 rows=134 width=0) (actual time=0.008..0.008 rows=134 loops=1)
              Index Cond: (ministry_id = 2)
Execution Time: 0.218 ms
```

```sql
-- office_title_ministries_by_office_printeds (GET /offices/ministries/{ministry_id}/questions)
SELECT office_title_ministry.id, office_title_ministry.office_printed, office_title_ministry.ordinal, office_title_ministry.source, office_title_ministry.ministry_id FROM office_title_ministry WHERE office_title_ministry.office_printed IN ('Acting Minister for Communications') ORDER BY office_title_ministry.office_printed, office_title_ministry.ordinal;
```

```text
-- office_title_ministries_by_office_printeds (GET /offices/ministries/{ministry_id}/questions), hansard_positions
Sort  (cost=8.30..8.31 rows=1 width=86) (actual time=0.012..0.013 rows=1 loops=1)
  ->  Index Scan using ix_office_title_ministry_office_printed on office_title_ministry  (cost=0.28..8.29 rows=1 width=86) (actual time=0.009..0.009 rows=1 loops=1)
        Index Cond: ((office_printed)::text = 'Acting Minister for Communications'::text)
Execution Time: 0.018 ms
```

```sql
-- office_title_counts_by_ministry_id (GET /offices/ministries; 1,754 rows)
SELECT office_title_ministry.ministry_id, count(*) AS count_1 FROM office_title_ministry GROUP BY office_title_ministry.ministry_id;
```

```text
-- office_title_counts_by_ministry_id (GET /offices/ministries), hansard_positions
GroupAggregate  (cost=0.28..63.84 rows=48 width=12) (actual time=0.034..0.185 rows=48 loops=1)
  ->  Index Only Scan using ix_office_title_ministry_ministry_id on office_title_ministry  (cost=0.28..54.59 rows=1754 width=4) (actual time=0.021..0.091 rows=1754 loops=1)
Execution Time: 0.194 ms
```

## Indexes of ministry_see_also

```sql
CREATE UNIQUE INDEX uq_ministry_see_also_pair ON ministry_see_also (ministry_id, see_also_ministry_id);
```

Rows in the copy (planner estimate): 5. Index sizes there: `uq_ministry_see_also_pair` 16 kB.

Needed by `GET /offices/ministries/{ministry_id}`, which lists the sourced links from one ministry. The table holds 5 rows and the leading column of `uq_ministry_see_also_pair` is `ministry_id`; Postgres scans the 8 kB table, and reads the index once sequential scans are off.

**Finding.** `ministry_see_alsos_by_ministry_id` runs a `Seq Scan` on `ministry_see_also`. The table is hand-kept and does not grow.

```sql
-- ministry_see_alsos_by_ministry_id (GET /offices/ministries/{ministry_id}; ministry 24)
SELECT ministry_see_also.id, ministry_see_also.note, ministry_see_also.source_url, ministry_see_also.ministry_id, ministry_see_also.see_also_ministry_id FROM ministry_see_also WHERE ministry_see_also.ministry_id = 24 ORDER BY ministry_see_also.see_also_ministry_id;
```

```text
-- ministry_see_alsos_by_ministry_id (GET /offices/ministries/{ministry_id}), hansard_positions
Sort  (cost=1.07..1.08 rows=2 width=208) (actual time=0.006..0.007 rows=2 loops=1)
  ->  Seq Scan on ministry_see_also  (cost=0.00..1.06 rows=2 width=208) (actual time=0.003..0.004 rows=2 loops=1)
        Filter: (ministry_id = 24)
Execution Time: 0.012 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- ministry_see_alsos_by_ministry_id (GET /offices/ministries/{ministry_id}), sequential scans off
Index Scan using uq_ministry_see_also_pair on ministry_see_also  (cost=0.13..8.17 rows=2 width=208) (actual time=0.004..0.005 rows=2 loops=1)
  Index Cond: (ministry_id = 24)
Execution Time: 0.009 ms
```

## Indexes of report_participant

```sql
CREATE INDEX ix_report_participant_report_id ON report_participant (report_id);
```

Rows in the copy (planner estimate): 84,084. Index sizes there: `ix_report_participant_report_id` 1392 kB.

Three statements read this table. `GET /offices/reports/{report_slug}` and `GET /offices/ministries/{ministry_id}/questions` read the participants of one report or a page of reports by `report_id` and `role` (`ix_report_participant_report_id`, with `role` and the sort on `ordinal` applied to the few rows the index returns). `GET /offices/ministries` counts, for every ministry, the reports an official answered, from every ANSWERER row joined to `office_title_ministry` on the printed office.

**Finding.** `report_participant_ministry_report_counts` runs a `Seq Scan` on `report_participant` (84,084 rows, 31,831 of them ANSWERER), 26 ms. No index covers `role`, and one would not help: ANSWERER is 38 per cent of the table. With sequential scans off the planner scans all of `ix_report_participant_report_id` and takes 40 ms. The table grows with each new question report, so the time grows with the corpus. Same remedy as `report_put_to`: the response cache holds the answer for an hour.

```sql
-- report_participants_by_report_id_and_role (GET /offices/reports/{report_slug}; report 50326, ASKER, 33 rows)
SELECT report_participant.id, report_participant.ordinal, report_participant.role, report_participant.printed_name, report_participant.answering_for_printed, report_participant.office_printed, report_participant.office_class, report_participant.report_id, report_participant.speaker_id FROM report_participant WHERE report_participant.report_id = 50326 AND report_participant.role = 'ASKER' ORDER BY report_participant.ordinal;
```

```text
-- report_participants_by_report_id_and_role (GET /offices/reports/{report_slug}), hansard_positions
Sort  (cost=9.39..9.43 rows=16 width=130) (actual time=0.019..0.020 rows=33 loops=1)
  ->  Index Scan using ix_report_participant_report_id on report_participant  (cost=0.29..9.07 rows=16 width=130) (actual time=0.009..0.014 rows=33 loops=1)
        Index Cond: (report_id = 50326)
        Filter: (role = 'ASKER'::participantrole)
Execution Time: 0.028 ms
```

```sql
-- report_participants_by_report_ids_and_role (GET /offices/ministries/{ministry_id}/questions; ANSWERER)
SELECT report_participant.id, report_participant.ordinal, report_participant.role, report_participant.printed_name, report_participant.answering_for_printed, report_participant.office_printed, report_participant.office_class, report_participant.report_id, report_participant.speaker_id FROM report_participant WHERE report_participant.report_id IN (50326, 50327) AND report_participant.role = 'ANSWERER' ORDER BY report_participant.report_id, report_participant.ordinal;
```

```text
-- report_participants_by_report_ids_and_role (GET /offices/ministries/{ministry_id}/questions), hansard_positions
Incremental Sort  (cost=1.12..14.15 rows=16 width=130) (actual time=0.018..0.019 rows=2 loops=1)
  ->  Index Scan using ix_report_participant_report_id on report_participant  (cost=0.29..13.43 rows=16 width=130) (actual time=0.013..0.016 rows=2 loops=1)
        Index Cond: (report_id = ANY ('{50326,50327}'::integer[]))
        Filter: (role = 'ANSWERER'::participantrole)
Execution Time: 0.025 ms
```

```sql
-- report_participant_ministry_report_counts (GET /offices/ministries; ANSWERER)
SELECT office_title_ministry.ministry_id, count(distinct(report_participant.report_id)) AS count_1 FROM report_participant JOIN office_title_ministry ON office_title_ministry.office_printed = report_participant.office_printed WHERE report_participant.role = 'ANSWERER' AND (report_participant.report_id NOT IN (7)) GROUP BY office_title_ministry.ministry_id;
```

```text
-- report_participant_ministry_report_counts (GET /offices/ministries), hansard_positions
GroupAggregate  (cost=4640.35..4802.07 rows=48 width=12) (actual time=22.197..25.802 rows=46 loops=1)
  ->  Sort  (cost=4640.35..4694.09 rows=21499 width=8) (actual time=21.706..22.914 rows=43256 loops=1)
        ->  Hash Join  (cost=89.46..3093.28 rows=21499 width=8) (actual time=0.320..11.513 rows=43256 loops=1)
              ->  Seq Scan on report_participant  (cost=0.00..2549.26 rows=31942 width=47) (actual time=0.005..6.113 rows=31831 loops=1)
                    Filter: ((report_id <> 7) AND (role = 'ANSWERER'::participantrole))
              ->  Hash  (cost=67.54..67.54 rows=1754 width=74) (actual time=0.312..0.312 rows=1754 loops=1)
                    ->  Seq Scan on office_title_ministry  (cost=0.00..67.54 rows=1754 width=74) (actual time=0.002..0.125 rows=1754 loops=1)
Execution Time: 25.966 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- report_participant_ministry_report_counts (GET /offices/ministries), sequential scans off
GroupAggregate  (cost=5888.78..6050.50 rows=48 width=12) (actual time=32.428..39.411 rows=46 loops=1)
  ->  Sort  (cost=5888.78..5942.53 rows=21499 width=8) (actual time=31.778..33.426 rows=43256 loops=1)
        ->  Hash Join  (cost=218.48..4341.71 rows=21499 width=8) (actual time=0.423..17.199 rows=43256 loops=1)
              ->  Index Scan using ix_report_participant_report_id on report_participant  (cost=0.29..3668.97 rows=31942 width=47) (actual time=0.008..10.523 rows=31831 loops=1)
                    Filter: ((report_id <> 7) AND (role = 'ANSWERER'::participantrole))
              ->  Hash  (cost=196.26..196.26 rows=1754 width=74) (actual time=0.409..0.410 rows=1754 loops=1)
                    ->  Index Scan using ix_office_title_ministry_office_printed on office_title_ministry  (cost=0.28..196.26 rows=1754 width=74) (actual time=0.003..0.224 rows=1754 loops=1)
Execution Time: 39.615 ms
```

## Indexes of attached_file

```sql
CREATE INDEX ix_attached_file_sitting_id ON attached_file (sitting_id);
CREATE UNIQUE INDEX attached_file_pkey ON attached_file (id);
```

Rows in the copy (planner estimate): 2,893. Index sizes there: `ix_attached_file_sitting_id` 48 kB, `attached_file_pkey` 80 kB.

Needed by `GET /sittings/{sitting_date}/attached-files` (unreleased), which lists every file a sitting lists by `sitting_id` (`ix_attached_file_sitting_id`; `uq_attached_file_sitting_id_kind_sprs_file_id` starts with the same column and also returns the rows in sort order, but the planner prefers the single-column index and a sort), and by `GET /reports/{report_slug}/attached-files`, which reads the files its pointers tie to by primary key.

```sql
-- attached_files_by_sitting_id (GET /sittings/{sitting_date}/attached-files; sitting 6475, 34 rows)
SELECT attached_file.id, attached_file.kind, attached_file.sprs_file_id, attached_file.printed_title, attached_file.file_name, attached_file.section_type, attached_file.download_value, attached_file.sitting_id FROM attached_file WHERE attached_file.sitting_id = 6475 ORDER BY attached_file.kind, attached_file.sprs_file_id;
```

```text
-- attached_files_by_sitting_id (GET /sittings/{sitting_date}/attached-files), hansard_positions
Sort  (cost=10.79..10.88 rows=34 width=159) (actual time=0.024..0.025 rows=34 loops=1)
  ->  Index Scan using ix_attached_file_sitting_id on attached_file  (cost=0.28..9.93 rows=34 width=159) (actual time=0.007..0.014 rows=34 loops=1)
        Index Cond: (sitting_id = 6475)
Execution Time: 0.032 ms
```

```sql
-- attached_files_by_ids (GET /reports/{report_slug}/attached-files; 3 rows)
SELECT attached_file.id, attached_file.kind, attached_file.sprs_file_id, attached_file.printed_title, attached_file.file_name, attached_file.section_type, attached_file.download_value, attached_file.sitting_id FROM attached_file WHERE attached_file.id IN (1, 2, 3);
```

```text
-- attached_files_by_ids (GET /reports/{report_slug}/attached-files), hansard_positions
Index Scan using attached_file_pkey on attached_file  (cost=0.28..16.90 rows=3 width=159) (actual time=0.006..0.007 rows=3 loops=1)
  Index Cond: (id = ANY ('{1,2,3}'::integer[]))
Execution Time: 0.012 ms
```

## Indexes of attached_file_pointer

```sql
CREATE INDEX ix_attached_file_pointer_sprs_report_id ON attached_file_pointer (sprs_report_id);
```

Rows in the copy (planner estimate): 4,608. Index sizes there: `ix_attached_file_pointer_sprs_report_id` 200 kB.

Needed by both attached-file endpoints, which read the pointers of a report or of a sitting's reports by `sprs_report_id` and sort on `sprs_report_id` and `ordinal` (`ix_attached_file_pointer_sprs_report_id`; the unique index on `sprs_report_id` and `ordinal` could serve the sort, and the planner prefers the smaller single-column index and a sort over at most 30 rows). `ix_attached_file_pointer_attached_file_id` is read by the scraper's file-to-pointer tie, not by the API.

```sql
-- attached_file_pointers_by_sprs_report_ids (GET /reports/{report_slug}/attached-files; report budget-1898#, 30 rows)
SELECT attached_file_pointer.id, attached_file_pointer.ordinal, attached_file_pointer.printed_text, attached_file_pointer.download_value, attached_file_pointer.speech_ordinal, attached_file_pointer.sprs_report_id, attached_file_pointer.attached_file_id FROM attached_file_pointer WHERE attached_file_pointer.sprs_report_id IN ('budget-1898#') ORDER BY attached_file_pointer.sprs_report_id, attached_file_pointer.ordinal;
```

```text
-- attached_file_pointers_by_sprs_report_ids (GET /reports/{report_slug}/attached-files), hansard_positions
Sort  (cost=53.83..53.91 rows=30 width=132) (actual time=0.022..0.024 rows=30 loops=1)
  ->  Index Scan using ix_attached_file_pointer_sprs_report_id on attached_file_pointer  (cost=0.28..53.10 rows=30 width=132) (actual time=0.010..0.015 rows=30 loops=1)
        Index Cond: ((sprs_report_id)::text = 'budget-1898#'::text)
Execution Time: 0.033 ms
```

## Indexes of division

```sql
CREATE INDEX ix_division_sitting_date ON division (sitting_date);
CREATE INDEX ix_division_sprs_report_id ON division (sprs_report_id);
```

Rows in the copy (planner estimate): 303. Index sizes there: `ix_division_sitting_date` 16 kB, `ix_division_sprs_report_id` 48 kB.

Needed by `GET /divisions` (a page and a total count) and `GET /divisions/{division_id}` (a primary key lookup). The list filters by any of `parliament_number`, a date range on `sitting_date` and a report (`sprs_report_id`), outer-joins `report` for the taken-down check and sorts newest first with the id as tie-break. `ix_division_sitting_date` serves the date range and the newest-first sort, `ix_division_sprs_report_id` the report filter. No index holds `parliament_number`: a list filtered by Parliament alone reads `ix_division_sitting_date` backward and discards the rows of other Parliaments (for Parliament 0 it discards 142 rows on the way to the first 20).

`GET /reports/{report_slug}` reads `division` too, for its division notes, whatever `IS_UNRELEASED_ENDPOINTS_ENABLED` says. `divisions_by_sprs_report_id_and_list_status` finds the report's rows through `ix_division_sprs_report_id` and filters `list_status` after it: an index scan, 0.07 ms for report 25350 on hansard_positions (20 Nov 2026).

**Finding.** `divisions_count_filtered` runs a `Seq Scan` on `division` (303 rows; 25 for Parliament 14) and `divisions_by_parliament_number` filters `parliament_number` after an index walk. Both are cheap at this size (0.15 ms and 0.21 ms), and the table gains a few rows a year. No index is added.

```sql
-- divisions_filtered (GET /divisions; Parliament 14, 2020 to 2025, 25 rows, first 20)
SELECT division.id, division.sitting_date, division.parliament_number, division.speech_ordinal, division.count_source, division.printed_counts, division.ayes, division.noes, division.abstentions, division.absent, division.paired, division.list_status, division.printed_list, division.sprs_report_id FROM division LEFT OUTER JOIN report ON report.report_id = division.sprs_report_id WHERE division.parliament_number = 14 AND division.sitting_date >= '2020-01-01' AND division.sitting_date <= '2025-12-31' AND (report.id IS NULL OR (report.id NOT IN (7))) ORDER BY division.sitting_date DESC, division.id LIMIT 20 OFFSET 0;
```

```text
-- divisions_filtered (GET /divisions), hansard_positions
Limit  (cost=70.37..70.37 rows=2 width=1325) (actual time=0.137..0.140 rows=20 loops=1)
  ->  Sort  (cost=70.37..70.37 rows=2 width=1325) (actual time=0.136..0.138 rows=20 loops=1)
        ->  Nested Loop Left Join  (cost=4.84..70.36 rows=2 width=1325) (actual time=0.030..0.124 rows=25 loops=1)
              Filter: ((report.id IS NULL) OR (report.id <> 7))
              ->  Bitmap Heap Scan on division  (cost=4.43..53.47 rows=2 width=1325) (actual time=0.017..0.022 rows=25 loops=1)
                    Recheck Cond: ((sitting_date >= '2020-01-01'::date) AND (sitting_date <= '2025-12-31'::date))
                    Filter: (parliament_number = 14)
                    ->  Bitmap Index Scan on ix_division_sitting_date  (cost=0.00..4.43 rows=28 width=0) (actual time=0.008..0.008 rows=27 loops=1)
                          Index Cond: ((sitting_date >= '2020-01-01'::date) AND (sitting_date <= '2025-12-31'::date))
              ->  Index Scan using report_report_id_key on report  (cost=0.41..8.43 rows=1 width=42) (actual time=0.004..0.004 rows=1 loops=25)
                    Index Cond: ((report_id)::text = division.sprs_report_id)
Execution Time: 0.171 ms
```

```sql
-- divisions_filtered_by_report (GET /divisions; one report, 1 row)
SELECT division.id, division.sitting_date, division.parliament_number, division.speech_ordinal, division.count_source, division.printed_counts, division.ayes, division.noes, division.abstentions, division.absent, division.paired, division.list_status, division.printed_list, division.sprs_report_id FROM division LEFT OUTER JOIN report ON report.report_id = division.sprs_report_id WHERE division.sprs_report_id IN ('00069087-ZZ.00051352-ZZ_1#id057_19630405_S0002_T00061-bill#') AND (report.id IS NULL OR (report.id NOT IN (7))) ORDER BY division.sitting_date DESC, division.id LIMIT 20 OFFSET 0;
```

```text
-- divisions_filtered_by_report (GET /divisions), hansard_positions
Limit  (cost=16.75..16.75 rows=1 width=1325) (actual time=0.018..0.018 rows=1 loops=1)
  ->  Sort  (cost=16.75..16.75 rows=1 width=1325) (actual time=0.017..0.018 rows=1 loops=1)
        ->  Nested Loop Left Join  (cost=0.69..16.73 rows=1 width=1325) (actual time=0.015..0.015 rows=1 loops=1)
              Filter: ((report.id IS NULL) OR (report.id <> 7))
              ->  Index Scan using ix_division_sprs_report_id on division  (cost=0.27..8.29 rows=1 width=1325) (actual time=0.007..0.007 rows=1 loops=1)
                    Index Cond: (sprs_report_id = '00069087-ZZ.00051352-ZZ_1#id057_19630405_S0002_T00061-bill#'::text)
              ->  Index Scan using report_report_id_key on report  (cost=0.41..8.43 rows=1 width=42) (actual time=0.006..0.006 rows=1 loops=1)
                    Index Cond: ((report_id)::text = '00069087-ZZ.00051352-ZZ_1#id057_19630405_S0002_T00061-bill#'::text)
Execution Time: 0.032 ms
```

```sql
-- divisions_filtered_by_parliament_number (GET /divisions; Parliament 0, first 20)
SELECT division.id, division.sitting_date, division.parliament_number, division.speech_ordinal, division.count_source, division.printed_counts, division.ayes, division.noes, division.abstentions, division.absent, division.paired, division.list_status, division.printed_list, division.sprs_report_id FROM division LEFT OUTER JOIN report ON report.report_id = division.sprs_report_id WHERE division.parliament_number = 0 AND (report.id IS NULL OR (report.id NOT IN (7))) ORDER BY division.sitting_date DESC, division.id LIMIT 20 OFFSET 0;
```

```text
-- divisions_filtered_by_parliament_number (GET /divisions), hansard_positions
Limit  (cost=11.38..188.10 rows=20 width=1325) (actual time=0.196..0.197 rows=20 loops=1)
  ->  Incremental Sort  (cost=11.38..1433.95 rows=161 width=1325) (actual time=0.195..0.196 rows=20 loops=1)
        ->  Nested Loop Left Join  (cost=0.56..1427.72 rows=161 width=1325) (actual time=0.096..0.185 rows=21 loops=1)
              Filter: ((report.id IS NULL) OR (report.id <> 7))
              ->  Index Scan Backward using ix_division_sitting_date on division  (cost=0.15..188.08 rows=161 width=1325) (actual time=0.051..0.058 rows=21 loops=1)
                    Filter: (parliament_number = 0)
              ->  Index Scan using report_report_id_key on report  (cost=0.41..7.69 rows=1 width=42) (actual time=0.005..0.005 rows=1 loops=21)
Execution Time: 0.206 ms
```

```sql
-- divisions_count_filtered (GET /divisions; Parliament 14, 25 rows)
SELECT count(*) AS count_1 FROM division LEFT OUTER JOIN report ON report.report_id = division.sprs_report_id WHERE division.parliament_number = 14 AND (report.id IS NULL OR (report.id NOT IN (7)));
```

```text
-- divisions_count_filtered (GET /divisions), hansard_positions
Aggregate  (cost=272.98..272.99 rows=1 width=8) (actual time=0.142..0.143 rows=1 loops=1)
  ->  Nested Loop Left Join  (cost=0.41..272.91 rows=25 width=0) (actual time=0.011..0.140 rows=25 loops=1)
        Filter: ((report.id IS NULL) OR (report.id <> 7))
        ->  Seq Scan on division  (cost=0.00..61.79 rows=25 width=52) (actual time=0.004..0.059 rows=25 loops=1)
              Filter: (parliament_number = 14)
        ->  Index Scan using report_report_id_key on report  (cost=0.41..8.43 rows=1 width=42) (actual time=0.003..0.003 rows=1 loops=25)
              Index Cond: ((report_id)::text = division.sprs_report_id)
Execution Time: 0.155 ms
```

With `SET LOCAL enable_seqscan = off`, the same statement:

```text
-- divisions_count_filtered (GET /divisions), sequential scans off
Aggregate  (cost=425.08..425.09 rows=1 width=8) (actual time=0.166..0.167 rows=1 loops=1)
  ->  Nested Loop Left Join  (cost=0.69..425.02 rows=25 width=0) (actual time=0.076..0.164 rows=25 loops=1)
        Filter: ((report.id IS NULL) OR (report.id <> 7))
        ->  Index Scan using ix_division_sprs_report_id on division  (cost=0.27..213.89 rows=25 width=52) (actual time=0.068..0.073 rows=25 loops=1)
              Filter: (parliament_number = 14)
        ->  Index Scan using report_report_id_key on report  (cost=0.41..8.43 rows=1 width=42) (actual time=0.003..0.003 rows=1 loops=25)
              Index Cond: ((report_id)::text = division.sprs_report_id)
Execution Time: 0.184 ms
```

## Indexes of division_vote

```sql
CREATE INDEX ix_division_vote_division_id ON division_vote (division_id);
```

Rows in the copy (planner estimate): 11,062. Index sizes there: `ix_division_vote_division_id` 200 kB.

Needed by `GET /divisions/{division_id}`, which lists a division's vote rows by `division_id` and sorts them by list source and ordinal. The planner reads `ix_division_vote_division_id` and sorts; `uq_division_vote_division_id_list_source_ordinal` has the same leading column and the sort order, and the planner chooses the smaller index at 150 rows. `GET /reports/{report_slug}` reads the vote rows of all the report's divisions with `division_id IN (...)` in one statement, ordered by `division_id`, list source and ordinal; the planner uses the same `ix_division_vote_division_id`. `ix_division_vote_speaker_id` is read by no API statement yet.

```sql
-- division_votes_by_division_id (GET /divisions/{division_id}; division 47, 150 rows)
SELECT division_vote.id, division_vote.ordinal, division_vote.printed_name, division_vote.vote_choice, division_vote.list_source, division_vote.party, division_vote.is_party_uncertain, division_vote.division_id, division_vote.speaker_id FROM division_vote WHERE division_vote.division_id = 47 ORDER BY division_vote.list_source, division_vote.ordinal;
```

```text
-- division_votes_by_division_id (GET /divisions/{division_id}), hansard_positions
Sort  (cost=94.24..94.61 rows=150 width=61) (actual time=0.046..0.050 rows=150 loops=1)
  ->  Index Scan using ix_division_vote_division_id on division_vote  (cost=0.29..88.82 rows=150 width=61) (actual time=0.005..0.023 rows=150 loops=1)
        Index Cond: (division_id = 47)
Execution Time: 0.058 ms
```

## Indexes of division_party_count

```sql
CREATE INDEX ix_division_party_count_division_id ON division_party_count (division_id);
```

Rows in the copy (planner estimate): 1,086. Index sizes there: `ix_division_party_count_division_id` 32 kB.

Needed by `GET /divisions/{division_id}`, which lists the party breakdown by `division_id`. The planner reads `ix_division_party_count_division_id` and sorts on four columns; `uq_division_party_count_division_id_vote_choice_party` (declared `NULLS NOT DISTINCT`) is the scraper's key.

```sql
-- division_party_counts_by_division_id (GET /divisions/{division_id}; division 246, 16 rows)
SELECT division_party_count.id, division_party_count.member_count, division_party_count.uncertain_member_count, division_party_count.party, division_party_count.list_source, division_party_count.vote_choice, division_party_count.division_id FROM division_party_count WHERE division_party_count.division_id = 246 ORDER BY division_party_count.list_source, division_party_count.vote_choice, division_party_count.party, division_party_count.id;
```

```text
-- division_party_counts_by_division_id (GET /divisions/{division_id}), hansard_positions
Sort  (cost=8.88..8.92 rows=16 width=45) (actual time=0.016..0.016 rows=16 loops=1)
  ->  Index Scan using ix_division_party_count_division_id on division_party_count  (cost=0.28..8.56 rows=16 width=45) (actual time=0.006..0.007 rows=16 loops=1)
        Index Cond: (division_id = 246)
Execution Time: 0.022 ms
```

## Indexes of minutes

```sql
CREATE UNIQUE INDEX minutes_sitting_date_key ON minutes (sitting_date);
CREATE UNIQUE INDEX minutes_pkey ON minutes (id);
```

Rows in the copy (planner estimate): 626. Index sizes there: `minutes_sitting_date_key` 48 kB, `minutes_pkey` 48 kB.

Needed by `GET /minutes` (a page and a total count) and by `GET /divisions/{division_id}` (the paired minutes file, by primary key). The list filters on any of `status`, `date_from` and `date_to` and sorts newest sitting first. `minutes_sitting_date_key`, the unique index on `sitting_date`, serves the date filters and the sort, so the page is a backward index scan and an incremental sort. `ix_minutes_index_capture_id` is read by no API statement.

**Finding.** `minutes_count_filtered` runs a `Seq Scan` on `minutes` (626 rows) for the total count, and a `status` filter in `minutes_filtered` is applied to the rows the backward index scan returns. No index holds `status`. The table gains one row per sitting date, so it stays under a few thousand rows; 0.10 ms for the count.

```sql
-- minutes_filtered (GET /minutes; status TEXT_STORED from 2020-01-01, first 20)
SELECT minutes.id, minutes.sitting_date, minutes.printed_label, minutes.printed_parliament, minutes.file_url, minutes.archive_timestamp, minutes.file_format, minutes.status FROM minutes WHERE minutes.status = 'TEXT_STORED' AND minutes.sitting_date >= '2020-01-01' ORDER BY minutes.sitting_date DESC, minutes.id LIMIT 20 OFFSET 0;
```

```text
-- minutes_filtered (GET /minutes), hansard_positions
Limit  (cost=0.53..6.40 rows=20 width=202) (actual time=0.016..0.018 rows=20 loops=1)
  ->  Incremental Sort  (cost=0.53..64.45 rows=218 width=202) (actual time=0.016..0.017 rows=20 loops=1)
        ->  Index Scan Backward using minutes_sitting_date_key on minutes  (cost=0.28..54.64 rows=218 width=202) (actual time=0.007..0.011 rows=21 loops=1)
              Index Cond: (sitting_date >= '2020-01-01'::date)
              Filter: (status = 'TEXT_STORED'::minutesstatus)
Execution Time: 0.025 ms
```

```sql
-- minutes_filtered_unfiltered (GET /minutes; no filter, first 20)
SELECT minutes.id, minutes.sitting_date, minutes.printed_label, minutes.printed_parliament, minutes.file_url, minutes.archive_timestamp, minutes.file_format, minutes.status FROM minutes ORDER BY minutes.sitting_date DESC, minutes.id LIMIT 20 OFFSET 0;
```

```text
-- minutes_filtered_unfiltered (GET /minutes), hansard_positions
Limit  (cost=0.44..4.44 rows=20 width=202) (actual time=0.014..0.016 rows=20 loops=1)
  ->  Incremental Sort  (cost=0.44..125.61 rows=626 width=202) (actual time=0.014..0.014 rows=20 loops=1)
        ->  Index Scan Backward using minutes_sitting_date_key on minutes  (cost=0.28..97.44 rows=626 width=202) (actual time=0.004..0.009 rows=21 loops=1)
Execution Time: 0.022 ms
```

```sql
-- minutes_count_filtered (GET /minutes; status TEXT_STORED, 617 rows)
SELECT count(*) AS count_1 FROM minutes WHERE minutes.status = 'TEXT_STORED';
```

```text
-- minutes_count_filtered (GET /minutes), hansard_positions
Aggregate  (cost=55.37..55.38 rows=1 width=8) (actual time=0.097..0.097 rows=1 loops=1)
  ->  Seq Scan on minutes  (cost=0.00..53.83 rows=617 width=0) (actual time=0.012..0.077 rows=617 loops=1)
        Filter: (status = 'TEXT_STORED'::minutesstatus)
Execution Time: 0.104 ms
```

```sql
-- minutes_by_ids (GET /divisions/{division_id}; 2 rows)
SELECT minutes.id, minutes.sitting_date, minutes.printed_label, minutes.printed_parliament, minutes.file_url, minutes.archive_timestamp, minutes.file_format, minutes.status FROM minutes WHERE minutes.id IN (622, 623);
```

```text
-- minutes_by_ids (GET /divisions/{division_id}), hansard_positions
Index Scan using minutes_pkey on minutes  (cost=0.28..13.02 rows=2 width=202) (actual time=0.006..0.007 rows=2 loops=1)
  Index Cond: (id = ANY ('{622,623}'::integer[]))
Execution Time: 0.011 ms
```

## Indexes of minutes_division

```sql
CREATE INDEX ix_minutes_division_division_id ON minutes_division (division_id);
```

Rows in the copy (planner estimate): 50. Index sizes there: `ix_minutes_division_division_id` 16 kB.

Needed by `GET /divisions/{division_id}`, which finds the minutes division paired with a division by `division_id` (`ix_minutes_division_division_id`). `ix_minutes_division_minutes_id` and `uq_minutes_division_minutes_id_ordinal` are the scraper's keys and no API statement reads them.

```sql
-- minutes_divisions_by_division_id (GET /divisions/{division_id}; division 1)
SELECT minutes_division.id, minutes_division.ordinal, minutes_division.printed_counts, minutes_division.printed_list, minutes_division.list_status, minutes_division.pairing, minutes_division.minutes_id, minutes_division.division_id FROM minutes_division WHERE minutes_division.division_id = 1 ORDER BY minutes_division.minutes_id, minutes_division.ordinal;
```

```text
-- minutes_divisions_by_division_id (GET /divisions/{division_id}), hansard_positions
Sort  (cost=8.17..8.17 rows=1 width=1367) (actual time=0.007..0.007 rows=1 loops=1)
  ->  Index Scan using ix_minutes_division_division_id on minutes_division  (cost=0.14..8.16 rows=1 width=1367) (actual time=0.004..0.005 rows=1 loops=1)
        Index Cond: (division_id = 1)
Execution Time: 0.013 ms
```

## Ranking cost

Speech word search used to rank every match. `ts_rank` recomputed `to_tsvector('english', transcript)` for each matched row. On 14 October 2026, timed through a local API against production, "housing estate" (4,822 matches) took 1.5 to 1.8 s, "housing" with a person filter took 2.1 to 2.4 s, and "government" (137,785 matches) answered `503 search.timed_out`. The 17 October audit found "government" by relevance over 30 s in three of three runs, and by date at 12.9 s and 26.8 s.

Three commits changed that: the stored column (`1f8248d`, 17 October), the rum index with its `ANALYZE` (`aed4137`, 18 October) and the order clauses below (`11f0aa6`, 18 October). `ts_rank` is gone from speech search. Report title search still uses it. The relevance plan above stands, and the date orders rank only the cut described under `ix_report_title_fts`.

The `ORDER BY` clauses of `GET /search/speeches` with search words, from `api/crud/speech.py`. The date orders need `ix_speech_transcript_tsv_sitting_date_rum`, on production since 18 October 2026. Before it, production matched the clauses of `613c795`, which are in the "Newest first" and "Oldest first" paragraphs below:

```sql
-- relevance
ORDER BY speech.transcript_tsv <=> websearch_to_tsquery('english', 'government'), speech.sitting_date DESC, speech.id

-- relevance, with a member filter, a quoted OR search, or a date range on words with quotes or punctuation inside a word
ORDER BY (speech.transcript_tsv <=> websearch_to_tsquery('english', 'government')) + 0, speech.sitting_date DESC, speech.id

-- newest first
ORDER BY speech.sitting_date <=| '2100-01-01 00:00:00', speech.id

-- oldest first
ORDER BY speech.sitting_date |=> '1900-01-01 00:00:00', speech.id

-- newest first with a member filter (ASC for oldest first)
ORDER BY speech.sitting_date DESC, speech.id
```

Relevance. The rum index returns matches in `<=>` order, so the planner stops after the first page. Under a date range that scan would walk matches in rank order until 20 pass the filter: 3.88 s and 35,400 buffers for "government" in 1975 on the clone, against 0.03 s and 3,000 buffers from the report date index. Adding zero hides the order from the rum index. At `613c795` the planner then started from `ix_report_sitting_date_parliament_number`; with the date filter on `speech.sitting_date` it reads the range from `ix_speech_transcript_tsv_sitting_date_rum` and ranks only the matches in it: 4,022 buffers and 0.03 s on the clone. That holds only when the bounds are timestamps. The API sent `date` bounds until 21 October 2026, and the planner then read all of the word's matches from `ix_speech_transcript_tsv` and filtered the dates in the heap: "housing" in 2020, relevance page 1, took 45,186 buffers and 56 ms on the scratch copy, against 2,056 buffers and 7 ms with timestamps. A member filter takes the same zero since 21 October 2026, and the tie-break since then is `speech.sitting_date`, which equals the report's date on every row, in place of a subquery on `report`. Since 30 November 2026 a date range on plain words keeps the order, because the planner can now read a short range from `ix_speech_transcript_tsv_sitting_date_rum` and chooses to: on the desktop copy "government" in 1975 read 1,002 buffers that way, while "government" from 1965 to 2026, which production stopped at 10 s, fell from 111,051 buffers to 420 by walking the rum index in rank order, and "government" in 2024 rose from 3,473 to 6,244. All 37 dated searches compared, plain words, phrases, hyphenated words, an exclusion and an OR, returned the same page 1. Quotes or punctuation inside a word keep the zero under a date range, because "covid-19", "re-employment" and "5,000" came back from the index in a different order.

On 21 October 2026 relevance took two changes. A member filter now adds zero to the distance, as a date range does. Without it the planner walked `ix_speech_transcript_tsv_rum` in rank order and tested each match against the member: for "sir" and the four Memberships of person 349 that removed 179,708 rows to find 367, and took 1,355 ms and 112,417 buffers on the scratch copy, spilling to temp files. With zero added it intersects `ix_speech_speaker_id` with `ix_speech_transcript_tsv` and sorts the member's matches: 9.8 ms and 642 buffers. The tie-break moved from a subquery on `report`, run once for every row the sort pulled, to `speech.sitting_date`; "government" page 50 fell from 9,657 to 5,520 buffers with it. Interleaved on the scratch copy, 5 rounds, page and count together, medians: "sir" for person 349 2,010 to 28 ms, "housing" for person 170 69 to 22 ms (13,064 to 1,086 buffers), "government" for person 29 page 2 114 to 40 ms (1,879 to 4,055 buffers, because the plan now reads both indexes). Plain "government" pages 1, 2 and 50 and "housing" in written answers did not move beyond noise over 20 rounds (68.4 to 68.5 ms, 65.9 to 62.4, 66.3 to 68.5, 53.8 to 53.9). The page ids and their order were identical before and after for 1,236 inputs.

On 21 October 2026 the join to `report` also went from the word search page, its count and its per-report count whenever no Parliament or report type filter is set, as it did from a member's speeches without search words (see `ix_speech_speaker_id`). The dates filter `speech.sitting_date`, so only those two filters read `report`. Without a filter on `report` the join only checked that the speech has a report, and `speech.report_id IS NOT NULL` keeps the same rows because `speech.report_id` is a foreign key to `report`. Interleaved on the scratch copy, 10 rounds, warm medians, then with every shared buffer of the database evicted first, 3 rounds: "housing" in 2020 by relevance 10.5 to 5.5 ms warm and 66 to 14 ms evicted (7,437 to 1,229 buffers), its count 5.0 to 4.7 ms (1,445 to 889); "housing" for person 170 newest first 9.8 to 6.5 ms warm, 21 to 13 ms evicted; the "public housing" count 14.5 to 7.8 ms warm, 63 to 32 ms evicted (15,762 to 2,883 buffers), where the join had made the planner pick a parallel plan; the "government" count 3.9 to 3.4 ms warm, 8.9 to 4.9 ms evicted (2,894 to 1,312). The broad word pages read fewer buffers ("government" page 50 7,048 to 5,012) but did not move beyond noise ("government" by relevance 64.0 and 62.4 ms, page 50 62.5 and 61.3, newest first 42.6 and 45.3). Searches with a Parliament or a report type keep the join and did not change. 1,520 word inputs were identical before and after: the 8 words of the earlier comparisons under no filter, Parliament 14, written answers, four date ranges, five people, a person with a year and a person with a Parliament, by all three sorts on pages 1, 2 and 50, their capped counts, two of the filter sets also with excluded reports, and pages and per-report counts for three words in the 40 reports with the most speeches. Once `speech.report_type` exists (see "Indexes added on 31 October 2026"), a word search filters the type on `speech` and only a Parliament reads `report`. A relevance search with a report type and a hyphenated word ranks after filtering, as one with a date range and such a word does, because Postgres reads the word as a phrase and the rum index returns a phrase's matches in an order that disagrees with their `<=>` distance.

The page for "sir" and person 349 after the change, scratch copy, third run, not yet captured on production:

```sql
-- speech_search_relevance_person (GET /search/speeches?q=sir&person_id=349)
SELECT speech.id, speech.ordinal, speech.speaker, speech.transcript, speech.kind, speech.sitting_date, speech.report_id, speech.speaker_id FROM speech WHERE speech.report_id IS NOT NULL AND (speech.transcript_tsv @@ websearch_to_tsquery('english', 'sir')) AND speech.speaker_id IN (953, 1071, 1180, 1302) ORDER BY (speech.transcript_tsv <=> websearch_to_tsquery('english', 'sir')) + 0, speech.sitting_date DESC, speech.id LIMIT 21 OFFSET 0;
```

```text
-- speech_search_relevance_person (GET /search/speeches?q=sir&person_id=349), scratch copy, not yet captured on production
Limit  (cost=8241.99..8242.05 rows=21 width=416) (actual time=10.682..10.684 rows=21 loops=1)
  Buffers: shared hit=392
  ->  Sort  (cost=8241.99..8246.78 rows=1913 width=416) (actual time=10.682..10.683 rows=21 loops=1)
        Sort Key: (((transcript_tsv <=> '''sir'''::tsquery) + '0'::double precision)), sitting_date DESC, id
        Sort Method: top-N heapsort  Memory: 54kB
        Buffers: shared hit=392
        ->  Bitmap Heap Scan on speech  (cost=1326.29..8190.42 rows=1913 width=416) (actual time=10.381..10.574 rows=367 loops=1)
              Recheck Cond: ((speaker_id = ANY ('{953,1071,1180,1302}'::integer[])) AND (transcript_tsv @@ '''sir'''::tsquery))
              Filter: (report_id IS NOT NULL)
              Heap Blocks: exact=323
              Buffers: shared hit=392
              ->  BitmapAnd  (cost=1326.29..1326.29 rows=1913 width=0) (actual time=10.354..10.354 rows=0 loops=1)
                    Buffers: shared hit=60
                    ->  Bitmap Index Scan on ix_speech_speaker_id  (cost=0.00..133.41 rows=11160 width=0) (actual time=0.306..0.306 rows=11760 loops=1)
                          Index Cond: (speaker_id = ANY ('{953,1071,1180,1302}'::integer[]))
                          Buffers: shared hit=23
                    ->  Bitmap Index Scan on ix_speech_transcript_tsv  (cost=0.00..1191.68 rows=180468 width=0) (actual time=9.908..9.908 rows=180075 loops=1)
                          Index Cond: (transcript_tsv @@ '''sir'''::tsquery)
                          Buffers: shared hit=37
Planning:
  Buffers: shared hit=3
Planning Time: 0.070 ms
Execution Time: 10.866 ms
```

Newest first, at `613c795`. The key is the joined `report.sitting_date`, so a common word walks the report date index from the newest report and stops after the first page. With the subquery date the planner sorted every match: 34.7 to 38.5 s for "government" once the rum index existed, and one cold run passed 120 s.

Oldest first, at `613c795`. The key stays the subquery date and Postgres sorts every match. The alternative, walking the report date index forward, answers "government" in 0.01 s. But a word of recent decades walks sixty years of reports before its first match, and that takes 15 to 58 s or more.

`EXPLAIN ANALYZE` of the SQL the API at `613c795` emits, on production, read-only, 18 October 2026, first page. The API's statement timeout is 30 s. Relevance was run three times, seconds per run:

| Relevance | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| "government" | 0.58 | 3.30 | 0.60 |
| "government", Parliament 3 | 1.82 | 4.82 | 2.38 |
| "government", Parliament 14 | 0.56 | 2.35 | 0.41 |
| "government", 1975 only | 1.81 | 2.58 | 0.69 |
| phrase "national service" | 0.54 | 0.54 | 0.31 |
| "government", one member (five Memberships) | 0.15 | 0.29 | 0.15 |
| "government", written answers only | 3.51 | 6.28 | 1.68 |
| "housing estate", Parliament 8 | 0.14 | 0.22 | 0.12 |
| "government", page 6 | 0.35 | 0.49 | 0.50 |
| "minister" | 0.51 | 1.21 | 0.51 |
| "housing" | 0.26 | 0.20 | 0.18 |

Run 2 was the slowest in 8 of 11 shapes, and the cause was not isolated. The slowest single run is 6.28 s. The brief's speed target is 300 ms warm, which only the narrow shapes meet. The launch test is an answer inside the 30-second timeout at full data size, and every relevance shape passes it.

Newest first and oldest first, one run each, seconds:

| Newest first | Time | Oldest first | Time |
|---|---|---|---|
| "government" | 0.13 | "covid" | 4.3 |
| "government", 1975 only | 0.15 | "online" | 2.2 |
| "covid" | 0.25 | "cpf" | 4.1 |
| "housing estate" | 2.6 | "digital" | 2.5 |
| "durian" | 0.06 | phrase "national service" | 0.90 |
| "barisan" | 0.42 | "government", Parliament 3 | 1.25 |
| "minister", written answers only | 0.03 | "government", 1975 only | 0.25 |
| "government", one member (twelve Memberships) | 0.93 | one member (twelve Memberships) | 0.85 |
| "federation" | 0.70 | "housing" | 18.7 |
| "colonial" | 0.54 | "government" | 34.7 |
| "unemployment" | 1.23 | | |
| phrase "chief minister" | 0.50 | | |

Residual. Oldest first on one of the ten or so lexemes found in more than 11% of speeches (sir, also, singapor, mr, would, minist, govern, year, time, member, from the production statistics) can pass the 30-second timeout. "government" took 34.7 s, and the API answers such a search with its timed-out message (`503 search.timed_out`). The change picked the shape that fails on the rarer case. The fix for both is the sitting date on the `speech` row and `ix_speech_transcript_tsv_sitting_date_rum`, with the order clauses above. On a clone it took "government" oldest first from 43.5 s to 0.16 s. It shipped to production on 18 October 2026, and there "government" oldest first now takes 0.43 s.

`GET /people/29` is the one endpoint outside speech word search that missed the target on 14 October 2026, at 0.30 to 0.64 s. The statement behind it that takes the time is `speech_counts_by_parliament`, which plans a sequential scan of `report`. Not retimed since the `ANALYZE speech` of 18 October. `EXPLAIN (ANALYZE, BUFFERS)` on production, with the 12 memberships of person 29:

```text
HashAggregate  (cost=18568.61..18568.76 rows=15 width=12) (actual time=248.854..248.866 rows=12 loops=1)
  Group Key: report.parliament_number
  Batches: 1  Memory Usage: 24kB
  Buffers: shared hit=5691 read=4010
  ->  Hash Join  (cost=7025.17..18483.64 rows=16993 width=4) (actual time=223.608..243.978 rows=13345 loops=1)
        Hash Cond: (speech.report_id = report.id)
        Buffers: shared hit=5691 read=4010
        ->  Index Scan using ix_speech_speaker_id on speech  (cost=0.43..11414.29 rows=16993 width=4) (actual time=0.030..12.556 rows=13345 loops=1)
              Index Cond: (speaker_id = ANY ('{30,91,158,229,308,382,462,552,644,743,846,956}'::integer[]))
              Buffers: shared hit=3617
        ->  Hash  (cost=6502.11..6502.11 rows=41811 width=8) (actual time=222.096..222.099 rows=41811 loops=1)
              Buckets: 65536  Batches: 1  Memory Usage: 2146kB
              Buffers: shared hit=2074 read=4010
              ->  Seq Scan on report  (cost=0.00..6502.11 rows=41811 width=8) (actual time=0.113..182.858 rows=41811 loops=1)
                    Buffers: shared hit=2074 read=4010
Planning:
  Buffers: shared hit=17
Planning Time: 1.359 ms
Execution Time: 249.034 ms
```

The planner expected 16,993 speeches for these memberships (13,345 real), so it joined to `report` with a hash join over a full sequential scan (183 ms, 4,010 pages read from disk) instead of 13,345 primary-key lookups. The speech side takes 12.6 ms. The other statements of the endpoint take under 30 ms each. On 21 October 2026 the statement was split in two, one counting the member's speeches per report and one reading those reports' Parliament numbers by primary key, so the sequential scan of `report` is gone; the plan above stays as the record of the old statement.

## Match counts

Every search page also carries `total_count` and `is_total_capped`. The count is its own statement per table, built from the same filter helpers as the page query, in the shape `SELECT count(*) FROM (SELECT id ... LIMIT 1001) AS capped`. `total_count` is the number of matches up to 1,000 and `is_total_capped` is true when there are more. An exact `count(*)` was measured first. `EXPLAIN (ANALYZE, BUFFERS)`, warm, best of three, read-only, on production on 14 October 2026, before the stored column (speeches joined to `report`, as the page query is):

| Count | Matches | Exact | Capped at 1,000 | Capped at 10,000 |
|---|---|---|---|---|
| speeches, "government" | 137,785 | over 30 s (statement timeout) | 3.0 to 6.5 s | 7.3 to 10.5 s |
| speeches, "water agreement" | 438 | 14 ms | | |
| speeches, "housing estate" | 4,822 | 241 ms | | |
| speeches, "government" and person 29 | | 1.3 s | 0.65 to 2.4 s | 6.7 s |
| speeches, person 29 | 13,135 | 47 ms | 4 to 22 ms | 245 ms |
| speeches, Parliament 9 | | 249 ms | 1 to 6 ms | 75 ms |
| speeches, `oral-answer` | | 2.15 s | 11 to 22 ms | 189 ms |
| reports, "government" | 1,024 | 30 ms | 3 to 15 ms | 28 ms |
| reports, Parliament 13 | | 11 ms | | |

Exact counts fail: "government" times out, and `oral-answer` alone takes 2.2 s. A cap of 1,000 keeps every search without words under 25 ms, against up to 245 ms at 10,000. With the expression index, no cap met 300 ms for a broad word, because `to_tsvector` was recomputed for every row the filter tested: "government" cost 0.95 s at a cap of 100, 3 to 6 s at 1,000 and 7 to 10 s at 10,000. The API uses 1,000, the cap that adds least to a broad word search while still giving an exact figure for every narrow one.

The stored column fixed the broad word cost, not a smaller cap. On 18 October 2026, with `transcript_tsv` and the rum index, the count capped at 1,001 took 0.23 to 1.47 s in every shape tested on production, "government" included.

On 21 October 2026 the search engine's connection options gained `-c synchronize_seqscans=off`. A broad word's capped count plans a sequential scan of `speech` that stops at the 1,001st match. Postgres synchronises sequential scans of a table larger than a quarter of `shared_buffers`, so with the default setting each scan started where the last cut scan stopped, and every run read pages no earlier run had cached. With the setting off, the scan always starts at block 0 and a repeat finds the same pages cached. `pg_settings` lists it with context `user`, so the read-only role can set it. A capped count is the lesser of its matches and 1,001 wherever the scan starts, so no count changes: the capped count of 335 inputs (44 broad words under no filter, a Parliament and a year, the 8 words under 23 filter sets, and 19 per-report cases) was identical before and after. The setting reaches only sequential scans. A bitmap or index plan is unchanged.

`EXPLAIN (ANALYZE, BUFFERS)` of the "government" count on the scratch copy, three runs each, before the join to `report` went (see "Ranking cost"): with the default setting `Rows Removed by Filter` was 7,396, 7,518 and 9,889 and the runs took 262, 261 and 347 ms. With it off it was 10,291 every time and the runs took 83, 11 and 14 ms. Interleaved against the old options on the scratch copy under load, 8 rounds, medians: "government" 963 to 9.8 ms, "housing" 311 to 16 ms, "year" 154 to 4.7 ms. Over the 44 words found in more than 5.6% of speeches, 3 rounds each, the median fell from 243 to 12 ms and the 90th percentile from 558 to 43 ms, and no word got slower. The plan below is the third run with the setting off and without the join to `report`, scratch copy, not yet captured on production.

The fixed start costs a count that filters to a part of the table the start does not favour. `speech` is not in date order (the sitting date has a correlation of 0.05 with block position), and Parliament 14 holds 4% of the first 10,000 blocks against 20% of the table. A Parliament 14 count that still scans sequentially moved both ways, medians over 3 rounds against a start moved by an unrelated count first: "sir" 1,534 to 755 ms, "mr" 984 to 594, "one" 501 to 474, "singapor" 86 to 111, "minist" 81 to 131, "also" 101 to 185, "government" 199 to 406. Since 21 October 2026 the count also carries the Parliament's date range, which takes these shapes off the sequential scan (below).

```sql
-- speech_count (GET /search/speeches?q=government)
SELECT count(*) AS count_1 FROM (SELECT speech.id AS id FROM speech WHERE speech.report_id IS NOT NULL AND (speech.transcript_tsv @@ websearch_to_tsquery('english', 'government')) LIMIT 1001) AS anon_1;
```

```text
-- speech_count (GET /search/speeches?q=government)
Aggregate  (cost=867.65..867.66 rows=1 width=8) (actual time=3.044..3.045 rows=1 loops=1)
  Buffers: shared hit=671 read=641
  ->  Limit  (cost=0.00..855.14 rows=1001 width=4) (actual time=0.021..2.992 rows=1001 loops=1)
        Buffers: shared hit=671 read=641
        ->  Seq Scan on speech  (cost=0.00..118551.32 rows=138773 width=4) (actual time=0.021..2.939 rows=1001 loops=1)
              Filter: ((report_id IS NOT NULL) AND (transcript_tsv @@ '''govern'''::tsquery))
              Rows Removed by Filter: 10291
              Buffers: shared hit=671 read=641
Planning:
  Buffers: shared hit=3
Planning Time: 0.085 ms
Execution Time: 3.053 ms
```

On 21 October 2026 the speech match count began to add the Parliament's date range when a Parliament is set, as the date-ordered page query already did: `speech.sitting_date` between the Parliament's first and last report date, each a one-row scalar subquery on `ix_report_sitting_date_parliament_number` (64 and 3 buffers for Parliament 14). The exact `report.parliament_number` filter stays. Before, a Parliament count read every match of the word from the GIN index and joined each to `report` until 1,001 were in the Parliament. Now `ix_speech_transcript_tsv_sitting_date_rum` returns only the matches inside the span. The range cannot drop a speech of the Parliament: `speech.sitting_date` equals its report's date on all 1,051,922 scratch rows, and every Parliament's speeches lie between its own first and last report date. No count changed. 638 inputs were identical before and after: Parliaments 0 to 15 and 99, each against the 8 matrix words, four words with excluded report ids, "housing" and "sir" under 11 other filters, and per-report cases. 335 of the counts were zero, 149 between 1 and 1,000 and 154 capped.

Interleaved on the scratch copy, 8 rounds, medians, with buffers from `EXPLAIN (ANALYZE, BUFFERS)`:

| Count | Before | After | Buffers before | Buffers after |
|---|---|---|---|---|
| "housing", Parliament 14 | 25 ms | 11 ms | 28,798 | 3,912 |
| "government", Parliament 9 | 20 ms | 11 ms | 13,617 | 1,832 |
| "minister", Parliament 1 | 54 ms | 12 ms | 70,929 | 1,180 |
| "sir", Parliament 14 | 86 ms | 13 ms | 68,809 | 2,469 |
| "government", Parliament 14 | 44 ms | 12 ms | 33,121 | 2,281 |
| "government", Parliament 3 | 15 ms | 11 ms | 18,142 | 1,475 |
| "housing", Parliament 0 | 17 ms | 10 ms | 16,007 | 4,058 |
| "covid", Parliament 14 | 3.0 ms | 6.4 ms | 2,199 | 3,678 |

A narrow word is the one regression: "covid" has few matches, so its GIN bitmap was already small and the ranged rum scan reads more. The seven Parliament 14 counts that scanned `speech` sequentially ("sir", "mr", "one", "singapor", "minist", "also", "government") took 22 to 51 ms each with the range, against 111 to 755 ms without it. In the harness a "sir" search in Parliament 14 took 264 ms warm before and 142 after, and "housing" in Parliament 14 with written answers 210 before and 85 after. None of these timings has a date filter of its own.

The plan below is the count for "housing" in Parliament 14 on the scratch copy, third run, not yet captured on production. Before, the plan was a Bitmap Heap Scan of `speech` over the 67,018 GIN matches, joined to `report` until 1,001 rows were in Parliament 14: 28,798 buffers, 24 ms.

```sql
-- speech_count, Parliament filter (GET /search/speeches?q=housing&parliament_number=14)
SELECT count(*) AS count_1 FROM (SELECT speech.id AS id FROM speech JOIN report ON report.id = speech.report_id WHERE (speech.transcript_tsv @@ websearch_to_tsquery('english', 'housing')) AND report.parliament_number = 14 AND speech.sitting_date >= (SELECT min(report_1.sitting_date) AS min_1 FROM report AS report_1 WHERE report_1.parliament_number = 14) AND speech.sitting_date <= (SELECT max(report_1.sitting_date) AS max_1 FROM report AS report_1 WHERE report_1.parliament_number = 14) LIMIT 1001) AS anon_1;
```

```text
-- speech_count, Parliament filter (GET /search/speeches?q=housing&parliament_number=14)
Aggregate  (cost=3702.33..3702.34 rows=1 width=8) (actual time=11.005..11.007 rows=1 loops=1)
  Buffers: shared hit=3912, temp read=282 written=282
  ->  Limit  (cost=65.16..3701.14 rows=95 width=4) (actual time=9.034..10.946 rows=1001 loops=1)
        Buffers: shared hit=3912, temp read=282 written=282
        InitPlan 2
          ->  Result  (cost=1.21..1.22 rows=1 width=8) (actual time=0.160..0.161 rows=1 loops=1)
                Buffers: shared hit=64
                InitPlan 1
                  ->  Limit  (cost=0.29..1.21 rows=1 width=8) (actual time=0.159..0.159 rows=1 loops=1)
                        Buffers: shared hit=64
                        ->  Index Only Scan using ix_report_sitting_date_parliament_number on report report_1  (cost=0.29..10416.33 rows=11284 width=8) (actual time=0.159..0.159 rows=1 loops=1)
                              Index Cond: (parliament_number = 14)
                              Heap Fetches: 1
                              Buffers: shared hit=64
        InitPlan 4
          ->  Result  (cost=1.21..1.22 rows=1 width=8) (actual time=0.005..0.006 rows=1 loops=1)
                Buffers: shared hit=3
                InitPlan 3
                  ->  Limit  (cost=0.29..1.21 rows=1 width=8) (actual time=0.005..0.005 rows=1 loops=1)
                        Buffers: shared hit=3
                        ->  Index Only Scan Backward using ix_report_sitting_date_parliament_number on report report_1_1  (cost=0.29..10416.33 rows=11284 width=8) (actual time=0.005..0.005 rows=1 loops=1)
                              Index Cond: (parliament_number = 14)
                              Heap Fetches: 0
                              Buffers: shared hit=3
        ->  Nested Loop  (cost=62.71..3698.69 rows=95 width=4) (actual time=9.033..10.884 rows=1001 loops=1)
              Buffers: shared hit=3912, temp read=282 written=282
              ->  Index Scan using ix_speech_transcript_tsv_sitting_date_rum on speech  (cost=62.42..1477.88 rows=351 width=4) (actual time=9.026..9.902 rows=1001 loops=1)
                    Index Cond: ((transcript_tsv @@ '''hous'''::tsquery) AND (sitting_date >= (InitPlan 2).col1) AND (sitting_date <= (InitPlan 4).col1))
                    Buffers: shared hit=909, temp read=282 written=282
              ->  Index Scan using report_pkey on report  (cost=0.29..6.33 rows=1 width=4) (actual time=0.001..0.001 rows=1 loops=1001)
                    Index Cond: (id = speech.report_id)
                    Filter: (parliament_number = 14)
                    Buffers: shared hit=3003
Planning:
  Buffers: shared hit=19
Planning Time: 0.264 ms
Execution Time: 11.299 ms
```

Date ranges. A date range filters `speech.sitting_date` in the page query and in the count. The API sent the bounds as `date` values, so the statement compared a timestamp column with `$2::DATE`, the rum index could not take the dates, and the planner read every match of the word from `ix_speech_transcript_tsv` and filtered them in the heap (see `ix_speech_transcript_tsv_sitting_date_rum`). On 21 October 2026 the bounds became midnight timestamps. Every `speech.sitting_date` is a midnight, so no result changed. 3,760 inputs were identical before and after, 2,157 of them with a date range: 1,236 pages, 638 and 335 counts, and 1,551 further date-range inputs (16 ranges from a single day to the whole record, four filter sets, six words; capped counts, three sorts, pages 1 and 2, per-report counts).

Interleaved on the scratch copy, 5 rounds, medians, page and capped count measured separately, buffers from `EXPLAIN (ANALYZE, BUFFERS)` (the last row has no dates and is the noise check: the same SQL took 41.3 and 31.4 ms, so a page difference under about 10 ms means nothing):

| Search | Page before | Page after | Count before | Count after |
|---|---|---|---|---|
| "housing", 2020 | 56 ms, 45,186 buffers | 7 ms, 2,056 | 42 ms, 36,873 | 5 ms, 1,314 |
| "housing", 2020, newest first | 30 ms, 8,047 | 11 ms, 203 | 46 ms, 36,873 | 5 ms, 1,314 |
| "housing", 2020, oldest first | 89 ms, 60,434 | 10 ms, 254 | 43 ms, 36,873 | 6 ms, 1,314 |
| "government", 2020 | 1,309 ms, 67,498 | 24 ms, 3,949 | 296 ms, 19,367 | 9 ms, 1,070 |
| "sir", 1975 | 216 ms, 66,065 | 23 ms, 1,515 | 210 ms, 65,874 | 12 ms, 997 |
| "housing", 1990 to 1995 | 63 ms, 51,995 | 11 ms, 5,859 | 26 ms, 22,743 | 6 ms, 1,918 |
| "housing", January 2020 | 50 ms, 42,096 | 6 ms, 344 | 47 ms, 42,093 | 5 ms, 341 |
| "housing", 4 October 2021 | 50 ms, 42,144 | 5 ms, 403 | 44 ms, 42,141 | 5 ms, 400 |
| "housing", 2020, written answers | 78 ms, 49,172 | 21 ms, 8,452 | 77 ms, 46,091 | 16 ms, 5,369 |
| "housing", 2020, person 170 | 8 ms, 609 | 5 ms, 268 | 6 ms, 609 | 4 ms, 268 |
| "housing", no dates | 41 ms, 279 | 31 ms, 279 | 9 ms, 3,962 | 9 ms, 3,962 |

Through the API with the response cache cleared, warm medians of two passes of five: "housing" in 2020 113 to 23 ms, newest first 92 to 34, oldest first 150 to 26, "government" in 2020 331 to 49, "sir" in 1975 272 to 54; the count inside the first fell from 34 to 4.5 ms. The first request after a start went from 510 to 128 ms for "housing" in 2020 and from 1,108 to 106 ms for "government". These are warm local timings. Whether this caused the production timeout on a year range is not confirmed; that waits for a deploy and a run of these statements on production.

The count for "housing" in 2020, scratch copy, third run, not yet captured on production. The statement as the API sends it (the dates bound `$2::DATE` and `$3::DATE`, the 1001 as a parameter), then the plan before the change:

```sql
-- speech_count, date range (GET /search/speeches?q=housing&date_from=2020-01-01&date_to=2020-12-31), before
SELECT count(*) AS count_1 FROM (SELECT speech.id AS id FROM speech JOIN report ON report.id = speech.report_id WHERE (speech.transcript_tsv @@ websearch_to_tsquery('english', $1::VARCHAR)) AND speech.sitting_date >= $2::DATE AND speech.sitting_date < $3::DATE LIMIT $4::INTEGER) AS anon_1;
```

```text
Aggregate  (cost=44260.43..44260.44 rows=1 width=8) (actual time=42.436..42.437 rows=1 loops=1)
  Buffers: shared hit=36873
  ->  Limit  (cost=471.72..44247.92 rows=1001 width=4) (actual time=14.259..42.392 rows=1001 loops=1)
        Buffers: shared hit=36873
        ->  Nested Loop  (cost=471.72..105298.44 rows=2397 width=4) (actual time=14.258..42.335 rows=1001 loops=1)
              Buffers: shared hit=36873
              ->  Bitmap Heap Scan on speech  (cost=471.43..100633.37 rows=2397 width=4) (actual time=14.242..41.655 rows=1001 loops=1)
                    Recheck Cond: (transcript_tsv @@ '''hous'''::tsquery)
                    Filter: ((sitting_date >= '2020-01-01'::date) AND (sitting_date < '2021-01-01'::date))
                    Rows Removed by Filter: 53531
                    Heap Blocks: exact=34542
                    Buffers: shared hit=34562
                    ->  Bitmap Index Scan on ix_speech_transcript_tsv  (cost=0.00..470.83 rows=70124 width=0) (actual time=5.633..5.634 rows=67018 loops=1)
                          Index Cond: (transcript_tsv @@ '''hous'''::tsquery)
                          Buffers: shared hit=20
              ->  Index Only Scan using report_pkey on report  (cost=0.29..1.95 rows=1 width=4) (actual time=0.001..0.001 rows=1 loops=1001)
                    Index Cond: (id = speech.report_id)
                    Heap Fetches: 308
                    Buffers: shared hit=2311
Planning:
  Buffers: shared hit=19
Planning Time: 0.210 ms
Execution Time: 42.456 ms
```

After the change the bounds are `$2::TIMESTAMP WITHOUT TIME ZONE` and `$3::TIMESTAMP WITHOUT TIME ZONE`. With the values written in, and without the join to `report`, which went later the same day (see "Ranking cost"):

```sql
-- speech_count, date range, after
SELECT count(*) AS count_1 FROM (SELECT speech.id AS id FROM speech WHERE speech.report_id IS NOT NULL AND (speech.transcript_tsv @@ websearch_to_tsquery('english', 'housing')) AND speech.sitting_date >= '2020-01-01 00:00:00' AND speech.sitting_date < '2021-01-01 00:00:00' LIMIT 1001) AS anon_1;
```

```text
Aggregate  (cost=3638.89..3638.90 rows=1 width=8) (actual time=3.884..3.885 rows=1 loops=1)
  Buffers: shared hit=889
  ->  Limit  (cost=93.83..3626.38 rows=1001 width=4) (actual time=3.362..3.848 rows=1001 loops=1)
        Buffers: shared hit=889
        ->  Bitmap Heap Scan on speech  (cost=93.83..8552.89 rows=2397 width=4) (actual time=3.361..3.796 rows=1001 loops=1)
              Recheck Cond: ((transcript_tsv @@ '''hous'''::tsquery) AND (sitting_date >= '2020-01-01 00:00:00'::timestamp without time zone) AND (sitting_date < '2021-01-01 00:00:00'::timestamp without time zone))
              Filter: (report_id IS NOT NULL)
              Heap Blocks: exact=754
              Buffers: shared hit=889
              ->  Bitmap Index Scan on ix_speech_transcript_tsv_sitting_date_rum  (cost=0.00..93.23 rows=2397 width=0) (actual time=3.285..3.285 rows=1395 loops=1)
                    Index Cond: ((transcript_tsv @@ '''hous'''::tsquery) AND (sitting_date >= '2020-01-01 00:00:00'::timestamp without time zone) AND (sitting_date < '2021-01-01 00:00:00'::timestamp without time zone))
                    Buffers: shared hit=96
Planning:
  Buffers: shared hit=3
Planning Time: 0.108 ms
Execution Time: 3.898 ms
```

## Queries the GIN index cannot serve

A negation-only query, such as `-coe`, makes `websearch_to_tsquery` produce a query whose `querytree` is `T` (match everything). A GIN index cannot answer that, so the planner falls back to a sequential scan of `speech` or `report`. No index fixes this, and the API does not work around it (ADR 0003). The empty state tells the reader that common words are ignored.

## Deliberately not indexed

- `sitting` has 1,719 rows. A sequential scan is cheap, and `sitting_pkey` already serves the joins.
- `report.report_id` is already unique-indexed.
- `speaker.person_id` is already indexed.
- `speaker` for `GET /people` has 1,434 rows, so the filter by parliament and `ILIKE` on name scans the table at negligible cost. A leading-wildcard `ILIKE` could not use a B-tree anyway.
- `attendance.location_name` for the `constituency` filter of `GET /people`, which keeps the Memberships whose id is in `SELECT speaker_id FROM attendance WHERE location_name ILIKE '%x%'`. `attendance` has about 140,000 rows, and a leading-wildcard `ILIKE` could not use a B-tree. Not timed.
- `report.parliament_number` on its own, for `GET /sittings`. The service runs three group-by statements of the shape below (volume, sitting number and report count per date), each a scan of `report` filtered by Parliament. `ix_report_sitting_date_parliament_number` serves them as an index-only scan, and no separate index on `parliament_number` is listed.

```sql
-- sittings_by_parliament (GET /sittings)
SELECT report.sitting_date, count(*) AS count_1  FROM report  WHERE report.parliament_number = 8 GROUP BY report.sitting_date ORDER BY report.sitting_date;
```

```text
-- sittings_by_parliament (GET /sittings)
GroupAggregate  (cost=0.29..400.29 rows=1182 width=16)
  Group Key: sitting_date
  ->  Index Only Scan using ix_report_sitting_date_parliament_number on report  (cost=0.29..378.60 rows=1973 width=8)
        Index Cond: (parliament_number = 8)
```

The `memberships_filtered` statement and its plan:

```sql
-- memberships_filtered (GET /people)
SELECT speaker.id, speaker.name, speaker.party, speaker.parliament_number, speaker.is_legislative_assembly, speaker.is_member, speaker.person_id  FROM speaker  WHERE speaker.parliament_number = 9 AND speaker.name ILIKE '%%tan%%' ESCAPE '\';
```

```text
-- memberships_filtered (GET /people)
Seq Scan on speaker  (cost=0.00..51.51 rows=7 width=51)
  Filter: (((name)::text ~~* '%%tan%%'::text) AND (parliament_number = 9))
```

## Indexes of report_picture

```sql
CREATE INDEX ix_report_picture_report_id ON report_picture (report_id);
CREATE INDEX ix_report_picture_sha256 ON report_picture (sha256);
```

Scraper migration `79cd2ef32c09` creates both. Neither has been timed here, and the table holds 974 rows (21 November 2026), so a scan would cost little either way.

- `ix_report_picture_report_id` serves the report read of `GET /reports/{report_slug}`, which filters `report_picture` by `report_id` and sorts on `picture_index`.
- `ix_report_picture_sha256` serves the bytes route `GET /reports/{report_slug}/pictures/{sha256}`, which filters by `report_id` and `sha256`. The planner can use either index for that filter and check the other column on the few rows that match.

## Indexes of the report search views

```sql
CREATE UNIQUE INDEX ix_report_search_report_id ON report_search (report_id);
CREATE INDEX ix_report_search_search_tsv ON report_search USING gin (search_tsv);
CREATE UNIQUE INDEX ix_report_search_word_lexeme ON report_search_word (lexeme);
```

Scraper migration `d4a91c7e5b28` creates all three with the views.

- `ix_report_search_search_tsv` serves the "most of the words" filter of `GET /search/report-matches`, written as an OR of word combinations so the index can answer it.
- `ix_report_search_report_id` joins a report to its row and lets the nightly refresh run `REFRESH MATERIALIZED VIEW CONCURRENTLY`, which needs a unique index.
- `ix_report_search_word_lexeme` serves the ranking's lookup of how many reports hold each typed word, and the concurrent refresh of that view.
