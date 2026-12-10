Open Hansard is a site for browsing Singapore Parliament's Hansard records. This is not an official Parliament site.

The read-only API at `https://openhansard.sg/api` returns JSON. You need no key or sign-up.

### The data

The site returns text as the record prints it, without corrections. Its notes sit beside the text. Counts cover only one item: one report, sitting, division, or person. The data includes no party comparisons or rankings of people by count.

The site offers no bulk download and does not publish its database. You can build your own copy with the [scraper's setup instructions](https://github.com/openhansard/hansard-scraper#setup).

### Example requests

These three requests search Gan Kim Yong's speeches for healthcare, read his person record, and read a report:

```sh
curl 'https://openhansard.sg/api/search/speeches?q=healthcare&person_id=255'
curl 'https://openhansard.sg/api/people/255'
curl 'https://openhansard.sg/api/reports/written-answer-na-25767'
```

### Search limits

Search allows 30 searches a minute per IP address across speeches, report titles, and matched words in reports. The server returns status 429 above this limit or when too many searches run at once. Wait a moment and retry in either case.

The server may answer the same request within an hour from a cache.

### Errors

Errors from the API's own checks return a JSON `detail` object containing a stable `error_code` and a `message`, with codes listed by status under each endpoint in the reference.

### MCP

Add `https://openhansard.sg/api/mcp` to an MCP client using Streamable HTTP, without login. The server searches speeches and report titles and reads reports, people, and Acts. Each answer includes the openhansard.sg address of what it returns.

[Terms and privacy](https://openhansard.sg/about/policies) · [Report record errors](https://github.com/openhansard/hansard/issues) · [Contact](mailto:contact@openhansard.sg)
