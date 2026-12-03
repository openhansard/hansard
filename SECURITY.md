# Security policy

## Report a vulnerability

Email contact@openhansard.sg with "Security" in the subject. Do not open a public issue for a vulnerability.

Or use GitHub's private form: [report a vulnerability](https://github.com/openhansard/hansard/security/advisories/new).

Say which page, address or file is affected, the steps to reproduce it, and what an attacker could do with it.

I'm Royce Hoe. I run the site and read each report myself.

## Scope

In scope:

- openhansard.sg and its API under /api.
- The code in this repository and the workflow that deploys it.

Out of scope:

- A wrong credit or missing text in a report. That is a data error, not a vulnerability. See [docs/corrections.md](docs/corrections.md).
- Denial-of-service attacks and load testing against openhansard.sg.
- Parliament's sites, including SPRS, and the services the site runs on: DigitalOcean, Cloudflare and GoatCounter. Report those to their operators.
- The scraper that builds the database. It has its own policy in [openhansard/hansard-scraper](https://github.com/openhansard/hansard-scraper/blob/master/SECURITY.md).

## What the site exposes

[docs/security.md](docs/security.md) lists the attack surface, the control on each part and what was left out.
