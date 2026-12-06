"""Quarterly figures for openhansard.sg as one markdown table row, run by hand.

Prints the row for docs/running-cost.md:
| Quarter | Visits | Hosting cost (USD) | Cost per 1,000 visits | Errors fixed |

  python scripts/quarterly_figures.py 2026-Q4

It uses the standard library only, so it needs no uv project. It makes one read
request to GoatCounter, and one to DigitalOcean for the invoice list plus one for
each of the quarter's three invoices, and reads docs/corrections.md. It writes
nothing.

Environment (the tokens are never printed):
  GOATCOUNTER_TOKEN    A GoatCounter API key for royceinbox.goatcounter.com with
                       the "Read statistics" permission only. Make it under
                       Settings, then API.
  DIGITALOCEAN_TOKEN   A DigitalOcean personal access token with the billing:read
                       scope only. A read-only token with that scope is enough.

Visits are GoatCounter's /stats/total for the quarter, in UTC, minus its events
(the site counts preview fetches as events). Hosting cost is the site's lines
of the DigitalOcean invoices for the quarter's three months, the app and the
database, with their share of the GST on each invoice, plus a quarter of the
domain's yearly fee. The same DigitalOcean account also pays for machines that
are not the site, so whole invoices overstate it. Errors fixed are the rows of
docs/corrections.md whose Fixed date falls in the quarter.
"""

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from urllib.parse import urlencode

GOATCOUNTER_API_URL = "https://royceinbox.goatcounter.com/api/v0"
DIGITALOCEAN_INVOICES_URL = "https://api.digitalocean.com/v2/customers/my/invoices"
INVOICES_PER_PAGE = 200
# Every database cluster on the account is the site's; App Platform lines start
# with the app's name.
SITE_DATABASE_PRODUCT = "Database Clusters"
SITE_APP_GROUP_PREFIX = "hansard ("
TAX_PRODUCT = "Taxes"
# S$40.00 paid to Vooju on 26 Oct 2026 for one year of openhansard.sg, at that
# day's ECB rate of 0.7809 US dollars to the Singapore dollar. Change it when a
# renewal costs a different amount.
DOMAIN_FEE_USD_PER_YEAR = Decimal("31.24")
QUARTERS_PER_YEAR = 4
REQUEST_TIMEOUT_SECONDS = 30
CORRECTIONS_PATH = Path(__file__).resolve().parent.parent / "docs" / "corrections.md"
CORRECTIONS_LOG_HEADING = "## Log"
CORRECTIONS_FIXED_COLUMN = 1
CORRECTIONS_DATE_FORMAT = "%d %B %Y"
QUARTER_PATTERN = re.compile(r"(\d{4})-Q([1-4])")
CENTS = Decimal("0.01")


def parse_quarter(text: str) -> tuple[date, date]:
    """Return the first day of the quarter and the first day after it."""
    match = QUARTER_PATTERN.fullmatch(text)
    if match is None:
        sys.exit(f"Quarter must look like 2026-Q4, not {text!r}.")
    year, quarter = int(match.group(1)), int(match.group(2))
    start = date(year, 3 * quarter - 2, 1)
    end = date(year + 1, 1, 1) if quarter == 4 else date(year, 3 * quarter + 1, 1)
    return start, end


def get_json(url: str, token: str, auth_error: str) -> dict:
    request = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        if error.code in (401, 403):
            sys.exit(auth_error)
        sys.exit(f"{url.split('?')[0]} answered HTTP {error.code}.")


def fetch_visits(token: str, start: date, end: date) -> int:
    query = urlencode(
        {"start": f"{start}T00:00:00Z", "end": f"{end}T00:00:00Z"},
    )
    response = get_json(
        f"{GOATCOUNTER_API_URL}/stats/total?{query}",
        token,
        "GoatCounter refused GOATCOUNTER_TOKEN. It needs the Read statistics permission.",
    )
    # The total includes events, such as link preview fetches; visits are the rest.
    return response["total"] - response["total_events"]


def find_quarter_invoice_uuids(pages: list[dict], start: date, end: date) -> list[str]:
    """Return the uuids of the quarter's three invoices. All three must be there."""
    periods = {f"{start.year}-{start.month + offset:02d}" for offset in range(3)}
    uuids = {
        invoice["invoice_period"]: invoice["invoice_uuid"]
        for page in pages
        for invoice in page["invoices"]
        if invoice["invoice_period"] in periods
    }
    missing = sorted(periods - uuids.keys())
    if missing:
        sys.exit(
            f"No DigitalOcean invoice yet for {', '.join(missing)}. "
            f"Run this after the last one is issued, in early {end:%B}."
        )
    return list(uuids.values())


def is_site_item(item: dict) -> bool:
    return item["product"] == SITE_DATABASE_PRODUCT or item.get(
        "group_description", ""
    ).startswith(SITE_APP_GROUP_PREFIX)


def sum_site_items(items: list[dict]) -> Decimal:
    """Add the site's lines of one invoice and their share of its tax lines."""
    charges: defaultdict[str, Decimal] = defaultdict(Decimal)
    site_charges: defaultdict[str, Decimal] = defaultdict(Decimal)
    taxes: defaultdict[str, Decimal] = defaultdict(Decimal)
    for item in items:
        amount = Decimal(item["amount"])
        category = item["category"]
        if item["product"] == TAX_PRODUCT:
            taxes[category] += amount
            continue
        charges[category] += amount
        if is_site_item(item):
            site_charges[category] += amount
    # DigitalOcean charges GST as one line per category (paas, iaas), so the
    # site's share of a line is the site's part of that category's charges.
    site_taxes = (
        taxes[category] * site_charges[category] / charges[category]
        for category in taxes
        if charges[category]
    )
    return sum(site_charges.values(), Decimal(0)) + sum(site_taxes, Decimal(0))


def fetch_digitalocean_pages(url: str, token: str) -> list[dict]:
    pages = []
    next_url: str | None = url
    while next_url is not None:
        page = get_json(
            next_url,
            token,
            "DigitalOcean refused DIGITALOCEAN_TOKEN. It needs the billing:read scope.",
        )
        pages.append(page)
        next_url = page.get("links", {}).get("pages", {}).get("next")
    return pages


def fetch_invoice_items(token: str, uuid: str) -> list[dict]:
    pages = fetch_digitalocean_pages(
        f"{DIGITALOCEAN_INVOICES_URL}/{uuid}?per_page={INVOICES_PER_PAGE}", token
    )
    return [item for page in pages for item in page["invoice_items"]]


def fetch_hosting_cost(token: str, start: date, end: date) -> Decimal:
    invoice_pages = fetch_digitalocean_pages(
        f"{DIGITALOCEAN_INVOICES_URL}?per_page={INVOICES_PER_PAGE}", token
    )
    uuids = find_quarter_invoice_uuids(invoice_pages, start, end)
    site_cost = sum(
        (sum_site_items(fetch_invoice_items(token, uuid)) for uuid in uuids),
        Decimal(0),
    )
    return site_cost + DOMAIN_FEE_USD_PER_YEAR / QUARTERS_PER_YEAR


def count_errors_fixed(corrections_text: str, start: date, end: date) -> int:
    """Count Log rows whose Fixed date is in the quarter."""
    log = corrections_text.split(CORRECTIONS_LOG_HEADING, 1)[1]
    count = 0
    for line in log.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        try:
            fixed = datetime.strptime(
                cells[CORRECTIONS_FIXED_COLUMN], CORRECTIONS_DATE_FORMAT
            ).date()
        except ValueError:
            continue
        count += start <= fixed < end
    return count


def format_row(quarter: str, visits: int, cost: Decimal, errors_fixed: int) -> str:
    per_thousand = cost / visits * 1000
    return (
        f"| {quarter} | {visits:,} | {cost.quantize(CENTS, ROUND_HALF_UP)} "
        f"| {per_thousand.quantize(CENTS, ROUND_HALF_UP)} | {errors_fixed} |"
    )


def require_token(name: str) -> str:
    token = os.environ.get(name)
    if not token:
        sys.exit(f"Set {name} first. See the docstring for the scope it needs.")
    return token


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("quarter", help="for example 2026-Q4")
    quarter = parser.parse_args().quarter
    start, end = parse_quarter(quarter)
    if end > datetime.now(timezone.utc).date():
        sys.exit(f"{quarter} has not ended yet.")
    goatcounter_token = require_token("GOATCOUNTER_TOKEN")
    digitalocean_token = require_token("DIGITALOCEAN_TOKEN")
    visits = fetch_visits(goatcounter_token, start, end)
    cost = fetch_hosting_cost(digitalocean_token, start, end)
    errors_fixed = count_errors_fixed(CORRECTIONS_PATH.read_text(), start, end)
    print(format_row(quarter, visits, cost, errors_fixed))


if __name__ == "__main__":
    main()
