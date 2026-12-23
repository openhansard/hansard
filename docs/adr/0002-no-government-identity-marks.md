# 0002. No government identity marks

The site should look like it belongs with modern Singapore Government websites. It borrows layout and interaction patterns from SGDS v3 and Isomer (spacing, type scale, navigation, search, tables, and footers) and colours from Parliament House and national insignia, never official artwork or identity marks. Today, after the amendments below, the header uses a plain wordmark, the footer reads "Not an official Parliament site." above the last-checked date, report, sitting, and person pages attribute "Source: Parliament of Singapore, Official Report" (with the sitting date where available), speech preview cards carry no unofficial line, and embedded paragraphs carry "Hansard, {sitting date}, on Open Hansard." with no unofficial line.

Copying official marks would make the site pass for official, leading readers to trust our parsed and attributed text as the official record when it is not. Barred marks are the "A Singapore Government Agency Website" masthead, the State Crest artwork, the Lion Head symbol, gov.sg branding, and a gov.sg-style domain. The Singapore Arms and Flag and National Anthem Act also restricts crest and flag use. Anyone adding a component or asset with an official mark must overturn this ADR first.

## Amendment, 14 Oct 2026

The footer changed from "Unofficial. Independent of the Parliament of Singapore." to "Not an official Parliament site." because Royce found the old line wordy. The shorter line still tells a reader the site is not the official record, which is what this decision needs the footer to do. It drops the independence claim on purpose because saying the site is not official is enough to stop it passing for the official record.

## Amendment, 19 Oct 2026

The footer changed to "This is not an official Parliament site. The Official Report on SPRS is the authoritative record.", superseding the shorter line. Report, sitting, and person pages also carry "Source: Parliament of Singapore, Official Report", with the sitting date where the page has one. A speech preview card puts "Unofficial transcript" before its title and the footer's first sentence after its quote, because shared chat cards show no footer.

## Amendment, 20 Oct 2026

The footer returned to "Not an official Parliament site." above the date the data was last checked, because Royce found the SPRS sentence superfluous. The shorter line still tells a reader the site is not the official record, which is all this decision needs from the footer. The page attribution line still names the Official Report, and speech preview cards keep "This is not an official Parliament site." after the quote.

## Amendment, 14 Nov 2026

By Royce's ruling on the embed drafts, an embedded paragraph (`/embed/reports/{slug}`) carries "Hansard, {sitting date}, on Open Hansard." and no unofficial line. Naming the site and linking back to the paragraph stops the quote passing for the official record. Speech preview cards keep "This is not an official Parliament site." after the quote.

## Amendment, 23 Dec 2026

By Royce's ruling on the unofficial-wording drafts, a speech preview card no longer puts "Unofficial transcript" before its title or "This is not an official Parliament site." after its quote, reversing the 19 and 20 Oct amendments for those cards. Report preview cards already carried no such line, and a shared card shows the openhansard.sg address and links to a page whose footer has the statement. The home page's search description also drops "Not an official Parliament site." because it already calls the site "unofficial". The footer, and the source line in the report text served to readers without JavaScript, stay as they are.
