<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.svg">
  <img alt="Open Hansard" src="docs/images/banner-light.svg">
</picture>

Open Hansard is a free, independent, and unofficial website for searching and exploring Singapore's parliamentary record since 1955.

This repository contains the website and its read-only API. The records are collected and processed by a separate project, [hansard-scraper](https://github.com/openhansard/hansard-scraper).

[Visit Open Hansard](https://openhansard.sg) · [Coverage](https://openhansard.sg/about/coverage) · [Documentation](docs/README.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/report-dark.png">
  <img alt="A report page: a written answer from 6 March 2024, split into speeches, with each speaker's name linked to their page" src="docs/images/report-light.png">
</picture>

## Why I built it

I wanted to read what Members of Parliament (MPs) had said over the years and see for myself whether their views had changed. The site leaves that judgement to you and gives no verdict of its own.

The [Singapore Parliament Reports System (SPRS)](https://sprs.parl.gov.sg/search/) publishes the Official Report, but does not link speeches to individual members. Following someone across decades of debates, changes in constituency, and variations in printed names takes work.

I spent three years building an index that makes this possible. I hope it helps more people take an interest in Singapore's politics and examine the parliamentary record for themselves.

The older debates are also worth reading for their own sake. One of my favourite finds is [Tan Cheng Tong's exchange in 1963](https://openhansard.sg/reports/00069110-ZZ.00051736-ZZ_1%23id004_19631212_S0002_T00081-budget?s=21&q=mr+speaker+the+members+of+the+government+are), where the original insult seems to survive only through the outrage it provoked.

I opened the site to the public on 20 October 2026.

## What you can do

- [Follow a member](https://openhansard.sg/people/399-louis-ng-kok-kwang) across their parliamentary career, including their speeches, questions, attendance, and contributions to Bills.
- [Search debates](https://openhansard.sg/search?q=hawker%20w/5%20rent) using phrases, search operators, proximity searches, and filters. For example, `hawker w/5 rent` finds the two words within five words of each other.
- [Browse a sitting](https://openhansard.sg/sittings/2024-03-06) to see the business conducted that day and who attended.
- [Link to an individual passage](https://openhansard.sg/reports/written-answer-16079?s=1&q=asked+the+minister+for+manpower+a+apart+from) when citing or sharing the record.
- [Trace the legislative history of an Act](https://openhansard.sg/acts/PDPA2012) through its Bills, readings, and debates.
- [Examine recorded votes](https://openhansard.sg/reports/00075604-WA.00072155-ZZ_1#s172), including individual votes where Parliament published members' names.

## Sources and principles

The Official Report published by Parliament remains the authoritative record. Every report on Open Hansard links to its source.

The transcript keeps its original spelling. The scraper separates reports into speeches and links them to their speakers. These steps can introduce errors. The [coverage and methods page](https://openhansard.sg/about/coverage) documents the extent of the archive, how the records are processed, and the known limitations.

Open Hansard is non-partisan. It makes the record easier to examine but publishes no analysis of its own: no comparisons between parties, no rankings of members, and no verdict on how a member's views changed.

The scraper's [vision](https://github.com/openhansard/hansard-scraper/blob/master/docs/vision.md#scope) and the website's [decision on political analysis](docs/adr/0015-no-analysis-of-the-record.md) explain these boundaries.

## Architecture

The system consists of two repositories:

| Repository | Responsibility |
|---|---|
| [hansard-scraper](https://github.com/openhansard/hansard-scraper) | Collects, parses, links, and updates parliamentary records. |
| hansard (this repository) | Provides the website and API for reading and searching those records. |

The frontend uses React and TypeScript (`app/`). The API uses FastAPI and Python (`api/`). PostgreSQL stores the records and handles search.

The API has read-only access to the database. Changes to parliamentary records go through the scraper, which checks for new records daily.

I used AI coding tools for most of the implementation. [How this was built](docs/how-this-was-built.md) describes the development process, decisions, reviews, and limitations.

## Run it locally

### Requirements

- Node.js 24 and pnpm (see [.tool-versions](.tool-versions)).
- Python 3.15 and uv.
- PostgreSQL 17 with the rum extension (Debian package: `postgresql-17-rum`).
- A PostgreSQL database prepared by [hansard-scraper](https://github.com/openhansard/hansard-scraper#setup).
- A [read-only database account](docs/api-database-role.md) for the API.

The production database is not publicly available for download. A full crawl takes more than a day. The scraper's reconstruction procedure has been run on a sample of sittings, not on the whole record, and a rebuilt database may differ from production.

See the scraper's [data access and setup instructions](https://github.com/openhansard/hansard-scraper#getting-the-data) before proceeding.

### Working without the records

For interface work, build an empty database from the scraper's migrations on PostgreSQL 17 with rum by running these commands in a hansard-scraper checkout:

```bash
poetry install
DATABASE_URL='postgresql://user:password@localhost:5438/postgres' poetry run alembic upgrade head
```

Point the API at that database using `postgresql+psycopg://` instead of the scraper's `postgresql://`. The site then runs with empty lists, while person and report pages show "not found".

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

The API runs at http://localhost:8000. See [api/.env.example](api/.env.example) for configuration.

In a second terminal, start the frontend from the repository root:

```bash
cd app
pnpm install
pnpm dev
```

The website runs at http://localhost:5173.

See [CONTRIBUTING.md](CONTRIBUTING.md) for testing, linting, and build instructions.

### Deployment

The frontend and API are packaged in a single container, serving `/` and `/api` respectively.

The live site runs on DigitalOcean App Platform. Changes to `master` deploy after the required checks pass.

The container needs `DATABASE_URL` and either `PUBLIC_MODE=true` or both `BASIC_AUTH_USERNAME` and `BASIC_AUTH_PASSWORD`. Production sets `PUBLIC_MODE=true`.

See the [Dockerfile](Dockerfile) and [deployment configuration](.do/app.yaml).

## Documentation

| Document | Contents |
|---|---|
| [Documentation index](docs/README.md) | All project documentation |
| [Architecture decisions](docs/adr/) | Why the system works the way it does |
| [How this was built](docs/how-this-was-built.md) | AI-assisted development and reviews |
| [Security](docs/security.md) | Security design and limitations |
| [Database role](docs/api-database-role.md) | Read-only database access |
| [Data dictionary](https://github.com/openhansard/hansard-scraper/blob/master/docs/data-dictionary.md) | Database fields and data limitations |
| [Corrections](docs/corrections.md) | Errors found and corrected |

## Contributing

Open an issue before submitting a pull request so we can discuss the proposed change.

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution instructions.

## Who runs it and corrections

I maintain Open Hansard independently.

For errors in the parliamentary record as presented on the site, use each paragraph's "Report an error" action, [open an issue](https://github.com/openhansard/hansard/issues/new?template=report-an-error.yml), or email contact@openhansard.sg. The action fills in the speech's address.

I record fixes in the [corrections log](docs/corrections.md).

If Parliament asks me to take down a report, I do so within 2 working days, without asking for a reason.

## Licence

The software is released under the [MIT licence](LICENSE).

The licence does not cover parliamentary records or other third-party material. Refer to [Parliament's terms of use](https://www.parliament.gov.sg/terms-of-use) and the scraper's [data source and terms](https://github.com/openhansard/hansard-scraper#data-source-and-terms) before reproducing the records.
