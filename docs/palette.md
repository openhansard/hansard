# Palette

For contributors and reviewers checking where the site's colours and serif font came from, what rules govern derived and party colours, and what contrast limits apply.

Every hex value, source, and derivation lives in `app/src/palette/palette.ts`. `/about/palette` renders every named colour, token, and source credit in both light and dark themes. From `app/`, run:

```bash
pnpm palette    # regenerate app/src/palette.css from app/src/palette/palette.ts
pnpm contrast   # check every WCAG pair and exit 1 on any failure or stale palette.css
```

The current palette comes from the debating chamber in Parliament House and replaced the first palette on 17 October 2026 ([ADR 0005](adr/0005-palette-from-the-chamber.md)), while keeping eight sources from version 1 for states, opened links, focus marks, and white. The superseded version 1 tables, v2 proposals, and full contrast dumps live in the [last full version (`f2841f6d`)](https://github.com/openhansard/hansard/blob/f2841f6d/docs/palette.md).

## Method

1. **Uncommitted chamber sources.** Wikimedia Commons has no openly licensed photo of the current chamber (see `Gaps` in [research.md](palette/research.md)). Official and press sources were checked instead, keeping Parliament's empty-chamber photo from its facilities page plus frames from sitting broadcasts. None has an open licence, so none is committed; each is cited by URL below ([ADR 0005](adr/0005-palette-from-the-chamber.md)).
2. **Sampling.** A script runs PIL k-means (`k = 3`) on a crop box around one object and records each cluster's hex, share of the crop, and OKLCH value, matching the version 1 method (verified against the version 1 gown sample: `#8d0f15` at 44.2% against `#8d0f14` at 44%).
3. **Broadcast rechecks.** Parliament's empty-chamber photo is the primary source because it has even interior light, no people, and no visible mark at its resolution. Broadcast frames serve as rechecks only: studio grading shifts the leather toward mauve (hue 16 against 26) and greys the panelling (C 0.042 against 0.067), so no token takes a broadcast value.
4. **OKLCH derivation.** Derived colours keep their parent's OKLCH hue and adjust lightness (and usually chroma), lowering chroma if the result falls outside sRGB.
5. **Choosing mahogany.** The first chamber draft kept stone walls for the page and panels and changed only the primary and tags. It sat too close to version 1 ("there is hardly any difference"), so three chamber-surface variants were drawn up with timber, leather, and mahogany primaries. Royce chose mahogany on 17 October 2026. Seat leather (`C4`) was turned down because its hue (26) matches the gown red and sits near the PSP and SDP reds; timber was turned down because an orange-brown primary on cream creates the cream, serif, and terracotta look `app/STYLE.md` lists as an AI tell.
6. **November refinements.** [ADR 0005](adr/0005-palette-from-the-chamber.md) records the 7 to 11 November 2026 changes across links, buttons, chips, and focus marks, including Royce's rulings of 8 and 11 November. Two governing code decisions from 11 November sit under "Colour system rules" below: keeping `primary` separate from `primary-rest`, and drawing the focus ring as an outline rather than a box shadow.

Caveats:

- `TheChamber.png` is small (670 by 377 px) and undated, so each crop is a few dozen pixels across.
- The sampled floor carpet reads yellow (C 0.061). The page uses half that chroma (C 0.03) so it reads as cream.
- The panelling sample is the wall behind the Speaker's chair; its shade cluster (`C3`) sits close to the side panelling in the CNA frame.

## Sources

Crop boxes are fractions of the image: `left, top, right, bottom`. Shares are the cluster's share of the crop.

### Debating chamber (17 October 2026)

| Key | Colour | What it is | Source |
| --- | --- | --- | --- |
| C1 | `#6d3e31` | Panelling on the wall behind the Speaker's chair, lit | `TheChamber.png`, box 0.43,0.20,0.60,0.40, 27.9% |
| C2 | `#5b2f24` | Same panelling, mid tone | Same crop, 37.9% |
| C3 | `#4a251b` | Same panelling, in shade | Same crop, 34.1% |
| C4 | `#9a5751` | Leather seat back, left benches, lit (sampled; no token uses it) | `TheChamber.png`, box 0.045,0.63,0.11,0.74, 49.8%. Right benches (0.90,0.64,0.97,0.74) gave `#99514a`, 42.6% |
| C5 | `#a64f17` | Front of the table of the House, lit | `TheChamber.png`, box 0.455,0.66,0.565,0.76, 40.5% |
| C6 | `#fff3c5` | Floor carpet, centre aisle | `TheChamber.png`, box 0.36,0.82,0.62,0.97, 54.5% |

Photos fetched 17 October 2026 and not committed:

- `TheChamber.png`: Parliament of Singapore, "The Chamber" on https://www.parliament.gov.sg/about-us/facilities, image https://cms.parliament.gov.sg/assets/ba94e15b-d7b7-4733-932b-7822b13ea479/TheChamber.png (670 by 377 px, empty chamber, no people).
- MDDI sitting broadcast: https://www.youtube.com/watch?v=vSzKCk0BCXk, frame https://i.ytimg.com/vi/vSzKCk0BCXk/maxresdefault.jpg (1280 by 720 px; Members, the Mace, and the channel logo are outside every crop).
- CNA clip of the Speaker, 2022: https://www.youtube.com/watch?v=hCueuqgesEg, frame https://i.ytimg.com/vi/hCueuqgesEg/maxresdefault.jpg (1280 by 720 px; crops take only the edge panelling and canopy timber above the crest).

Rechecks (no token uses these):

| What | Broadcast value | Source |
| --- | --- | --- |
| Speaker's wall panelling | `#4d312c` (86.0%), `#492e28` (73.0%) | MDDI frame, boxes 0.28,0.17,0.46,0.34 and 0.54,0.17,0.72,0.34 |
| Side panelling beside the chair | `#5b443a` (48.3%), `#5e463e` (41.1%) | CNA frame, boxes 0,0,0.23,0.6 and 0.88,0.17,1,0.9 |
| Seat leather | `#69373b` (50.2%), `#765052` (43.4%) | MDDI frame, boxes 0.72,0.43,0.765,0.53 and 0.08,0.55,0.125,0.65 |
| Table of the House | `#704322` (52.9%) | MDDI frame, box 0.42,0.70,0.61,0.88 |
| Floor carpet | `#f5edc4` (37.0%), `#ebe2ba` (37.0%) | MDDI frame, box 0.33,0.84,0.39,0.93 |

Sampled and not used: the stone beside the Speaker's wall (`#d1b398`, `TheChamber.png` box 0.36,0.10,0.41,0.45) and the side wall (`#898278`, MDDI frame box 0.735,0.08,0.81,0.26), which carried the first draft's page and panels; the red stair carpet (`#a65354`, at the leather's hue); and the timber rail posts (`#853c1c`, within one step of `C5`).

### Retained version 1 sources (13 October 2026)

Eight sources from version 1 still back active tokens (committed photo licences are in [SOURCES.md](palette/sources/SOURCES.md)):

| Key | Colour | What it is | Source |
| --- | --- | --- | --- |
| S6 | `#a68758` | Gown gold lace on the cuff, mid tone | `speaker-ceremonial-gown-01.jpg`, box 0.66,0.56,0.80,0.62, 20% |
| S13 | `#596d2c` | Front lawn, overcast | `parliament-house-2013-02-25.jpg`, box 0.05,0.85,0.45,0.98, 28% |
| S14 | `#7a8c34` | Lawn in direct sun | `parliament-house-2023-01.jpg`, box 0.55,0.55,0.95,0.68, 54% |
| S17 | `#ffffff` | National flag white | Pantone White (Singapore Arms and Flag and National Anthem (Amendment) Rules 2007); sRGB `#FFFFFF` |
| S18 | `#c8102e` | State Crest shield red | `Coat_of_arms_of_Singapore.svg` on Wikimedia Commons, `fill: #c8102e` |
| S19 | `#d8a459` | State Crest gold | Same SVG, `.st544 { fill: #d8a459 }`, most used gold (93 elements) |
| S20 | `#d9a6f4` | Vanda Miss Joaquim petal, lilac | `pc-vanda-miss-joaquim.jpg`, box 0.70,0.33,0.80,0.45, 36.2%, shaded daylight (Track B) |
| S22 | `#85a4c2` | Evening sky above Parliament House | `parliament-house-2010-08-03.jpg`, box 0.0,0.0,0.3,0.22, 42%, sky only (decision 26) |

## Colour system rules

### Named colours and semantic tokens

Every hex is written once in `app/src/palette/palette.ts` as a named colour describing its source (`panelling`, `table-timber`, `floor-carpet`, `crest-red`, `lawn`, `gold-lace`, `sky-blue`, `orchid-lilac`, `flag-white`). Derived colours append their OKLCH lightness times 100 (`panelling-80`, `table-timber-90`). Semantic tokens point at named colours (for example `--primary: var(--panelling)`). Named colours are never registered in `@theme`, so no `bg-panelling` utility exists and components use semantic tokens only.

`/about/palette` displays each named colour, the tokens that use it, and its attribution. Version 1 photo sources show mark-free cropped thumbnails from `app/public/palette-photos/`; chamber sources link to Parliament's page instead.

### Light and dark roles

- **Surfaces and text.** The light theme sets near-black panelling text on cream floor carpet (`floor-carpet-96`, half the sampled carpet's chroma), with white cards and pale timber panels, hover fills, and lines (`table-timber-93` down to `table-timber-83`). The dark theme sets cream carpet text (`floor-carpet-93`) on dark panelling steps (`panelling-20` to `panelling-37`), with chroma raised to 0.03 to 0.04 so it reads as mahogany rather than black.
- **Links and opened links.** Links use mahogany panelling in light (`7.86:1` on the page) and `panelling-80` in dark (`9.55:1`). Against body text they differ by lightness alone (`1.88:1` light, `1.55:1` dark). Opened links use `orchid-lilac-44` and `-80` (`7.4:1` light, `9.3:1` dark), told apart from unopened links by hue.
- **Buttons and checked controls.** Default buttons get lighter under the pointer: resting on `panelling-shade` (`primary-rest`), hovering on `panelling-mid` (`primary-hover`), and pressing on `panelling` (`primary-active`), with a `panelling-80` edge (`primary-rest-border`) in dark mode because the resting fill is `1.36:1` on the dark page. `primary` stays `panelling` for the checkbox, radio, switch, and calendar, because the darker fill would drop the radio dot in the dark appearance menu from `1.84:1` to `1.21:1`.
- **Focus mark.** Focus uses darker crest gold (`crest-gold-58` light, `3.91:1` on the page; `crest-gold-66` dark, `5.74:1`), because raw `crest-gold` is `2.0:1` on the light page (`crest-gold` stays on the mahogany header band as `band-ring` at `3.93:1`). Bordered controls turn their 1 px border gold, hover-underlined links draw their underline in gold, and other controls draw a 1 px outline 2 px outside. The ring is an outline rather than a box shadow, so a link that wraps onto two lines gets one shape around both lines instead of two boxes that cross.
- **Header, chips, highlights, and charts.** The header band and report tags use sampled panelling in light and dark panelling steps in dark. Status chips (`Sitting MP`, `Current`) use derived lawn steps; Budget debate chips use derived gold-lace steps at the same lightnesses; search highlights use `table-timber-83` (light) and `-43` (dark). The Offices chart shades alternating Parliament columns with `floor-carpet-timber-93` (an 80:20 mix of page and separator, the one derived colour that does not keep a single parent's hue) in light and `panelling-25` in dark, with panelling/timber bars clearing at least `4.39:1`.

### Party colours (Seats page only)

The Seats page fills each member's square with their party's colours on the day (Royce's ruling of 7 December 2026; [ADR 0005](adr/0005-palette-from-the-chamber.md)). Party colours appear nowhere else on the site.

- **Shape.** Single-colour parties fill solid; two-colour parties split diagonally from top-left to bottom-right with a 1 px blend across the diagonal so Chrome does not step a hard colour stop unevenly. Squares carry no border, matching a sitting page's Attendance panel.
- **Site-matched palette (9 December 2026, inbox round 153, Draft 1).** Each party keeps its hue family, moved onto the site accents' lightness and chroma (`L 0.40` to `0.60` light, `L 0.56` to `0.86` dark). Parties near a site hue reuse it: crest red for reds, pale sky blue for PAP and SDP white (because white disappears on white cards), sky blue for Workers' Party, table timber for Labour Front, and lawn for Singapore Alliance. Navy halves, UMNO yellow, and the bands of the Singapore Progressive Party, Democratic Party, and United People's Party derive from hues sampled on https://www.sg-elections.com/political-parties.html (fetched 7 December 2026, not committed).
- **One-half contrast rule.** Every square clears 3:1 on the card through at least one half, and `pnpm contrast` enforces that for split squares. Three light halves sit below 3:1 (`party-pap` and `party-sdp-bottom-left` white at `1.63:1`, UMNO yellow at `1.61:1`) because white and yellow cannot hit 3:1 on white cards and still read as white or yellow. In dark mode, PAP blue (`2.61:1`) stays darker than Workers' Party blue so the two remain distinct (Royce's ruling of 9 December 2026). The paired half of each clears at least `5.2:1`.
- **Non-party squares.** Independents, officials, and Nominated Members take `chamber-no-party` (text colour). A non-party Speaker chosen from outside the House takes `chamber-speaker` (Speaker's gown gold lace, `S6`).

## Contrast

Minimums checked by `pnpm contrast` from `app/`:

- **4.5:1** for text (WCAG 2.2 AA SC 1.4.3).
- **3:1** for control borders (`border`, `input`), focus rings, header/status/budget edges, chart bars, vote/attendance squares, and Seats squares (SC 1.4.11; split Seats squares pass if at least one half clears 3:1 on the card).
- **No minimum** for `separator` (decorative lines) and `overlay` (dialog scrim, where `bg-overlay/60` is the one opacity tint `app/STYLE.md` allows). `pnpm contrast` checks only that both exist in light and dark themes.

## Gold Absent squares

A sitting page shows each absent member as a square in the Absent row. A hollow square (card fill with a `muted-foreground` border) is an absent member with no printed permission. A gold square (`attendance-leave`, `#a06f1e` light and `#d8a459` dark) is an absent member whose permission the record prints for that sitting; tapping or hovering opens the printed permission note. No word marks the square as permitted. Decided on 6 December 2026, with two limits recorded on 7 December 2026:

- **Colour alone tells the squares apart.** A hollow square and a gold square differ only in fill, not shape, size, or text (WCAG 2.2 SC 1.4.1). A reader who cannot distinguish the fills learns who had permission only by tapping each square or reading the screen-reader text in the row's names list. Passing 3:1 contrast makes the square visible, not a second signal.
- **Print drops the squares, bars, and permission sentence.** The squares and chart bars are CSS backgrounds, which browsers omit in print by default (nothing in `app/src` sets `print-color-adjust`), and the permission sentence is `sr-only`. A printed sitting page shows the names lists open without squares or permission marks, and a printed person or ministry page shows the chart frame without bars. This follows from default browser print behaviour and has not been test-printed.

## Serif

**Source Serif 4** is used for headings and Hansard text, with **Inter** for the interface.

- **Body legibility.** Transitional serif with even texture, open counters, moderate x-height, and an optical size axis (`8` to `60`) that gives a sturdier text cut at 16 to 18 px and a finer display cut for headings from one family.
- **True italic.** Served as its own file rather than a slanted roman, which matters because Hansard sets procedural notes ("Question put, and agreed to.") in italic.
- **Figures.** Served from Fontsource packages with tabular and proportional figures (`tnum`, `pnum`) and fractions. Old-style figures (`onum`) are stripped from every candidate Google Fonts serves (Source Serif 4, Literata, Newsreader, Spectral, EB Garamond, Crimson Pro, Fraunces); lining tabular figures suit column numbers, dates, and vote counts.
- **Weights and pairing.** Variable weight axis (`200` to `900`; the app uses `400` to `700`, roman and italic). Shares plain modern proportions with Inter, reading like a printed official report without imitating old books (Garamond, Caslon) or turning expressive (Fraunces).
- **Alternatives rejected.** Literata (runner-up) has the same axes, true italic, and tabular figures, but its heavier wedge serifs read like a novel and sit less quietly beside Inter. Newsreader lacked fractions and `locl` from Google and ran tight at text sizes; Crimson Pro and EB Garamond had small x-heights at 16 px; Spectral lacked an optical size axis.

Loaded via Fontsource in `app/src/main.tsx` (`@fontsource-variable/inter/wght.css`, `@fontsource-variable/source-serif-4/opsz.css`, `@fontsource-variable/source-serif-4/opsz-italic.css`, and `@fontsource/noto-sans-tamil/400.css`). In `app/src/index.css`, `--font-serif` is `'Source Serif 4 Variable', ui-serif, Georgia, serif` and `--font-sans` is `'Inter Variable', 'Noto Sans Tamil', ui-sans-serif, system-ui, sans-serif`.

## Identity marks

The palette takes colours only. Crest red and crest gold are hex values read from the crest's published SVG; the State Crest, Lion Head symbol, Mace image, Parliament logo, and "A Singapore Government Agency Website" masthead never appear in the app. The header is a plain Source Serif 4 wordmark, and every page footer reads "Not an official Parliament site." See [ADR 0002](adr/0002-no-government-identity-marks.md).
