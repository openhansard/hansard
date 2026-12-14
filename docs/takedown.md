# Public mode and takedowns

## Taking a report down

The takedown list lives in the `TAKEDOWN_REPORT_SLUGS` GitHub secret, never in the public repo. Each deploy copies it into the `web` component's encrypted environment variable as comma-separated slugs, such as `written-answer-11589,oral-answer-2041` (spaces around commas don't matter). Every step works in a mobile browser. If the report has pictures, note one picture's `sha256` from `GET /api/reports/{slug}` before deploying, because that endpoint answers 410 afterwards.

1. Copy the report's slug. It is the part of the address after `/reports/` and before any `?`. A slug copied from the address bar with `%23` works as it is.
2. Sign in at github.com and open `openhansard/hansard`, then Settings, then Secrets and variables, then Actions.
3. Tap the pencil beside `TAKEDOWN_REPORT_SLUGS`.
4. Replace the value with every slug already hidden plus the new one, separated by commas. Secrets can't be read back, so copy the list from the private note in step 7. Tap Update secret.
5. Open the Actions tab, then the latest CI run on `master`, and tap Re-run all jobs. Checks and deploy take about 4 minutes. Wait until `deploy` shows a green tick.
6. Check that each address answers 410 (GET HTTP status):
   - `curl -s -o /dev/null -w '%{http_code}\n' https://{domain}/reports/{slug}`
   - `curl -s -o /dev/null -w '%{http_code}\n' https://{domain}/api/reports/{slug}`
   - `curl -s -o /dev/null -w '%{http_code}\n' https://{domain}/api/reports/{slug}/pictures/{sha256}`, for the picture noted before the deploy (skip if the report has none).

   On a phone, open the addresses instead. The page says "Report removed" and the API shows `report.taken_down`. While public mode is off, pass `-u` with the basic-auth credentials or `curl` prints `401`. This check is the only way to catch a typo in a slug.
7. Add the slug, who asked, and when to a private note outside the repo. That note is the only readable copy of the list; the repo must not record a takedown.

To bring a report back, save `TAKEDOWN_REPORT_SLUGS` from the private note without its slug and re-run CI.

### If the deploy fails

- **Bad slug.** An entry containing `/`, `?`, or a space stops the site starting and fails the deploy, logging the entry's number. App Platform rolls back to the last working deploy. Fix the secret and re-run.
- **Build failure.** Check the `refresh` and `recheck` images in the deploy log. A hansard deploy builds both from `hansard-scraper` master, so a scraper that fails to import blocks every hansard deploy and leaves the old version live.
- **Dashboard edits.** Change the list only in the GitHub secret. A value saved in the DigitalOcean dashboard lasts only until the next push to `master` overwrites it and exposes hidden reports again.

### What a takedown hides and caches

A taken-down report answers 410 on its page, on every paragraph embed (`/embed/reports/{slug}`, showing "Report removed" with no text or link), and in the API (including its attached-files endpoint and any division tied to it), and carries no preview tags. It drops out of search results, its sitting's report list, each person's report list and report count, the divisions list, and its sitting's attached-files list (along with any attached file only that report pointed to). Bill and Act endpoints drop it from a Bill's reports, stage lines, and member counts, and move a Bill's key slug to the next visible report. Counts on `/about/coverage` still include it, and the stored rows do not change.

A deploy restarts the process and empties in-memory caches of preview tags and API responses. Browsers and proxies can still keep cached pages for as long as `Cache-Control` allows.

A taken-down report also leaves each person's feed (`/people/{id}/feed.xml`) and each ministry's feed (`/ministries/{slug}/feed.xml`), and its title and count leave the sittings feed (`/sittings/feed.xml`). A reader app or service that fetched a feed before the deploy can keep the report's title, and in a person's or ministry's feed its subtitle and link, which then opens "Report removed". No feed holds speech text.

`/api/reports/{slug}/pictures/{sha256}` answers 410, but sends `Cache-Control: public, max-age=31536000, immutable`. The edge caches it too (a second request on 21 November 2026 answered `cf-cache-status: HIT`). The apex is DNS only in the Cloudflare zone, so there is nothing to purge there. DigitalOcean says a redeploy clears its edge cache, though nobody has seen that happen yet, so step 6 checks one picture address. A browser that fetched a picture before the takedown keeps its copy for up to a year.

### Policy

I decide what comes down. When Parliament asks for a report to be removed, I take it down within 2 working days without asking for a reason. A request from a Member of Parliament, a political party, an election candidate, or someone acting for them never takes a report down. For other requests, I weigh the harm the report causes someone named in it against its value as part of the public record. When a reader reports text that doesn't match the Official Report or a speech credited to the wrong person, and the fix can't reach production within 2 working days, hide the report through this list until it does, then save the list without its slug.

## Public mode

To go public:

1. In `.do/app.yaml`, change the `PUBLIC_MODE` value from `"false"` to `"true"`.
2. Commit and push to `master`. CI deploys once its checks pass.
3. Check that `curl -I https://{domain}/` answers 200 with no `X-Robots-Tag` header.

To put the site back behind the password, set `BASIC_AUTH_USERNAME` and `BASIC_AUTH_PASSWORD` as GitHub secrets first, then set `PUBLIC_MODE` to `"false"`, commit, and push. Without both secrets, the new deployment fails to start and rolls back.

While `PUBLIC_MODE` is anything other than `true` (in any letter case), every page and API call needs basic auth and every response carries `X-Robots-Tag: noindex`, except `/api/health`. In this mode, the site does not start without `BASIC_AUTH_USERNAME` and `BASIC_AUTH_PASSWORD`. A typo, `1`, or `yes` keeps the password on. `/robots.txt` allows every crawler in both modes. While the password is on, crawlers get 401 and `noindex` everywhere, `/robots.txt` included, so nothing is indexed. A `Disallow` there would block crawlers from seeing the `noindex` header.

## Researchers form

`/researchers` and the link to it on `/about/policies` appear only when `VITE_RESEARCHERS_FORM_URL` (`scope: BUILD_TIME`) in `.do/app.yaml` is set to the form's address, committed, and deployed. While it is unset, `/researchers` redirects visitors to the home page.
