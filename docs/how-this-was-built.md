# How this was built

AI coding tools wrote most of Open Hansard's code and documentation, while I wrote the plans, made the decisions described here, and take responsibility for the result. Although I used AI to build the site, it calls no language model when you use it. Postgres searches the stored text, and each page shows values as the record prints them, with my reading in a note ([ADR 0006](adr/0006-display-what-the-record-prints.md)).

I built the site because I wanted to follow MPs' contributions over the years and see how their views changed, and because I enjoy reading the older debates. This account draws on the git history and my working notes.

## How the work ran and what I decided

I used Claude Code, Anthropic's coding agent, with Claude Opus and Claude Sonnet models. Larger features followed a four-step process, with a written record at each stage:

1. I answered the agent's questions about the feature, and it turned my answers into a brief.
2. The agent wrote a plan and an execution plan of numbered commits. A separate audit checked the execution plan against the plan before any code was written.
3. Workers wrote the code, one commit per step.
4. A validation pass checked the commits against the plan, and a fresh Opus session reviewed the whole change.

The largest example is `hansard-user-stories`. It had 27 steps, an audit with no blockers, 22 of 22 requirements covered at validation, and a final review that found 1 blocker and 13 should-fixes. All 14 were fixed.

Through the briefs, I decided what each feature should do. For the design, the models proposed changes for me to choose from. On 14 October 2026, I accepted 11 of 12 proposals from the AI-look review and 12 of 13 from a second round on search and the People filter. I also chose the mahogany accent over an orange timber one. [ADR 0005](adr/0005-palette-from-the-chamber.md) explains why.

## How changes are reviewed

Since I work on the project alone, no second person reviews a change before it lands. Changes go straight to `master`, apart from two pull requests merged on 17 October and three launch-build branches merged on 18 and 19 October.

Large features go through the plan audit, commit validation, and fresh Opus review described above. Four features have both an audit and a validation report: `hansard-user-stories`, `coverage-revamp`, `exact-form-quotes`, and `coverage-precompute`. The two reports for `hansard-user-stories` are in [docs/report/](report/): the [audit](report/hansard-user-stories-audit.md) and the [validation](report/hansard-user-stories-validate.md). The other three features' reports, and the plan files the two published reports cite, sit in gitignored `plans/` and are not in this repository.

When a review finds a problem, the fix lands as its own commit. Six commits titled "refactor: apply convention review findings", made from 17 to 22 October, show that trace in the history. Small changes get no written review and rely on CI before deploy.

## Audits and human checks

Three model-run audits checked the site and data in October 2026:

- **AI-look review, 14 October.** Three Sonnet researchers looked for patterns that make a site look machine-made, and a judge sorted what they found. The 6 clear fixes were applied, and the 12 proposals that changed the design came to me.
- **Data sanity personas, 16 and 17 October.** Four Sonnet personas (a historian, a legal researcher, a journalist, and a citizen) used the site against the production database and compared what they could against the Singapore Parliament Reports System (SPRS). An Opus pass re-ran every finding and confirmed 14: 2 high, 5 medium, and 7 low. A second pass on 17 October found no high-severity regression.
- **North star audit, 17 October.** An Opus auditor measured the database and both repositories against ten done tests, returning a verdict of "Not done". Two tests pass, seven fail, and one is unmeasured. Sonnet readers checked 406 rows credited to a person and found 404 right. The full report is `docs/report/north-star-audit-2026-10-17.md` in the scraper repository.

A model ran every check above. In the check of 1,000 credited paragraphs finished on 2 November 2026, I judged the 60 that two AI readers and a script flagged, 15 one at a time and 45 by kind of difference. No person read the other 940.

## What CI checks and what it misses

Automated checks in [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) run on every push and pull request. Three jobs must pass before a push to `master` deploys:

- **Frontend (`app`).** Runs lint, formatting, palette contrast, Vitest tests, the build, and a first-load JavaScript size limit.
- **Backend (`api`).** Runs lint, formatting, style checks, a basedpyright type check that fails only on errors not in a committed baseline, and pytest tests that need no database. Those tests include a contract check comparing API response schemas with frontend interfaces.
- **Schema drift (`schema-drift`).** Builds the scraper's tables with the scraper's migrations in a throwaway Postgres and checks the API's models against them.

After a deploy, a smoke test requests four live URLs (coverage, report, search, and sitemap) and fails the run if any never answers 200. A post-deploy `live-site` job opens 21 pages, one of each kind, in headless Chrome to check that a heading shows, that the console has no errors, and that the axe accessibility checker finds no WCAG A or AA violations. It allows one known exception: office chart bars under the 24 px target size, because a wider bar would show the wrong dates. A separate `audit` job checks frontend and backend dependencies for known vulnerabilities and uploads a software bill of materials (SBOM) for each.

CI has four limits:

- The deploy does not wait for the `live-site` browser check or the dependency `audit` job.
- The API contract check compares field names and nullability, not enum values.
- The API tests marked `database` read real rows, so they run only locally against a copy of the database.
- Frontend tests cover pure functions in `app/src/lib/` and four components in `app/src/components/`. The `live-site` job is the only browser test.

## Commit history

The repository started at 19:11 on 13 October 2026. Every commit carries my name with no attribution trailers, so git alone cannot tell you which lines I typed and which came from an agent.

Up to commit `3f9a5ba`, made at 09:03 on 19 October 2026, the repository had 363 commits, all on `master`:

| Date | Commits |
| --- | --- |
| 13 October 2026 | 66 |
| 14 October 2026 | 124 |
| 15 October 2026 | 0 |
| 16 October 2026 | 22 |
| 17 October 2026 | 23 |
| 18 October 2026 | 98 |
| 19 October 2026 | 30 |

38 of those commits landed between 11 pm and 2 am, a pace that comes from agents committing one planned step at a time.

From commit `3f9a5ba` to `2a50790`, made at 05:54 on 31 October 2026, 379 more commits landed on `master`: 7 on 19 October after 09:03, then 63, 32, 25, 48, 36, 3, 45, 25, 26, and 20 on 20 to 29 October, 46 on 30 October, and 3 on 31 October. That brought the repository to 742 commits in all, with 12 of those 379 landing between 11 pm and 2 am.

The data comes from [openhansard/hansard-scraper](https://github.com/openhansard/hansard-scraper), a separate repository with its own history. It starts in August 2025, goes almost silent from September 2025 to May 2026, and has 397 commits in October 2026 up to its commit `25e3979` on 19 October.

## Contact

You can reach me at contact@openhansard.sg.
