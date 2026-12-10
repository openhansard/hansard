# Security policy

## Report a vulnerability

Do not open a public issue for a vulnerability. Report it privately in one of two ways:

- Email contact@openhansard.sg with "Security" in the subject.
- Use GitHub's private form to [report a vulnerability](https://github.com/openhansard/hansard/security/advisories/new).

Include the affected page, address, or file, the steps to reproduce the issue, and what an attacker could do with it. I run the site and read each report myself.

## Scope

In scope:

- `openhansard.sg` and its API under `/api`.
- The code in this repository and the workflow that deploys it.

Out of scope:

- Data errors in a report, such as a wrong credit or missing text. Report those through [docs/corrections.md](docs/corrections.md).
- Denial-of-service attacks and load testing against `openhansard.sg`.
- Parliament's sites (including SPRS) and the services the site runs on: DigitalOcean, Cloudflare, and GoatCounter. Report issues there to their operators.
- The scraper that builds the database, which has its own policy in [openhansard/hansard-scraper](https://github.com/openhansard/hansard-scraper/blob/master/SECURITY.md).

## What the site exposes

[docs/security.md](docs/security.md) describes the controls on each part of the site and what was left out.
