# 0017. Quoted initials match capitals

On 16 December 2026 Royce ruled that initials in quotes should match capitals only. A test later that day led to a narrower rule. Only one word of two to five letters, all typed in capitals and alone in quotes, matches capitals only. `#IPOS` reads the same as `"IPOS"`. Everything else in quotes ignores capitals, including `"GST voucher"`, `"carbon tax"`, `"LEE KUAN YEW"`, `"8 PM"`, and `"CPF LIFE"`. So does every search without quotes.

The Organisations page links each name to a search. Royce reported that `"IPOS"` found IPOs, shares sold to the public, alongside the Intellectual Property Office of Singapore. Quotes let readers ask for initials as printed. Lexis is the closest precedent, with `allcaps(AIDS)`.

Four alternatives were turned down:

1. Matching capitals for all quoted text. Of 78 sampled paragraphs holding "fair consideration framework", 77 print it only as Fair Consideration Framework. A reader typing small letters would lose them.
2. Matching capitals for initials without quotes. Search engines ignore capitals. Google says "A search for New York Times is the same as a search for new york times". Someone typing TAX would lose most results without knowing why.
3. A limit above five letters. Nine of 59 sampled paragraphs print Mindef for MINDEF.
4. Matching capitals for initials inside longer quoted text. A test showed that `"LEE KUAN YEW"` would find nothing because the record prints Lee Kuan Yew. On 16 December 2026, that search on the live site found over 1,000 results. The first 10 print Lee Kuan Yew or lee kuan yew. Singapore documents often print a surname in capitals, so readers paste names that way.

The costs remain. Initials with two meanings in capitals still mix: PDF finds both the People's Defence Force and the file format. A common word typed as quoted capitals, such as `"CASE"`, is slow because search must read every paragraph holding "case" in any form.

Beside a distance connector, the index checks word positions without capitals. So `shares NOT /3 "IPOS"` still leaves out a paragraph with "shares in IPOs".
