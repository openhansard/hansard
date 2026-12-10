# When to upgrade the database

Look at upgrading from the 2 GiB, one shared vCPU plan to a 2 vCPU plan when any one of the triggers below holds for two weeks in a row.

## Triggers

| Signal | Threshold | Where to read it |
| --- | --- | --- |
| Searches refused with `search.busy` | More than 1% of searches, on 3 or more days a week | GoatCounter: visitors to the `search-busy` event against visitors to `/search` |
| Speech search p95 on normal traffic, seat searches left out | More than 3 s | The request log, or a re-run of the load test |
| Database CPU at peak hours | More than 70% for over an hour a day | DigitalOcean console, Databases, Insights |
| "Too many connections" errors | Any | The web container's logs |
| Database disk | More than 80% of the plan's disk | DigitalOcean console |

## Before upgrading

Work in this order, moving to the next step only when the one before it has run out:

1. Fix the slow query. The seat filter is the example: 4% of searches took 44 to 46% of search time until its rewrite.
2. Cache what repeats.
3. Upgrade the plan.

## Which plan

The bottleneck is the one shared vCPU, not memory. A 1 vCPU plan with more memory leaves search about where it is; the next plan worth paying for has 2 vCPUs. Check DigitalOcean's current prices first.

## Alerts

DigitalOcean emails when the CPU and disk triggers trip, so those two need no regular check. Set them up once:

1. In the DigitalOcean console, open Databases, select the cluster, open the Insights tab, and click Manage Alert Policies.
2. New clusters come with CPU, memory, and disk policies at 90%. Edit the CPU one, or create a new one under Create alert policy: CPU, is above, 70%, over 1hr.
3. Do the same for disk: Disk Utilization, is above, 80%, over 1hr.
4. Leave the memory policy at 90%; memory isn't a trigger because the limit is the one shared vCPU.
5. Under Send alerts via, pick email (sent to the account's email address).

One alert means start watching, not upgrade. Check `search.busy` in GoatCounter about once a week once publicity brings visitors.

Production runs DigitalOcean managed Postgres on one shared vCPU. The cluster is on the 2 GiB plan, and `SHOW max_connections` returns 50 (checked 11 December 2026). On 29 October 2026, on the 1 GiB plan, `SHOW max_connections` returned 25; DigitalOcean reserved 3, leaving 22 for the apps. The 29 October load test ([required-indexes.md](required-indexes.md)) kept the search limit at three at once, because speech search was already past 3 seconds at p95 on production with two at once.
