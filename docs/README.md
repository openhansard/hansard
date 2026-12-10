# Docs index

I keep the project's background, runbooks, and architecture decisions here. If you are new to Open Hansard, start with the [main README](../README.md). For code work, start with [CLAUDE.md](../CLAUDE.md), then the [website](../app/CLAUDE.md) and [API](../api/CLAUDE.md) guides.

## Files

| File | What it is | Who reads it |
| --- | --- | --- |
| [how-this-was-built.md](how-this-was-built.md) | My account of building with AI tools, the decisions I made, and what the audits and reviews did and did not check. | Visitors and reviewers |
| [corrections.md](corrections.md) | How to report an error in the record and the log of fixes. | Readers reporting errors, and maintainers |
| [dropped.md](dropped.md) | Approaches I tried and dropped, with the date, reason, and decision record. | Visitors and reviewers |
| [user-testing.md](user-testing.md) | The five usability test tasks and a log for session findings. | Visitors and reviewers |
| [running-cost.md](running-cost.md) | How I'll track visits, hosting costs, cost per 1,000 visits, and corrections each quarter. | Visitors and maintainers |
| [takedown.md](takedown.md) | How to toggle public mode, take a report down, and verify it is hidden. | Maintainers |
| [api-database-role.md](api-database-role.md) | SQL to create the API's read-only Postgres role and check that it cannot write. | Anyone setting up or changing database access |
| [security.md](security.md) | What the site exposes, the controls on each part, and what was left out. | Reviewers and maintainers |
| [required-indexes.md](required-indexes.md) | Database indexes behind the API's queries, with definitions, query plans, and past timings. | Anyone changing queries or the database |
| [database-upgrade.md](database-upgrade.md) | Triggers for upgrading the database plan, and what to try first. | Maintainers |
| [restore.md](restore.md) | How to restore the production database onto another Postgres server and verify the site, plus a log of drills. | Maintainers |
| [palette.md](palette.md) | Where the site's colours come from and how contrast was checked, with earlier choices kept for reference. | Anyone working with colours |
| [palette-preview.html](palette-preview.html) | Browser preview of the palette in light and dark themes. | Anyone working with colours |
| [palette-v2-preview.html](palette-v2-preview.html) | Browser preview of the v2 palette changes, kept alongside [palette.md](palette.md). | Anyone checking colour history |
| [sgds-tokens.md](sgds-tokens.md) | How spacing, typography, and other non-colour Singapore Government Design System tokens map to the Tailwind theme. | Anyone working on layout or typography |
| [palette/](palette/) | Colour research in [research.md](palette/research.md), source notes, and reusable assets. Chamber photos lack an open licence and are cited in [palette.md](palette.md). | Anyone tracing colours or asset sources |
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
| [adr/0008-pages-render-on-the-client.md](adr/0008-pages-render-on-the-client.md) | Why pages render on the client while the server supplies metadata, and why the home, report, sitting, people, Act, search, and About pages also carry server-written text for readers without JavaScript. |
| [adr/0009-ai-readers-person-judges-flags.md](adr/0009-ai-readers-person-judges-flags.md) | How AI readers check rows for possible errors while a person judges every flag, including category rules and repeat checks. |
| [adr/0010-search-notes.md](adr/0010-search-notes.md) | Why search may add a note when a hidden rule omits or adds records, why notes never alter results, and the Report matches link. |
| [adr/0011-links-come-from-fixed-rules.md](adr/0011-links-come-from-fixed-rules.md) | Why every link between records comes from a fixed rule, and why similarity scores and AI matching are disallowed. |
| [adr/0012-act-note-on-search.md](adr/0012-act-note-on-search.md) | Why search may name an Act when the words contain an Act or Bill title, and which ADR 0010 gates that note departs from. |
| [adr/0013-act-links-show-the-date-they-run-to.md](adr/0013-act-links-show-the-date-they-run-to.md) | Why Act pages show their Bill links instead of hiding partially linked Acts, and why one date on `/about/coverage` now covers every Act in place of the planned per-Act date. |
| [adr/0014-search-reads-legal-proximity-and-truncation.md](adr/0014-search-reads-legal-proximity-and-truncation.md) | Which Westlaw, Lexis, and LawNet proximity and truncation shorthand search reads, why a Singapore lawyer's rule wins where they disagree, and why distance allows one extra word. |
| [adr/0015-no-analysis-of-the-record.md](adr/0015-no-analysis-of-the-record.md) | Why the site sorts the record and publishes no analysis of it, and the test separating a count within one item from a comparison. |
