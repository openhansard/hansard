# Docs index

I keep the project's background, runbooks, and architecture decisions here. If you are new to Open Hansard, start with the [main README](../README.md). For code work, start with [CLAUDE.md](../CLAUDE.md), then the [website](../app/CLAUDE.md) and [API](../api/CLAUDE.md) guides.

## Files

| File | What it is | Who reads it |
| --- | --- | --- |
| [how-this-was-built.md](how-this-was-built.md) | My account of building with AI tools, the decisions I made, and what the audits and reviews did and did not check. | Visitors and reviewers |
| [corrections.md](corrections.md) | How to report an error in the record and the log of fixes. | Readers reporting errors, and maintainers |
| [checks-and-gaps.md](checks-and-gaps.md) | What the accuracy checks found and the archive's known gaps, which the Coverage page summarises. | Readers and reviewers |
| [dropped.md](dropped.md) | Approaches I tried and dropped, with the date, reason, and decision record. | Visitors and reviewers |
| [user-testing.md](user-testing.md) | The five usability test tasks and a log for session findings. | Visitors and reviewers |
| [running-cost.md](running-cost.md) | How I'll track visits, hosting costs, cost per 1,000 visits, and corrections each quarter. | Visitors and maintainers |
| [takedown.md](takedown.md) | How to toggle public mode, take a report down, and verify it is hidden. | Maintainers |
| [api-database-role.md](api-database-role.md) | SQL to create the API's read-only Postgres role and check that it cannot write. | Anyone setting up or changing database access |
| [security.md](security.md) | What the site exposes, the controls on each part, and what was left out. | Reviewers and maintainers |
| [required-indexes.md](required-indexes.md) | Register of database indexes behind the API's queries, planner traps, production planner settings, and how to reproduce plans with `scripts/bench.py --buffers`. | Anyone changing queries or the database |
| [database-upgrade.md](database-upgrade.md) | Triggers for upgrading the database plan, and what to try first. | Maintainers |
| [restore.md](restore.md) | How to restore the production database onto another Postgres server and verify the site, plus a log of drills. | Maintainers |
| [new-host.md](new-host.md) | How to move the whole site to a new host: database, roles, secrets, deploy, DNS, and home runs. | Maintainers |
| [palette.md](palette.md) | Palette sources, colour-system and party-colour rules, contrast minimums, serif rationale, and identity-mark limits (hex values live in `app/src/palette/palette.ts`). | Anyone working with colours or typography |
| [sgds-tokens.md](sgds-tokens.md) | SGDS v3 non-colour token mapping, deliberate departures from SGDS, and the register of overrides to shadcn defaults. | Anyone working on layout, typography, or `components/ui/` |
| [palette/](palette/) | Historical Track B research in [research.md](palette/research.md) and photo licence attributions in [SOURCES.md](palette/sources/SOURCES.md). Uncommitted chamber and party-colour sources are cited in [palette.md](palette.md). | Anyone tracing colours or asset sources |
| [images/](images/) | Banner and report screenshots used in the main README. | Anyone updating README images |
| [report/](report/) | Audit and validation reports for `hansard-user-stories`, built with the process in [how-this-was-built.md](how-this-was-built.md). Their plan files stay in gitignored `plans/`. | Reviewers |

## Decisions

These architecture decision records (ADRs) record why parts of the site work the way they do, along with their trade-offs. Check the relevant ADR and its amendments before changing database access, design, links, search, or how the record is displayed.

| ADR | Decision |
| --- | --- |
| [adr/0001-read-only-api.md](adr/0001-read-only-api.md) | Why the API stays read-only and leaves database changes to the scraper. |
| [adr/0002-no-government-identity-marks.md](adr/0002-no-government-identity-marks.md) | How the site borrows colours and design patterns without government identity marks. |
| [adr/0003-search-indexes-in-scraper.md](adr/0003-search-indexes-in-scraper.md) | Why search uses PostgreSQL, with the scraper owning the indexes it needs. |
| [adr/0004-permanent-urls.md](adr/0004-permanent-urls.md) | How links survive archive updates, and the limits that remain for person and speech links. |
| [adr/0005-palette-from-the-chamber.md](adr/0005-palette-from-the-chamber.md) | Why the palette uses colours from the debating chamber, why source photos stay out of the repo, and why party colours appear only on the Seats page. |
| [adr/0006-display-what-the-record-prints.md](adr/0006-display-what-the-record-prints.md) | Why the site keeps Parliament's copy as it reads, with my reading in a note beside it, and the two exceptions for typed picture copies and standardised Member, constituency, and party names. |
| [adr/0007-site-name-and-dataset-name.md](adr/0007-site-name-and-dataset-name.md) | Why the site is named Open Hansard while the dataset stays Singapore Parliamentary Record, so existing citations still hold. |
| [adr/0008-pages-render-on-the-client.md](adr/0008-pages-render-on-the-client.md) | Why pages render on the client while the server supplies metadata, and why the home, report, sitting, people, Act, search, and About pages also carry server-written text for crawlers and AI fetchers that run no JavaScript. |
| [adr/0009-ai-readers-person-judges-flags.md](adr/0009-ai-readers-person-judges-flags.md) | How AI readers check rows for possible errors while a person judges every flag, including category rules and repeat checks. |
| [adr/0010-search-notes.md](adr/0010-search-notes.md) | Why search may add a note when a hidden rule omits or adds records, why notes never alter results, and the Report matches link. |
| [adr/0011-links-come-from-fixed-rules.md](adr/0011-links-come-from-fixed-rules.md) | Why every link between records comes from a fixed rule, and why similarity scores and AI matching are disallowed. |
| [adr/0012-act-note-on-search.md](adr/0012-act-note-on-search.md) | Why search may name an Act when the words contain an Act or Bill title, and which ADR 0010 gates that note departs from. |
| [adr/0013-act-links-show-the-date-they-run-to.md](adr/0013-act-links-show-the-date-they-run-to.md) | Why Act pages show their Bill links instead of hiding partially linked Acts, and why one date on `/about/coverage` now covers every Act in place of the planned per-Act date. |
| [adr/0014-search-reads-legal-proximity-and-truncation.md](adr/0014-search-reads-legal-proximity-and-truncation.md) | Which Westlaw, Lexis, and LawNet proximity and truncation shorthand search reads, why a Singapore lawyer's rule wins where they disagree, and why distance allows one extra word. |
| [adr/0015-no-analysis-of-the-record.md](adr/0015-no-analysis-of-the-record.md) | Why the site sorts the record and publishes no analysis of it, and the test separating a count within one item from a comparison. |
| [adr/0016-who-the-organisations-page-lists.md](adr/0016-who-the-organisations-page-lists.md) | Who the Organisations page lists, why 50 reports is the rule, and why a person checks names before adding them. |
| [adr/0017-quoted-initials-match-capitals.md](adr/0017-quoted-initials-match-capitals.md) | Why quoted initials of two to five letters match capitals, while other searches ignore capitals. |
| [adr/0018-whats-new-shows-major-changes-first.md](adr/0018-whats-new-shows-major-changes-first.md) | What counts as a major, minor, or patch change on `/about/changes`, what stays off it, and when a feature is finished enough to be major. |
