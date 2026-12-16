#!/usr/bin/env python3
"""Recount the names left off the Organisations page and write a GitHub issue body.

Asks the public API how many reports each name with listed = no is now in, and
compares the Government Directory's statutory boards with our names. Prints the
issue body in Markdown to stdout and progress to stderr. Changes no file. Pauses
DELAY seconds before each API call, and retries a failed call once after
RETRY_DELAY seconds.

Two control counts run first: a made-up name must be in no report, and a listed
name must be in some. If either is wrong, or can't be counted, the counts mean
nothing, so it prints nothing to stdout and exits 1.

LIMIT counts only the first LIMIT names left off, and CSV reads another file,
for testing.
"""

import csv
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from http.client import HTTPException
from pathlib import Path

API_URL = os.environ.get("API_URL", "https://openhansard.sg/api")
SITE_URL = API_URL.removesuffix("/api")
CSV_PATH = os.environ.get(
    "CSV", Path(__file__).resolve().parent.parent / "api/data/organisations.csv"
)
LIMIT = int(os.environ["LIMIT"]) if os.environ.get("LIMIT") else None
DELAY = float(os.environ.get("DELAY", "5"))
RETRY_DELAY = float(os.environ.get("RETRY_DELAY", "60"))
MADE_UP_SEARCH = os.environ.get("MADE_UP_SEARCH", '"Zorvanthian Quillfeather Board"')
LISTED_SEARCH = os.environ.get(
    "LISTED_SEARCH", '"HDB" OR "Housing and Development Board"'
)
DIRECTORY_URL = os.environ.get(
    "DIRECTORY_URL", "https://www.sgdi.gov.sg/statutory-boards"
)

# the number of reports that lists an organisation, set in ADR 0016
THRESHOLD = 50
# the API's total_count stops here
MAX_COUNT = 1_000
UNDER_THRESHOLD_REASON = f"named in fewer than {THRESHOLD} reports"
# the directory had 64 boards on 16 December 2026, so far fewer means the page changed
MIN_BOARDS = 40
BOARD_PATTERN = re.compile(
    r"""<a href=['"][^'"]*/statutory-boards/[^'"/]+['"]>([^<]+)</a>"""
)
# a failed request, or an answer that is not the JSON we expect
COUNT_ERRORS = (OSError, HTTPException, ValueError, KeyError)
REPOSITORY_URL = "https://github.com/openhansard/hansard/blob/master"


def fetch(url: str) -> str:
    request = urllib.request.Request(
        url, headers={"User-Agent": "organisations-recount"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode()


def count_reports(search: str, date_from: str = "", date_to: str = "") -> int:
    params = {"q": search, "page_size": 1, "date_from": date_from, "date_to": date_to}
    query = urllib.parse.urlencode(
        {key: value for key, value in params.items() if value}
    )
    url = f"{API_URL}/search/report-matches?{query}"
    time.sleep(DELAY)
    try:
        return json.loads(fetch(url))["total_count"]
    except COUNT_ERRORS:
        time.sleep(RETRY_DELAY)
        return json.loads(fetch(url))["total_count"]


def check_controls() -> None:
    for label, search, must_be_zero in (
        ("The made-up name", MADE_UP_SEARCH, True),
        ("The listed name", LISTED_SEARCH, False),
    ):
        try:
            count = count_reports(search)
        except COUNT_ERRORS as error:
            sys.exit(f"{label} {search} could not be counted: {error}")
        print(f"{count} {label.lower()} {search}", file=sys.stderr)
        if (count == 0) != must_be_zero:
            expected = "0" if must_be_zero else "more than 0"
            sys.exit(f"{label} {search} is in {count} reports, expected {expected}.")


def normalise_name(name: str) -> str:
    name = name.lower().replace("&", " and ")
    name = re.sub(r"['’]", "", name)
    return " ".join(re.sub(r"[\W_]+", " ", name).split()).removeprefix("the ")


def get_unknown_boards(rows: list[dict]) -> list[str]:
    """Return the directory's statutory boards that match no name we hold."""
    boards = [
        " ".join(html.unescape(board).split())
        for board in BOARD_PATTERN.findall(fetch(DIRECTORY_URL))
    ]
    print(f"{len(boards)} statutory boards in the directory", file=sys.stderr)
    if len(boards) < MIN_BOARDS:
        raise ValueError(f"the page gave only {len(boards)} boards")
    known = {
        normalise_name(name)
        for row in rows
        for name in [row["name"], *row["other_names"].split(";")]
    }
    # the directory ends each name with its short form in brackets
    return [
        board
        for board in boards
        if normalise_name(re.sub(r"\s*\([^()]*\)$", "", board)) not in known
    ]


def get_search_url(row: dict) -> str:
    params = {
        "q": row["search"],
        "from": row["date_from"],
        "to": row["date_to"],
        "tab": "reports",
    }
    query = urllib.parse.urlencode(
        {key: value for key, value in params.items() if value}
    )
    return f"{SITE_URL}/search?{query}"


def format_name(row: dict, count: int) -> str:
    reports = f"{MAX_COUNT:,} or more" if count >= MAX_COUNT else f"{count:,}"
    return (
        f"- {row['name']}: {reports} reports ([see the search]({get_search_url(row)}))"
    )


def format_section(title: str, note: str, lines: list[str]) -> str:
    body = [note, "", *lines] if lines else ["None"]
    return "\n".join([f"## {title}", "", *body, ""])


def get_count_lines(rows: list[dict]) -> tuple[list[str], list[str], list[str]]:
    """Return lines for names now listable, names off for another reason, and failures."""
    under_threshold, other_reason, failures = [], [], []
    for number, row in enumerate(rows, start=1):
        try:
            count = count_reports(row["search"], row["date_from"], row["date_to"])
        except COUNT_ERRORS as error:
            print(f"{number}/{len(rows)} failed {row['name']}", file=sys.stderr)
            failures.append(f"- {row['name']}: {error}")
            continue
        print(f"{number}/{len(rows)} {count} {row['name']}", file=sys.stderr)
        if count < THRESHOLD:
            continue
        if row["reason"] == UNDER_THRESHOLD_REASON:
            under_threshold.append(format_name(row, count))
        else:
            other_reason.append(
                f"{format_name(row, count)}. Off because {row['reason']}"
            )
    return under_threshold, other_reason, failures


def format_boards_section(rows: list[dict]) -> str:
    title = "Statutory boards we don't have"
    try:
        boards = get_unknown_boards(rows)
    except (OSError, HTTPException, ValueError) as error:
        return format_section(
            title,
            f"**The check did not run.** Compare the [Government Directory]"
            f"({DIRECTORY_URL}) with our file by hand, or run this job again.",
            [f"- {error}"],
        )
    return format_section(
        title,
        f"In the [Government Directory]({DIRECTORY_URL}) but matching no name in "
        "our file. A board here may be one we hold under another spelling. If so, "
        "add the directory's spelling to that row's `other_names`. If not, add a "
        "row for it.",
        [f"- {board}" for board in boards],
    )


def format_introduction(counted: int, left_off: int) -> str:
    run_url = os.environ.get("RUN_URL")
    run_log = f" ([run log]({run_url}))" if run_url else ""
    return (
        f"The [Organisations page]({SITE_URL}/organisations) lists organisations "
        "tied to the Government that Parliament has named. One reason to leave a "
        f"name off is that it is in fewer than {THRESHOLD} reports. This job counted "
        f"{counted} of the {left_off} names left off{run_log}. It changed nothing.\n\n"
        "## What to do\n\n"
        "The names and their searches are in [api/data/organisations.csv]"
        f"({REPOSITORY_URL}/api/data/organisations.csv). The rule for who is listed "
        f"is [ADR 0016]({REPOSITORY_URL}/docs/adr/0016-who-the-organisations-page-lists.md). "
        "For each name in the first section below:\n\n"
        "1. Check its tie to the Government, as ADR 0016 defines it.\n"
        "2. Check the ministry it sits under (`heading`).\n"
        "3. Check its years (`first_year`, `last_year`).\n"
        "4. Open its search and check that the reports are about this organisation, "
        "not another meaning of the same words.\n"
        "5. If all four hold, set `listed` to `yes` and empty `reason`. If one does "
        "not, leave `listed` as `no` and write why in `reason`.\n\n"
        "A push to `master` puts the change on the page. Close this issue when "
        "every name below is dealt with.\n"
    )


def main() -> None:
    with open(CSV_PATH, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    left_off = [row for row in rows if row["listed"] == "no"]
    selected = left_off[:LIMIT]

    check_controls()
    under_threshold, other_reason, failures = get_count_lines(selected)
    sections = [
        format_introduction(len(selected) - len(failures), len(left_off)),
        format_section(
            f"Now in {THRESHOLD} or more reports",
            f"Left off for being in fewer than {THRESHOLD}.",
            under_threshold,
        ),
        format_section(
            f"In {THRESHOLD} or more reports but off for another reason",
            "Nothing to do unless the reason no longer holds.",
            other_reason,
        ),
        format_boards_section(rows),
        format_section(
            "Counts that failed",
            "These were not counted, so any of them may have reached "
            f"{THRESHOLD}. Run the job again, or search for them by hand.",
            failures,
        ),
    ]
    print("\n".join(sections), end="")


if __name__ == "__main__":
    main()
