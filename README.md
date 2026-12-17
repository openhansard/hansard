<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.svg">
  <img alt="Open Hansard" src="docs/images/banner-light.svg">
</picture>

Open Hansard is a free, independent, and unofficial website for searching and exploring Singapore's parliamentary record since 1955.

This repository holds the website and its read-only API. A separate project, [hansard-scraper](https://github.com/openhansard/hansard-scraper), collects and processes the records.

[Visit Open Hansard](https://openhansard.sg) · [Coverage](https://openhansard.sg/about/coverage) · [Documentation](docs/README.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/report-dark.png">
  <img alt="A report page: a written answer from 6 March 2024, split into speeches, with each speaker's name linked to their page" src="docs/images/report-light.png">
</picture>

## Why I built it

I wanted to read what Members of Parliament (MPs) had said over the years and see for myself whether their views had changed. The site leaves that judgement to you and gives no verdict of its own.

The [Singapore Parliament Reports System (SPRS)](https://sprs.parl.gov.sg/search/) publishes the Official Report, but does not link speeches to individual members. Following someone across decades of debates, changes in constituency, and variations in printed names takes work.

I built an index to make that possible. I hope it helps more people take an interest in Singapore's politics and examine the parliamentary record for themselves.

The older debates are also worth reading for their own sake. One of my favourite finds is [Tan Cheng Tong's exchange in 1963](https://openhansard.sg/reports/00069110-ZZ.00051736-ZZ_1%23id004_19631212_S0002_T00081-budget?s=21&q=mr+speaker+the+members+of+the+government+are), where the original insult seems to survive only through the outrage it provoked.

I opened the site to the public on 20 October 2026.

## What you can do

- [Follow a member](https://openhansard.sg/people/255-gan-kim-yong) across their parliamentary career, including their speeches, questions, attendance, and contributions to Bills.
- [Search debates](https://openhansard.sg/search?q=hawker%20w/5%20rent) using phrases, operators, proximity, and filters. For example, `hawker w/5 rent` finds the two words within five words of each other.
- [Browse a sitting](https://openhansard.sg/sittings/2024-03-06) to see that day's business and who attended.
- [Link to an individual passage](https://openhansard.sg/reports/written-answer-16079?s=1&q=asked+the+minister+for+manpower+a+apart+from) when citing or sharing the record.
- [Trace the legislative history of an Act](https://openhansard.sg/acts/PDPA2012) through its Bills, readings, and debates.
- [Examine recorded votes](https://openhansard.sg/reports/00075604-WA.00072155-ZZ_1#s172), including how each member voted where Parliament published names.
- [Connect Open Hansard to Claude](https://claude.ai/directory/31109ae0-034b-432e-bf8e-cebd4c8d9439) through Claude's connector directory to search and read debates in a chat.

## Sources and principles

Parliament's Official Report is the authoritative record. Every report on Open Hansard links to its source.

Transcripts keep their original spelling. The scraper splits reports into speeches and links them to speakers, and both steps can introduce errors. The [coverage and methods page](https://openhansard.sg/about/coverage) documents what the archive covers, how the scraper processes it, and the known limits.

Open Hansard is non-partisan and publishes no analysis of its own: no comparisons between parties, no rankings of members, and no verdict on how a member's views changed. See the scraper's [vision](https://github.com/openhansard/hansard-scraper/blob/master/docs/vision.md#scope) and the website's [decision on political analysis](docs/adr/0015-no-analysis-of-the-record.md) for these boundaries.

## Who runs it and corrections

I maintain Open Hansard independently.

To report an error in the record on the site, use a paragraph's "Report an error" action, [open an issue](https://github.com/openhansard/hansard/issues/new?template=report-an-error.yml), or email contact@openhansard.sg. The action fills in the speech's address. I record fixes in the [corrections log](docs/corrections.md).

If Parliament asks me to take down a report, I do so within 2 working days, without asking for a reason.

## Architecture

The frontend uses React and TypeScript (`app/`), and the API uses FastAPI and Python (`api/`). PostgreSQL stores the records and handles search.

The API has read-only access to the database. [hansard-scraper](https://github.com/openhansard/hansard-scraper) owns the database, checks for new records daily, and handles every write.

I used AI coding tools for most of the implementation. [How this was built](docs/how-this-was-built.md) describes the development process, decisions, reviews, and limits.

## Run it locally

### Requirements

- Node.js 24 and pnpm (see [.tool-versions](.tool-versions)).
- Python 3.15 and uv (see [api/.python-version](api/.python-version)).
- PostgreSQL 17 with the rum extension (Debian package: `postgresql-17-rum`).
- A PostgreSQL database prepared by [hansard-scraper](https://github.com/openhansard/hansard-scraper#setup), with a [read-only database account](docs/api-database-role.md) for the API.

The production database is not available for download, and a full crawl takes more than a day. The scraper's rebuild steps have run on a sample of sittings rather than the whole record, so a rebuilt database may differ from production. Read the scraper's [data access and setup instructions](https://github.com/openhansard/hansard-scraper#getting-the-data) before proceeding.

### Working without the records

For interface work, build an empty database from the scraper's migrations on PostgreSQL 17 with rum by running these commands in a `hansard-scraper` checkout:

```bash
poetry install
DATABASE_URL='postgresql://user:password@localhost:5438/postgres' poetry run alembic upgrade head
```

Point the API at that database using `postgresql+psycopg://` instead of the scraper's `postgresql://`. The site runs with empty lists, while person and report pages show "not found".

### Setup

Clone the repository:

```bash
git clone https://github.com/openhansard/hansard.git
cd hansard
```

Start the API with your database connection details:

```bash
cd api
uv sync
DATABASE_URL='postgresql+psycopg://hansard_ro:password@localhost:5438/postgres' uv run fastapi dev
```

The API runs at http://localhost:8000. See [api/.env.example](api/.env.example) for the connection string format.

In a second terminal, start the frontend from the repository root:

```bash
cd app
pnpm install
pnpm dev
```

The website runs at http://localhost:5173. See [CONTRIBUTING.md](CONTRIBUTING.md) for testing, linting, and build checks.

## Deployment

A single container packages the frontend at `/` and the API at `/api`, and runs on DigitalOcean App Platform. Pushes to `master` deploy after the required checks pass. See [Dockerfile](Dockerfile), [.do/app.yaml](.do/app.yaml), and [docs/takedown.md](docs/takedown.md) for container and environment settings.

## Contributing and documentation

Open an issue before submitting a pull request so I can check whether the change fits the site. See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and required checks.

All project documentation, including architecture decisions, security notes, and operational runbooks, is indexed in [docs/README.md](docs/README.md). Database fields and data limits are in the scraper's [data dictionary](https://github.com/openhansard/hansard-scraper/blob/master/docs/data-dictionary.md).

## Licence

The software uses the [MIT licence](LICENSE).

That licence does not cover parliamentary records or other third-party material. Check [Parliament's terms of use](https://www.parliament.gov.sg/terms-of-use) and the scraper's [data source and terms](https://github.com/openhansard/hansard-scraper#data-source-and-terms) before reproducing the records.
