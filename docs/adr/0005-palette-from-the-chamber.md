# 0005. Palette from the debating chamber

As this decision stands today, after the amendments below:

- **Site palette.** Sampled from Parliament's debating chamber: cream floor carpet for the page, table timber for panels and search highlights, mahogany panelling for the header band, tags, light links, and dark-mode base (pale panelling step for dark links; darkest panelling for default buttons, lightening on hover and press), orchid lilac for opened links, darker crest gold for focus marks and hover underlines, and first-palette sources for states (crest, lawn, gold lace, evening sky, and orchid). `app/src/palette/palette.ts` holds the hex values, and `pnpm contrast` runs the contrast checks.
- **Source licences.** No openly licensed photo of the current chamber exists, so source photos stay out of the repo and are cited by URL in `docs/palette.md`. Adding a chamber photo requires a licence first.
- **Party colours and insignia.** ADR 0002 bars official marks, and no Mace is drawn anywhere on the site. Party colours appear only on the Seats page, tuned to the site's accent lightness and chroma, and on no other page, tag, chip, link, or chart.

The first palette came from the outside of Parliament House, the Speaker's gown, and the former chamber in the Old Parliament House. Because most people know Parliament from the debating chamber on news and sitting broadcasts, on 17 Oct 2026 Royce replaced it with colours sampled from the current chamber. Originally, mahogany panelling behind the Speaker's chair was primary, floor carpet cream was the page, table timber was panels, seat leather was tags, and dark mode sat on the panelling; states, the search highlight, and flag white kept their first-palette sources. The two loudest chamber colours were rejected for primary: seat leather shares the gown red's hue (near PSP and SDP reds), and orange timber on cream creates the cream, serif, and terracotta look that `app/STYLE.md` marks as an AI tell.

Because no openly licensed photo of the current chamber exists, this palette breaks the first palette's rule that every source photo has an open licence and lives in the repo. Samples come from Parliament's empty-chamber photo, rechecked against broadcast frames. `docs/palette.md` cites each URL and crop box. The palette page linked to the photo instead of embedding it. ADR 0002 still applies (colours only, no crest, Mace, or official mark), and adding any chamber photo needs a licence first.

## Amendment, 7 Nov 2026

Gold lace from the Speaker's gown replaced mahogany as primary for links, buttons, and the focus ring, because mahogany links differed from body text only by lightness while gold also differed by hue (hue 77 sits about 35 degrees from terracotta, keeping the site out of the terracotta cluster). Mahogany moved to the header band and solid tags (white text in light mode, cream in dark), list tags became pale bordered chips, pale lawn green marked status chips such as Sitting MP, and the seat leather token was deleted.

## Amendment, 8 Nov 2026

Gold lace was retired as primary because it sat too close to surrounding browns and read as out of place, and blue is the colour readers already take for a link. Links and the focus ring moved to evening sky blue, opened links to orchid lilac, and buttons returned to mahogany panelling (with a light edge in dark mode). The search highlight moved from lilac to pale table timber so lilac means only an opened link.

## Amendment, 11 Nov 2026

Links returned to mahogany panelling in light mode and its pale step in dark mode because Royce found sky blue ugly among the browns. Opened links stayed orchid lilac. This reintroduces the 7 Nov cost: links differ from body text by lightness alone (1.88:1 in light mode, 1.55:1 in dark). The focus ring stayed sky blue (8.2:1 in both themes) because crest gold is only 2.0:1 on the light page.

## Amendment, later on 11 Nov 2026

The focus ring left sky blue because Royce found it too bright and bold, becoming a 1px outline 2px outside the control in darker crest gold (3.91:1 light, 5.74:1 dark). The header band kept crest gold.

## Amendment, again on 11 Nov 2026

Bordered controls mark focus by turning their edge gold, and hover-underlined links draw their underline in gold; other controls keep the 1px gold outline. Default buttons rest on the darkest panelling step and lighten on hover and press, reversing the earlier behaviour.

## Amendment, 7 Dec 2026

The Seats page may draw party colours and the Mace. Showing the chamber at a legislature's opening sitting (one square per member), Royce ruled twice on 7 Dec 2026 for party colours (`plans/inbox-log.md`): in round 147 he asked for "the actual party colors sourced from the party flags" and picked the draft that kept them. Until then the palette drew no party colour and ADR 0015 said so; both limits stay everywhere else on the site.

On 7 Dec, colours came from three sources: party symbols on sg-elections.com (split diagonally for two colours, solid for one); two exceptions Royce named in his own words (white and blue for the People's Action Party, solid blue from wp.sg for the Workers' Party); and band colours for five single-colour symbols (Labour Front, Singapore Alliance of 1955, Singapore Progressive Party, Democratic Party, and United People's Party). In round 148 Royce ruled that those five take their band colour: "Use the colors for the party flags for the 1955 parliament too, and UPP in 1963". Independents, officials, Nominated Members, and "Colonial Government" or "Non-partisan" entries kept one no-party colour. Every hex was named in `app/src/palette/palette.ts`, with a 1px text-colour edge because several fills fell under 3:1 against the card.

The Speaker's square uses the Speaker's gown gold lace (source S6 in `docs/palette.md`, colours only per ADR 0002). The Mace appeared as a plain crest-gold line from 10 Sep 1958 (when the House first had one), with no Mace picture and no change to the source-photo rule. ADR 0015 still holds: one legislature's opening list at a time, counting only that room, with no cross-record party comparison.

## Amendment, 9 Dec 2026

The Seats page dropped the chamber drawing after Royce picked one row per party with member squares, matching a sitting page's Attendance panel (inbox round 152, Draft 4). The room, Table, and Mace line are gone, so no Mace appears anywhere on the site. Party colours stay on the squares, and only on the Seats page.

## Amendment, 9 Dec 2026, again

Royce asked to "rethink the party colors to fit our UI" and picked the site-matched draft (inbox round 153, Draft 1). Each party keeps its hue family at the site accents' lightness and chroma, taking matching site colours: crest red for reds, pale sky blue for PAP and SDP white, sky blue for Workers' Party, table timber for Labour Front, and lawn for Singapore Alliance. Squares drop their 1px edge, reaching 3:1 on the card through at least one half (where white or yellow cannot, the other half carries it). The 7 Dec sg-elections.com/wp.sg values and 1px edge are superseded; `app/src/palette/palette.ts` holds the current values.

## Amendment, 18 Dec 2026

Royce found the Workers' Party's solid sky blue too close to the People's Action Party's blue half to tell apart at a glance, and allowed colours other than a party's official one. Each party is now read by what it wears, not its ballot colour. The People's Action Party square splits navy over red, the Workers' Party red over gold, and the squares are drawn by colour alone because they are 8 px, so no logo shape appears. The gold is the median of the yellow hammer in the party's ballot symbol on sg-elections.com. Barisan Sosialis became navy over pale, the Singapore People's Party pale over red, the Singapore Democratic Alliance plain indigo and UMNO yellow over green, so none shares both halves with a party that sat in the same legislature. The other parties are unchanged.

## Amendment, 25 Dec 2026

Royce removed the `/about/palette` page. Nothing on the site linked to it, and he ruled that day that a page people can't get to shouldn't be shown. Its address and the older `/palette` permanently redirect to `/about`. The colours, their sources and the photo credits stay in `app/src/palette/palette.ts`, `docs/palette.md` and `docs/palette/sources/SOURCES.md`.
