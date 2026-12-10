Open Hansard is a site for browsing Singapore Parliament's Hansard records. This is not an official Parliament site.

The read-only API at `https://openhansard.sg/api` returns JSON. You need no key or sign-up.

### The data

The site returns text as the record prints it, without corrections. Its notes sit beside the text. No count sets members or parties side by side, and no list orders them by a count.

The site offers no bulk download and does not publish its database. You can build your own copy with the [scraper's setup instructions](https://github.com/openhansard/hansard-scraper#setup).

### Example requests

A person's id is the number in their page address, so `https://openhansard.sg/people/255-gan-kim-yong` is person 255. These requests read that person, search their paragraphs for healthcare, and read a report the search returns, a written answer of 9 January 2017:

```sh
curl 'https://openhansard.sg/api/people/255'
curl 'https://openhansard.sg/api/search/speeches?q=healthcare&person_id=255'
curl 'https://openhansard.sg/api/reports/written-answer-3311'
```

Each result carries its `report_slug`, `ordinal`, and `anchor`. Every report carries `official_record_url`, Parliament's own copy, which opens in a browser but gives a script an empty page.

### Terms

[Terms on Coverage](https://openhansard.sg/about/coverage#terms) defines report, sitting, paragraph, person, and membership. There a speech is one or more paragraphs by one person. In API names (`speeches`, `speech_count`, `/search/speeches`) it is one paragraph, so `speech_count` counts paragraphs. A person's reports include those where they asked or answered a written question. `transcript` holds Markdown. `snippet` wraps matched words in `<mark>` tags. `speaker_label` is the name or role as printed. `person_name` is the linked person's stored name, and `person_id` is null when none is linked.

### Identifiers and corrections

Report slugs and person ids do not change. Some slugs up to 2012 contain `#`, so percent-encode the whole slug in a path (`#` becomes `%23`). A report removed as a duplicate answers with the kept report and its `report_slug`, so store the slug an answer returns. A person id removed in a merge answers 404, and a taken-down report 410. A paragraph's `ordinal` can change on a rebuild, so `GET /reports/{report_slug}` takes `s` (the ordinal) and `q` (the anchor, its first eight words) and checks both. The API is not versioned. Fields and endpoints can change, and a correction can change any record or count.

### Limits

Scripts and crawlers may read the site and its API at one request per second or slower, counted across all of a person's or organisation's scripts. Send a User-Agent header saying who runs the script and how to reach them ([Policies](https://openhansard.sg/about/policies#access)).

Search allows 30 searches a minute per IP address across speeches, report titles, and matched words in reports, and returns 429 above that or when too many searches run at once. Wait a moment and retry in either case. A search past the time limit returns 503 with `search.timed_out` and times out again unchanged, so narrow it: fewer alternatives, a filter, or a date range.

The server may answer the same request within an hour from a cache.

### Errors

Errors from the API's own checks return a JSON `detail` object containing a stable `error_code` and a `message`, with codes listed by status under each endpoint. A type or range check (a word where a number goes, `page` above 50 on a search) returns 422 with `detail` as a list of objects instead.

### MCP

Add `https://openhansard.sg/api/mcp` to an MCP client using Streamable HTTP, without login. The server searches speeches and report titles and reads reports, people, and Acts. Each answer includes the openhansard.sg address of what it returns.

[Terms and privacy](https://openhansard.sg/about/policies) · [Report record errors](https://github.com/openhansard/hansard/issues) · [Contact](mailto:contact@openhansard.sg)
