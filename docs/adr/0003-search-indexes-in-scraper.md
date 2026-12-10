# 0003. Search indexes live in the scraper

Search uses Postgres full-text search, and the scraper owns every search index as an Alembic migration. Because ADR 0001 keeps the API read-only, the API only queries those indexes. If a feature needs an index the scraper lacks, the scraper adds it first; the API never works around a missing index with a slower query.

When search was designed, the scraper database had no `tsvector` or trigram index and no index on `speech.report_id`. Its search migrations began with a GIN index over a `tsvector` of speech text and report title, plus a B-tree index on `speech.report_id`.

A separate search engine such as Meilisearch or Typesense, fed by an indexer in this repo, was rejected. It would add typo tolerance and facets, but it requires a second datastore rebuilt every time the scraper re-parses speeches. Because the scraper re-parses often, that cost outweighs the gain.

Note, 9 December 2026. Royce put report-level ranking in scope: a search that ranks whole reports by how many typed words they hold, weighted to titles and adjusted for report length. Postgres stays the engine, the scraper owns its index, and no second datastore is added.
