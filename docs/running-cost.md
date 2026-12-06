# Running cost

I'm Royce, and I run the site. At the end of each quarter, I'll add its running cost and visitor figures here so you can see what it costs for the use it gets. I'll also record how many archive errors I fixed during that quarter.

- Visits come from GoatCounter's statistics for the quarter's dates, minus its events.
- Hosting cost counts only DigitalOcean's charges for the site's app and database over the quarter's three months. I include the GST DigitalOcean charges on those lines. I also add a quarter of the yearly domain fee, converted to US dollars at the exchange rate on the day I paid it. All amounts are in US dollars.
- Cost per 1,000 visits is the hosting cost divided by the visits, times 1,000.
- Errors fixed is the number of rows in `corrections.md` whose Fixed date falls in the quarter.

| Quarter | Visits | Hosting cost (USD) | Cost per 1,000 visits | Errors fixed |
| --- | --- | --- | --- | --- |

To add a row, run `python scripts/quarterly_figures.py 2026-Q4` with the quarter you want, then paste the row it prints at the top of the table. The script's docstring says which tokens it needs.
