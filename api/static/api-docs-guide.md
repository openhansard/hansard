Read-only JSON API for Singapore Parliament's Hansard records. No API key is needed. This is not an official Parliament site.

- **Base URL:** `https://openhansard.sg/api`.
- **Rate limits:** At most 1 request per second across all of your scripts, with an identifying `User-Agent` header ([Policies](https://openhansard.sg/about/policies#access)). Search allows 30 requests per minute per IP address (`429`). Responses may be cached for up to 1 hour.
- **Conventions:** `speeches` and `speech_count` refer to single paragraphs. `transcript` is Markdown, and `snippet` wraps matched words in `<mark>` tags. Pre-2012 `report_slug` values can contain `#`, so percent-encode slugs (`%23`).
- **Stability:** Unversioned. Fields, records, and counts can change on corrections. Taken-down reports return `410`, and merged `person_id` values return `404`.
- **MCP:** `https://openhansard.sg/api/mcp` (Streamable HTTP, no login).

[Terms and privacy](https://openhansard.sg/about/policies) · [Definitions](https://openhansard.sg/about/coverage#terms) · [Scraper](https://github.com/openhansard/hansard-scraper#setup) · [Report record errors](https://github.com/openhansard/hansard/issues) · [Contact](mailto:contact@openhansard.sg)
