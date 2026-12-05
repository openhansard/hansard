<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.svg">
  <img alt="Open Hansard" src="docs/images/banner-light.svg">
</picture>

Open Hansard is a free, unofficial website I've built for exploring Singapore's parliamentary record from 1955. It brings together a person's speeches, the Parliaments they sat in, and their attendance in one place.

[Open the site](https://openhansard.sg) · [Coverage](https://openhansard.sg/about/coverage) · [Documentation](docs/README.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/report-dark.png">
  <img alt="A report page: a written answer from 6 March 2024, split into speeches, with each speaker's name linked to their page" src="docs/images/report-light.png">
</picture>

## Why I built it

I wanted to read what Members of Parliament (MPs) said over the years and answer for myself whether their views had changed. The site leaves that judgement to you and gives no verdict of its own.

Parliament's [SPRS](https://sprs.parl.gov.sg/search/) publishes the reports, but speeches aren't linked to the people who gave them. Following an MP across decades, constituencies, and misprinted names takes work. I've spent the past three years building an index that links speeches to the people who gave them, hoping it helps more people take an interest in our politics and examine the record for themselves.

The older debates are surprisingly fun to read, too. One of my favourite finds is [Tan Cheng Tong's 1963 exchange](https://openhansard.sg/reports/00069110-ZZ.00051736-ZZ_1%23id004_19631212_S0002_T00081-budget?s=21&q=mr+speaker+the+members+of+the+government+are), where the original insult seems to survive only through the outrage it provoked.

## What you can do

- [Find your MP by constituency](https://openhansard.sg/people?constituency=Ang%20Mo%20Kio&parliament=15).
- On [a person's page](https://openhansard.sg/people/399-louis-ng-kok-kwang), see the Parliaments they sat in, their attendance, questions, speeches, and Bills spoken on.
- Read [a report](https://openhansard.sg/reports/written-answer-16079), follow links to its speakers, and cite, share, or embed a passage using [a speech link](https://openhansard.sg/reports/written-answer-16079?s=1&q=asked+the+minister+for+manpower+a+apart+from). The transcript keeps its original spelling.
- Browse [a sitting](https://openhansard.sg/sittings/2024-03-06) for the day's reports and who was present or absent.
- [Search](https://openhansard.sg/search?q=heat%20stress) speeches and report titles with phrases, operators, and proximity searches, filtering by Parliament, date, report type, person, or constituency. Try [hawker w/5 rent](https://openhansard.sg/search?q=hawker%20w/5%20rent) for words within five of each other.
- Trace the Bills that made and amended an Act, their readings, and debates on [an Act's page](https://openhansard.sg/acts/PDPA2012).
- Browse [Ministries](https://openhansard.sg/ministries) for the names and titles of Singapore's ministries, portfolios, and offices as Parliament's attendance lists print them.
- See vote counts and how each member voted in [a report with a recorded vote](https://openhansard.sg/reports/00075604-WA.00072155-ZZ_1), where Hansard printed their names.

## Sources and principles

I opened the site to the public on 20 October 2026. It is unofficial. The Official Report on [SPRS](https://sprs.parl.gov.sg/search/) remains the authoritative record, and each report links back to it.

The records come from my [hansard-scraper](https://github.com/openhansard/hansard-scraper) project. The [coverage page](https://openhansard.sg/about/coverage) tracks what's available. The [methods](https://openhansard.sg/about/coverage#text-gathered) explain how I build the connections and where gaps remain. The transcript keeps its original spelling.

The site is non-partisan and publishes no analysis of its own: comparisons between parties, rankings of members, or a verdict on how a member's views changed. The scraper's [vision](https://github.com/openhansard/hansard-scraper/blob/master/docs/vision.md#scope) sets out that scope.

## Who runs it and corrections

I'm Royce Hoe. I maintain Open Hansard independently. The scraper and the site are public under the MIT licence, so anyone can rebuild and run their own copy of the site.

The scraper is scheduled to check for new records daily. Keeping it running means paying for hosting and updating it when Parliament's website changes.

If you find an error, email contact@openhansard.sg. The "Report an error" action on each paragraph fills in the speech's address. You can also use the public [Report an error form](https://github.com/openhansard/hansard/issues/new?template=report-an-error.yml). I record fixes in the [corrections log](docs/corrections.md).

If Parliament asks me to take down a report, I do so within 2 working days, without asking for a reason.

## How it was built

I built the frontend with React and TypeScript and the Python API with FastAPI. PostgreSQL holds the records the scraper prepares. The API is read-only, so I can develop the website without giving it the ability to alter the archive. Changes to the data go through the scraper.

I used AI coding tools for most of the implementation. [How this was built](docs/how-this-was-built.md) documents the process, decisions, and audits.

## Run it locally

### Requirements

- Node 24 with pnpm
- Python 3.15 with uv
- A copy of the scraper's database, built from its [setup guide](https://github.com/openhansard/hansard-scraper#setup)
- A [read-only account](docs/api-database-role.md) for the API

### API

From the repository root, run the API with your database connection details. The URL format matches [api/.env.example](api/.env.example).

```bash
cd api
uv sync
DATABASE_URL='postgresql+psycopg://hansard_ro:password@localhost:5432/postgres' uv run fastapi dev
# http://localhost:8000
```

### Frontend

In a second terminal, starting from the repository root:

```bash
cd app
pnpm install
pnpm dev
# http://localhost:5173
```

## Deployment

One container serves the frontend at `/` and the API at `/api`. A push to `master` deploys to DigitalOcean App Platform after the frontend, API, and database schema compatibility checks pass. The [Dockerfile](Dockerfile) defines the build; [.do/app.yaml](.do/app.yaml) configures deployment.

From the repository root, replace the placeholders below. This example uses password protection; production sets `PUBLIC_MODE=true` for public access.

```bash
docker build -t hansard-web .
docker run -p 8080:8080 \
  -e DATABASE_URL='postgresql+psycopg://hansard_ro:password@database-host:5432/postgres' \
  -e BASIC_AUTH_USERNAME='example-user' \
  -e BASIC_AUTH_PASSWORD='replace-with-your-password' \
  hansard-web
```

## Contributing

Open an issue before a pull request so we can discuss the change. See [CONTRIBUTING.md](CONTRIBUTING.md), [app/CLAUDE.md](app/CLAUDE.md), and [api/CLAUDE.md](api/CLAUDE.md) for contribution instructions and code conventions. The [documentation index](docs/README.md) collects design decisions, data notes, and guides.

## Licence

I've released the code under the [MIT licence](LICENSE).
