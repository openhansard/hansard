#!/usr/bin/env python3
"""Check that a sample of Official Report links open the right report.

Draws SAMPLE reports at random from the sitemaps, so from every year since 1955.
A link to Parliament's site names its report after the #, which a plain request
never sends, so this asks Parliament's site for the report's text the way its
own page does. It then compares the sitting date and the opening words with
ours, and the report ID where Parliament's answer holds one. A title counts only
for a report with no paragraph long enough to compare, because Parliament prints
some titles in two wordings.

Prints failed API calls and failing links to stdout, each list under its own
heading, so an outage of our own site doesn't read as a broken Parliament link;
progress goes to stderr. Pauses DELAY seconds before each request, and retries a
failed one once after RETRY_DELAY seconds.

Two made-up report IDs run first, one for each of Parliament's two systems, and
neither may open a report. If one does, or if Parliament's site can't be read,
or if every link fails for the same reason, the cause is likely not the links,
so it prints nothing to stdout and exits 1.

SLUGS checks the reports named, separated by spaces, in place of a sample.
"""

import html
import json
import os
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from functools import partial
from http.client import HTTPException
from typing import NamedTuple
from urllib.error import HTTPError

API_URL = os.environ.get("API_URL", "https://openhansard.sg/api")
SITE_URL = API_URL.removesuffix("/api")
SAMPLE = int(os.environ.get("SAMPLE", "20"))
SLUGS = os.environ.get("SLUGS", "").split()
DELAY = float(os.environ.get("DELAY", "5"))
RETRY_DELAY = float(os.environ.get("RETRY_DELAY", "60"))

PARLIAMENT_TOPIC_URL = "https://sprs.parl.gov.sg/search/getHansardTopic"
NEWER_PAGE = "/sprs3topic"
OLDER_PAGE = "/topic"
MADE_UP_REPORTS = (
    (NEWER_PAGE, "motion-99999999"),
    (OLDER_PAGE, "999_19990101_S0099_T9999"),
)
# The table at the top of an older report. The title keeps the section name before
# it, because an assent to Bills can have no title, and ours is then the section's.
OLDER_HEADER = re.compile(
    r"Sitting Date: (\d{2})-(\d{2})-(\d{4}) (Section Name: .*?)(?: MPs Speaking:|$)"
)
# the most of a title to print, because one with no speakers runs into the text
TITLE_LENGTH = 200
# How much of a paragraph's opening to look for, in letters and digits. Two
# questions to one minister can share their first 40.
OPENING_LENGTH = 80
# our first paragraph can be a line Parliament prints another way
OPENING_PARAGRAPHS = 3
# a failed request, or an answer that is not the JSON we expect
REQUEST_ERRORS = (OSError, HTTPException, ValueError, KeyError)


class ParliamentReport(NamedTuple):
    report_id: str | None
    title: str
    sitting_date: str
    text: str


def fetch(url: str, body: dict | None = None) -> str:
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body else None,
        headers={"User-Agent": "link-check", "Content-Type": "application/json"},
    )
    time.sleep(DELAY)
    with urllib.request.urlopen(request, timeout=30) as response:
        # Parliament's bot filter answers a challenge with 202 instead of the page
        if response.status != 200:
            raise ValueError(f"HTTP {response.status}")
        return response.read().decode()


def retry_once[Result](request: Callable[[], Result]) -> Result:
    try:
        return request()
    except REQUEST_ERRORS:
        time.sleep(RETRY_DELAY)
        return request()


def draw_slugs() -> list[str]:
    """Return the slugs of a random sample of every report in the sitemaps."""
    sitemaps = re.findall(
        r"<loc>([^<]+/sitemap-reports-\d+\.xml)</loc>",
        retry_once(partial(fetch, f"{SITE_URL}/sitemap.xml")),
    )
    slugs = [
        urllib.parse.unquote(html.unescape(slug))
        for sitemap in sitemaps
        for slug in re.findall(
            r"<loc>[^<]+/reports/([^<]+)</loc>", retry_once(partial(fetch, sitemap))
        )
    ]
    print(f"{len(slugs)} reports in the sitemaps", file=sys.stderr)
    return random.sample(slugs, SAMPLE)


def strip_tags(text: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def read_newer_report(answer: dict) -> ParliamentReport | None:
    report = answer.get("resultHTML")
    if not report:
        return None
    day, month, year = report["sittingDate"].split("-")
    return ParliamentReport(
        report_id=report["reportId"].rstrip("#"),
        title=report["title"],
        sitting_date=f"{year}-{month:0>2}-{day:0>2}",
        text=report["content"] or "",
    )


def read_older_report(answer: dict) -> ParliamentReport | None:
    if not answer.get("htmlContent"):
        return None
    text = strip_tags(answer["htmlContent"])
    header = OLDER_HEADER.search(text)
    if not header:
        raise ValueError("the page has no header with a date and title")
    day, month, year, title = header.groups()
    return ParliamentReport(
        report_id=None, title=title, sitting_date=f"{year}-{month}-{day}", text=text
    )


def get_parliament_report(page: str, report_id: str) -> ParliamentReport | None:
    """Return the report Parliament's page would show, or None if it has none."""
    try:
        answer = json.loads(fetch(PARLIAMENT_TOPIC_URL, {"id": report_id}))
    except HTTPError as error:
        # the newer system's answer to an ID it doesn't know
        if error.code == 400:
            return None
        raise
    return READERS[page](answer)


# the two pages a link can open, for reports from 10 September 2012 and before it
READERS = {NEWER_PAGE: read_newer_report, OLDER_PAGE: read_older_report}


def check_made_up_reports() -> None:
    for page, report_id in MADE_UP_REPORTS:
        try:
            report = get_parliament_report(page, report_id)
        except REQUEST_ERRORS as error:
            sys.exit(f"Parliament's site could not be read: {error}")
        if report:
            sys.exit(f"The made-up report {report_id} opened {report.title!r}.")
        print(f"no report for the made-up {report_id}", file=sys.stderr)


def normalise(text: str) -> str:
    return "".join(
        character for character in strip_tags(text).casefold() if character.isalnum()
    )


def get_openings(report: dict) -> list[str]:
    paragraphs = [normalise(speech["transcript"]) for speech in report["speeches"]]
    return [
        paragraph[:OPENING_LENGTH]
        for paragraph in paragraphs
        if len(paragraph) >= OPENING_LENGTH
    ][:OPENING_PARAGRAPHS]


def is_same_text(report: dict, found: ParliamentReport) -> bool:
    openings = get_openings(report)
    if not openings:
        return normalise(report["title"]) in normalise(found.title)
    text = normalise(found.text)
    return any(opening in text for opening in openings)


def compare_reports(
    report: dict, found: ParliamentReport, report_id: str
) -> str | None:
    if (
        found.report_id in (None, report_id)
        and found.sitting_date == report["sitting_date"]
        and is_same_text(report, found)
    ):
        return None
    return (
        f"another report, {found.title[:TITLE_LENGTH]!r}, {found.sitting_date}, "
        f"ID {found.report_id or 'not given'}"
    )


def find_problem(report: dict) -> str | None:
    """Return why the report's link is wrong, or None when it opens the report."""
    fragment = urllib.parse.urlsplit(report["official_record_url"]).fragment
    page, _, query = fragment.partition("?")
    report_id = urllib.parse.parse_qs(query).get("reportid", [""])[0]
    if page not in READERS or not report_id:
        return "the link names no report, so it opens Parliament's search page"
    try:
        found = retry_once(lambda: get_parliament_report(page, report_id))
    except REQUEST_ERRORS as error:
        return f"Parliament's answer could not be read: {error}"
    if found is None:
        return "Parliament's site has no report with this ID"
    return compare_reports(report, found, report_id)


def format_failure(report: dict, problem: str) -> str:
    slug = urllib.parse.quote(report["report_slug"], safe="")
    return (
        f"{report['official_record_url']}\n"
        f"  report: {SITE_URL}/reports/{slug}\n"
        f"  expected: {report['title']!r}, {report['sitting_date']}\n"
        f"  found: {problem}"
    )


def main() -> None:
    check_made_up_reports()
    api_failures, link_failures, problems = [], [], []
    for slug in SLUGS or draw_slugs():
        url = f"{API_URL}/reports/{urllib.parse.quote(slug, safe='')}"
        try:
            report = json.loads(retry_once(partial(fetch, url)))
        except REQUEST_ERRORS as error:
            print(f"API failed {slug}: {error}", file=sys.stderr)
            api_failures.append(f"{url}: {error}")
            continue
        problem = find_problem(report)
        print(
            f"{problem or 'ok'} | {report['sitting_date']} {report['title']} | {slug}",
            file=sys.stderr,
        )
        problems.append(problem)
        if problem:
            link_failures.append(format_failure(report, problem))

    if len(problems) > 1 and problems[0] and len(set(problems)) == 1:
        sys.exit(f"Every link failed alike, so check Parliament's site: {problems[0]}")
    if api_failures:
        print(f"Our API failed twice, {RETRY_DELAY:g} seconds apart:")
        print("\n".join(api_failures))
    if link_failures:
        if api_failures:
            print()
        print("Official Report links that did not open the right report:")
        print("\n".join(link_failures))


if __name__ == "__main__":
    main()
