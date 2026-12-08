# Restoring the database

How to copy the production database into another Postgres server and check that the site runs on the copy. This is the path if the DigitalOcean account or the provider is lost.

## Weekly backups

The private repo `openhansard/hansard-backups` holds a weekly dump of production. A GitHub Actions workflow there takes it on a cron of Sunday 00:17 Singapore time, which GitHub starts hours late (the first scheduled run started at 06:43), and attaches it to a release named `production-YYYY-MM-DD`, then keeps the 4 newest releases and the first of each of the last 12 months. Download one with `gh release download production-YYYY-MM-DD -R openhansard/hansard-backups` and restore it as below. A dump over 2 GB comes in parts, which `cat` joins. After each backup, that repo's Restore check workflow restores the dump on a GitHub runner and attaches every table's row count to the release.

The workflow logs in as `hansard_backup`, because `hansard_readonly` cannot read the sequences. The role was made on 3 December 2026 with this SQL, run as the owner:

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

The last two lines let it read the tables and sequences that the owner creates later, so a new scraper table needs no grant. Its password is in the backups repo's Actions secrets and in the desktop's env file. Change it in both.

The dump holds an ACCESS SHARE lock on every table while it runs. Only DDL waits for it (a migration, TRUNCATE or VACUUM FULL), so before a migration on a Sunday or Monday, check the backups repo's Actions tab for a backup in progress.

## Take a dump

- Use pg_dump 17.12 or later. Production runs PostgreSQL 17.12, and an older pg_dump refuses a newer server. The `postgres:17` image has it.
- Log in as the database owner. `hansard_readonly` cannot dump every sequence: it stops on `act_id_seq`.
- Pass the login as environment variables (`PGHOST`, `PGUSER`, `PGPASSWORD` and the rest, given to `docker run -e` by name only). A password in a command line shows in `ps`.
- Write the file through a mounted folder with `-f`, not through `docker run`'s standard output. On 3 December 2026 a dump through standard output stalled at 185 MB, with the server waiting to send.
- pg_dump holds an ACCESS SHARE lock on every table until it ends, so a migration, TRUNCATE or VACUUM FULL waits behind it. Ordinary writes don't. Check that no migration is due first.

```bash
docker run --rm --network host --user "$(id -u):$(id -g)" -v "$BACKUP_DIR":/out \
  -e PGHOST -e PGPORT -e PGUSER -e PGPASSWORD -e PGDATABASE -e PGSSLMODE \
  postgres:17 pg_dump -Fc -f /out/production-YYYY-MM-DD.dump
```

## Restore it

The target needs PostgreSQL 17.12 or later with the `postgresql-17-rum` package, as the `schema-drift` job in `.github/workflows/ci.yml` installs it. Create an empty database, then:

```bash
pg_restore -d <database> --no-owner --no-privileges -j 2 production-YYYY-MM-DD.dump
```

Use PostgreSQL 17.12 or later for both pg_dump and the target, as the weekly Restore check does. With those, the release of 6 December 2026 restored with no errors. The 3 December drill restored into 17.11 and stopped on `minutes_run`, whose columns carry a `pg_attver` option that the older server did not know.

## Check the copy

1. Count tables, indexes and constraints in the `public` schema on both sides. They must match.
2. Count `report`, `speech` and `person`. They must equal the figures `/api/coverage` gives.
3. Run the API against the copy with a login that can only read (`DATABASE_URL=... uv run fastapi run main.py --port 8011` from `api/`), then compare its answers with the live site's: `/coverage`, `/parliaments`, `/people`, `/search/speeches?q=hawker+rent`, `/acts`, `/offices/ministries`, `/divisions?parliament_number=14` and one report.

## Drills

| Date | Dump | Restore | Result |
| --- | --- | --- | --- |
| 3 December 2026 | 1.3 GB in 40 minutes, from a 4.3 GB database | 167 seconds with `-j 2` on the desktop, then `minutes_run` by hand | 52 tables, 162 indexes and 156 constraints, as production. 46,963 reports, 1,119,813 paragraphs and 573 people. Every answer above matched the live site except `/people`, where person 552's two Parliament 0 memberships came back in the other order. The API orders memberships by Parliament alone, so a tie follows the rows' physical order. |
| 8 December 2026 | `production-2026-12-06`, 1.3 GB | 297 seconds with `-j 2` on a GitHub runner, PostgreSQL 17.12, by the Restore check workflow | 55 tables with no errors. 46,963 reports, 1,119,813 paragraphs and 574 people. |
