# Moving the site to a new host

Use these steps if you lose the DigitalOcean account or want to move the site. You need access to the `openhansard` GitHub organisation, including its Actions secrets and the private `hansard-backups` releases, the `openhansard.sg` zone in Cloudflare, and the private note with the takedown list.

I haven't rehearsed the whole move. A GitHub runner has restored the database weekly since 8 December 2026. On 3 December 2026 I ran the API against a restored copy and [compared its answers with the live site's](restore.md#drills).

1. **Get the latest copy of the database.**

   If the old host still runs, stop `refresh` and `recheck` and let any run in progress finish. Pause the two home runs in step 8 too. [Take a dump](restore.md#take-a-dump) so you have everything written up to the move.

   If the database is gone, use the newest [weekly backup](restore.md#restore-from-a-weekly-backup).

2. **Restore the database.**

   Prepare PostgreSQL 17.12 or later with `rum` 1.3. DigitalOcean's Postgres 17 offers it. On Debian, install `postgresql-17-rum` first.

   [Restore the dump](restore.md#restore-from-a-weekly-backup), then run `ANALYZE;` as the owner on the whole database. `pg_restore` 17 brings over no planner statistics and word searches are very slow without them.

3. **Make the database roles again.**

   The restore leaves out grants. Give each login a new password.

   - For `hansard_api`, follow [The API's read-only database role](api-database-role.md), including the additional table grants and the checks. Leave the deploy until step 6.
   - For `hansard_refresh` and `hansard_apply`, follow [Write role SQL](https://github.com/openhansard/hansard-scraper/blob/master/docs/refresh.md#write-role-sql) and [Supervised writes from a GitHub Actions workflow](https://github.com/openhansard/hansard-scraper/blob/master/docs/refresh.md#supervised-writes-from-a-github-actions-workflow).
   - The supervised workflow uses `hansard_readonly` for its dry run. Give it `SELECT` on all tables and set `default_transaction_read_only` to `on`. Set default privileges so it can also read tables the owner creates later, as for `hansard_backup` in [Weekly backups and backup role](restore.md#weekly-backups-and-backup-role).
   - For `hansard_backup`, follow [Weekly backups and backup role](restore.md#weekly-backups-and-backup-role). Change its password in the desktop's env file too.

   [Check the copy](restore.md#check-the-copy). If the old site is gone, compare table counts with the row counts attached to the backup release.

4. **Change the GitHub Actions secrets.**

   Open Settings, Secrets and variables, Actions in each repo. GitHub won't show you a secret's value again. Get each replacement from its source.

   - In `openhansard/hansard`, change `DATABASE_URL` (`hansard_api`) and `SCRAPER_DATABASE_URL` (`hansard_refresh`). If you changed DigitalOcean accounts, replace `DIGITALOCEAN_ACCESS_TOKEN` too.
   - In `openhansard/hansard-scraper`, change `HANSARD_READONLY_DATABASE_URL` and, in the `production` environment, `HANSARD_APPLY_DATABASE_URL`.
   - In `openhansard/hansard-backups`, change `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD` and `PGDATABASE` for `hansard_backup`.

   The basic auth, GoatCounter, Telegram and healthchecks.io secrets can stay as they are.

5. **Check the takedown list before the first deploy.**

   `TAKEDOWN_REPORT_SLUGS` stays in `openhansard/hansard`. If you're unsure the secret holds the full list, [replace it from the private note](takedown.md#taking-a-report-down) before deploying. An empty or incomplete list puts any reports it leaves out back online on the next deploy.

6. **Deploy and check the new host.**

   Give the new DigitalOcean account access to `openhansard/hansard` and `openhansard/hansard-scraper` through its GitHub app. In `hansard`, open Actions, then the latest CI run for a push to `master`, and choose Re-run all jobs. The deploy action creates the app from [`.do/app.yaml`](../.do/app.yaml) if it doesn't exist. If DigitalOcean refuses `openhansard.sg` or `hansard.fancybinary.sg` because the old app still holds it, remove that domain from the old app first, which takes the old site offline at that address.

   On another host, replace the `deploy` job in [ci.yml](../.github/workflows/ci.yml). Run the root `Dockerfile` as one container on port 8080 with the `web` variables from the app spec. Build the scraper's `Dockerfile` and schedule both commands daily with their respective variables. Run `sh recheck.sh` at 18:30 UTC, allowing 30 minutes, and `sh refresh.sh` at 20:00 UTC, allowing 90 minutes.

   Check the new app at its own `ondigitalocean.app` address or the equivalent on the new host. `/api/health` must answer 200, a report must open and a search must return results.

   The deploy smoke test and `live-site` both use `https://openhansard.sg`. Until DNS changes, they test the old host or fail if it's gone.

7. **Move the website address.**

   In Cloudflare, change only the `openhansard.sg` apex record to the value in the new app's domain settings. Keep it DNS only. Leave the MX and SPF records for `contact@openhansard.sg` alone.

   The domain is registered through Vooju Pte Ltd and expires on 26 October 2027. The old address `hansard.fancybinary.sg` redirects here. It's in another zone and can move later.

8. **Point the home runs at the new database.**

   Change the database addresses in `~/.config/hansard/.env` on the home machine and resume the [daily minutes run](https://github.com/openhansard/hansard-scraper/blob/master/docs/refresh.md#the-home-minutes-run) and [Monday Select Committee run](https://github.com/openhansard/hansard-scraper/blob/master/docs/refresh.md#the-home-select-committee-run). Parliament's bot filter blocks DigitalOcean addresses for those pages. If it blocks the daily `refresh` on the new host too, the same file explains how to run it from home.

9. **Check the first refresh and backup.**

   Run `refresh` once. Check the footer's "Includes sittings up to" date on `openhansard.sg` and that the refresh check is up on healthchecks.io.

   Run `Weekly database backup` by hand in `openhansard/hansard-backups`. Check that `Restore check` passes. Add a row to the [drill log](restore.md#drills) with the date, the dump you used and how the move went.
