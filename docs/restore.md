# Restoring the database

Copy the production database into another Postgres server and check that the site runs on it. Use this path if the DigitalOcean account or provider is lost.

## Restore from a weekly backup

1. Download a release from the private repo `openhansard/hansard-backups` with `gh release download production-YYYY-MM-DD -R openhansard/hansard-backups`. A dump over 2 GB comes in parts; join them with `cat`.
2. Prepare a target running PostgreSQL 17.12 or later with `postgresql-17-rum` (as the `schema-drift` job in `.github/workflows/ci.yml` installs it), create an empty database, and run:
```bash
pg_restore -d <database> --no-owner --no-privileges -j 2 production-YYYY-MM-DD.dump
```

Both `pg_dump` and the target must be PostgreSQL 17.12 or later, as the weekly Restore check uses. The 6 December 2026 release restored into 17.12 with no errors; the 3 December drill into 17.11 stopped on `minutes_run`, whose columns carry a `pg_attver` option 17.11 did not know.

## Check the copy

1. Count tables, indexes, and constraints in the `public` schema on both sides. They must match.
2. Count `report`, `speech`, and `person`. They must equal the figures `/api/coverage` gives.
3. Run the API against the copy with a read-only login (`DATABASE_URL=... uv run fastapi run main.py --port 8011` from `api/`), then compare its answers with the live site's: `/coverage`, `/parliaments`, `/people`, `/search/speeches?q=hawker+rent`, `/acts`, `/offices/ministries`, `/divisions?parliament_number=14`, and one report.

## Take a dump

When production is reachable and you need a dump newer than Sunday's, run:

```bash
docker run --rm --network host --user "$(id -u):$(id -g)" -v "$BACKUP_DIR":/out \
  -e PGHOST -e PGPORT -e PGUSER -e PGPASSWORD -e PGDATABASE -e PGSSLMODE \
  postgres:17 pg_dump -Fc -f /out/production-YYYY-MM-DD.dump
```

- Use `pg_dump` 17.12 or later (`postgres:17` has it); production runs PostgreSQL 17.12, and an older `pg_dump` refuses a newer server.
- Log in as the database owner; `hansard_readonly` stops on `act_id_seq`.
- Pass credentials through environment variables (`PGHOST`, `PGUSER`, `PGPASSWORD`, and the rest, given to `docker run -e` by name only), so the password never shows in `ps`.
- Write to a mounted folder with `-f`, not `docker run`'s standard output. On 3 December 2026, a stdout dump stalled at 185 MB with the server waiting to send.
- Check that no migration is due first. `pg_dump` holds an ACCESS SHARE lock on every table until it ends, so a migration, TRUNCATE, or VACUUM FULL waits behind it (ordinary writes don't).

## Weekly backups and backup role

A GitHub Actions workflow in `openhansard/hansard-backups` dumps production on a Sunday 00:17 Singapore time cron, though GitHub starts it hours late (the first scheduled run started at 06:43). It attaches the dump to a `production-YYYY-MM-DD` release and keeps the 4 newest releases plus the first of each of the last 12 months. Afterwards, the repo's Restore check workflow restores the dump on a GitHub runner and attaches every table's row count to the release. Because the dump holds an ACCESS SHARE lock, check the backups repo's Actions tab before a Sunday or Monday migration.

The workflow logs in as `hansard_backup`, because `hansard_readonly` cannot read sequences. Created on 3 December 2026 as the owner:

```sql
CREATE ROLE hansard_backup LOGIN CONNECTION LIMIT 2 PASSWORD '<set when made>';
ALTER ROLE hansard_backup SET default_transaction_read_only = on;
GRANT CONNECT ON DATABASE <database> TO hansard_backup;
GRANT USAGE ON SCHEMA public TO hansard_backup;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO hansard_backup;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA public TO hansard_backup;
ALTER DEFAULT PRIVILEGES FOR ROLE <owner> IN SCHEMA public GRANT SELECT ON TABLES TO hansard_backup;
ALTER DEFAULT PRIVILEGES FOR ROLE <owner> IN SCHEMA public GRANT SELECT ON SEQUENCES TO hansard_backup;
```

The last two lines let it read tables and sequences the owner creates later, so new scraper tables need no grant. Its password lives in the backups repo's Actions secrets and in the desktop's env file; change it in both.

## Drills

| Date | Dump | Restore | Result |
| --- | --- | --- | --- |
| 3 December 2026 | 1.3 GB in 40 minutes, from a 4.3 GB database | 167 seconds with `-j 2` on the desktop, then `minutes_run` by hand | 52 tables, 162 indexes, and 156 constraints, as production. 46,963 reports, 1,119,813 paragraphs, and 573 people. Every answer above matched the live site except `/people`, where person 552's two Parliament 0 memberships came back in the other order. The API orders memberships by Parliament alone, so a tie follows the rows' physical order. |
| 8 December 2026 | `production-2026-12-06`, 1.3 GB | 297 seconds with `-j 2` on a GitHub runner, PostgreSQL 17.12, by the Restore check workflow | 55 tables with no errors. 46,963 reports, 1,119,813 paragraphs, and 574 people. |
