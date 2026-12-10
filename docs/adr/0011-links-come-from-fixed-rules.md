# 0011. Links between records come from fixed rules

Every link between records comes from a fixed rule, so the same data produces the same links on every run and anyone can reproduce and check them. Similarity scores, fuzzy search, and AI matching may not make a link.

Researchers cite this archive, so links must be reproducible. Research in November 2026 found peer sites using language models to connect records, and the scraper's own Act links already accepted title pairs at 0.85 similarity or more. On 9 November 2026 Royce ruled "for now" that every link comes from one of three kinds of fixed rule, and changing this requires a new ADR:

1. A citation or identifier the record prints.
2. An exact comparison after a fixed clean-up (ignoring case and punctuation, or comparing the same words in any order). On 11 December 2026 Royce added that a name of two words or more may link to a Member when exactly one Member on the sitting's attendance list has a name that holds every word of the printed name. The vote list reader already links division and recorded-dissent names this way. From 11 December 2026, leave names do too.
3. A hand-kept list mapping one known misprint to one spelling (such as `AMANDMENT` to `AMENDMENT` or `Gob Keng Swee` to `Goh Keng Swee`), or one printed office title to its ministry. On 9 December 2026 Royce added that a hand-kept entry may also map a printed heading, such as `APPENDIX - ABORTION BILL`, to the one Bill the record names, when the entry cites the report.

A rule makes a link only when it finds exactly one target. Certain rules ship first; a looser rule ships only after samples drawn by decade and report type show no wrong links. Although a similarity score gives the same answer each time, nobody can say why 0.85 passes a pair and 0.84 fails it, whereas an entry on a hand-kept list can be read and argued with. AI may check links under ADR 0009 and flag problems, but may never create a link or clear a flag. Hand-kept lists change only the matching key, so the site still shows what the record prints (ADR 0006).

The cost is that a link a fuzzy matcher would have found stays missing until someone adds a rule or list entry, and the lists require upkeep. Eight Act links made by the similarity score on 5 November 2026 stay until they move to the hand-kept list.
