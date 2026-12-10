# Running cost

At the end of each quarter, I'll add a row showing what Open Hansard cost to run, how many visits it got, and how many archive errors I fixed. All amounts are in US dollars.

| Quarter | Visits | Hosting cost (USD) | Cost per 1,000 visits | Errors fixed |
| --- | --- | --- | --- | --- |

- **Visits.** GoatCounter's statistics for the quarter's dates, minus its events.
- **Hosting cost (USD).** DigitalOcean's charges for the site's app and database over the quarter's three months (including GST on those lines), plus a quarter of the yearly domain fee converted to US dollars at the exchange rate on the day I paid it.
- **Cost per 1,000 visits.** Hosting cost divided by visits, times 1,000.
- **Errors fixed.** Rows in [corrections.md](corrections.md) whose Fixed date falls in the quarter.

To add a row, run `python scripts/quarterly_figures.py 2026-Q4` with the quarter you want, then paste the printed row at the top of the table. The script's docstring lists the tokens it needs.
