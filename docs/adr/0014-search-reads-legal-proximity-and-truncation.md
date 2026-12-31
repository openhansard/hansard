# 0014. Search reads legal proximity and truncation shorthand

Search reads Westlaw and Lexis proximity and truncation shorthand, and where Westlaw, Lexis, and LawNet disagree, the rule a Singapore lawyer learned wins. Royce made this ruling on 29 November 2026 (`plans/search-proximity-truncation-brief.md`), and this ADR is accepted and built.

Lawyers and law students are the site's lead readers, and they search using case-law platform syntax. Until November 2026, search supported ADR 0010's same-paragraph connectors and exclusions but not proximity or truncation: `law /3 order` searched for the word "3", `law w/3 order` and `hawker +p rent` found nothing, `trust NOT w/5 charitable` returned the opposite of what Lexis means, and `crim!` searched for "crim" alone.

The shorthand rules are:

- A space stays `AND`, as on LawNet and Westlaw International.
- `/n`, `w/n`, `near/n`, and `NEAR/n` match up to `n` words between terms in either order; `+n`, `pre/n`, and `onear/n` require the order typed.
- Plain `NEAR` means within 10 words (LawNet's default), `/s` means within 25 words, `/p` means same paragraph, and any distance above 25 reads as same paragraph.
- `!` and trailing `*` match any ending, `*` inside a word matches any letters, and `?` matches one letter, each after at least 3 letters.

Two alternatives were rejected. Exact Postgres word positions miss "Government's policy" for `government +1 policy` because Postgres stores the possessive "s" as its own word, so distance allows one extra position. A prefix search on stored stems misses all 57 "negligen" paragraphs in a 5% sample because "negligence" is stored as `neglig`, so wildcard words use an index prefilter confirmed by a regex on the printed text, as quoted words already do. No scraper column or index is added (ADR 0003).

The costs are results one word wider than Lexis gives, a per-row text check that grows with short roots, no exact distance beyond 25 words, and US Westlaw users finding fewer results than they expect because their space means `OR`.

## Amendment, 30 Nov 2026

**The prefilter.** A wildcard word's prefilter combines its root as a prefix with each leading part of the root (from 3 letters up to one letter short of the root) as a whole word; if a part equals the root's English stem, it becomes that stem's prefix so `negligen!` reaches stored `neglig`. The root itself is never added as a whole word because of a bug in `rum` 1.3: when one index query holds a word both as a prefix and as a whole word, `rum` drops or adds rows (`con! OR con` returned 564 paragraphs through the index against 391,638 from a table scan).

**The rum guard.** Because a reader can trigger the same clash across terms (such as `crim! OR crim` or `con! -con`), whenever a wildcard sits beside another term, the index searches positive terms with each wildcard root's whole word widened to its prefix, and each matching row is checked against the real query outside the index. With this guard, `con! OR con` returns all 391,638 paragraphs; counting all of them took 1.4 to 1.7 seconds on the desktop copy on 30 November 2026, and live searches stop counting at 1,000 matches.

**Royce's rulings of 30 November 2026.**

- An exclusion before any connector leaves out the whole linked unit up to the next space. This holds for same-paragraph connectors too (`/p`, `w/p`, `+p`, `pre/p`, `&`, and connectors above 25 words), so a same-paragraph connector extends the unit: `tax % income /p rate` finds paragraphs with `tax` that do not hold both `income` and `rate` (`rate` is not required), while `tax % income /p rate duty` still requires `duty`.
- An excluded bracket or an `OR` before a connector has no reading and returns 422 `search.connector_without_operand` (including `-(law OR legal) /p order`).
- A wildcard word under a negation, as the operand of a negated connector or inside an excluded unit (such as `house NOT w/5 housing!`), returns 422 `search.wildcard_in_negated_proximity`, because the prefilter's width would drop paragraphs the reader meant to keep.
- A wildcard word starts after, and ends before, any non-alphanumeric character. A hyphen therefore starts and ends a word (`employ!` finds "re-employment", and `organi?ation` finds "organisation-wide"), while a word ending in a mark has no end so `crim!` matches as before. Quoted words keep exact-form boundaries.

## Amendment, 31 December 2026

**A prefix stays off rum.** rum 1.3.15 can crash the whole database on a prefix. When the prefix takes in common words, it keeps a pointer into an index page after letting the page go, and reads through it. On a restore of the 27 December backup with a 16 MB page cache, `com* /p hou*` by relevance in the 14th Parliament, sent through the API after other wildcard searches, ended the server with a segfault in `rum.so`. A count of eight common prefixes forced through `ix_speech_transcript_tsv_rum` did the same on each of two fresh starts. At 128 MB the same fault showed as `compressed pglz data is corrupt`.

A tsquery that may hold a prefix is now written `@@@`, Postgres's older name for `@@`. No rum index serves it, so Postgres reads `ix_speech_transcript_tsv`, the GIN index. The rum guard of 30 November is gone, because the GIN index has no fault with a word held both as a prefix and whole.

Read from the GIN index alone, two kinds of search would have got much slower, so they are read differently.

- A wildcard with a date or a Parliament filters on the report's date, which is the speech's own on every row. A date on the speech made Postgres read the whole rum date index for the date alone, about 0.8 s a statement.
- A wildcard beside a distance or a left-out word asks the index for each positive word once and checks the whole query row by row. A left-out word needs this because a stop word beside it leaves only the exclusion (`the -housing -tax*`), which nearly every row passes. A distance repeats both words for every gap and order, and GIN reads every copy of a prefix, about 3 s a statement for `con! /3 pro!`.

