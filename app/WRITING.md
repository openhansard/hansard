# Writing guide

This guide is for anyone who writes or rewrites text on openhansard.sg. Royce owns the site, and every principle here comes from a comment he made on a draft. Each principle gives the instruction, quotes his comment with its date, and shows a passage before and after the change he asked for. A rule marked (inferred) rests on a pattern in drafts he approved, not on words he wrote.

Work in this order. Find the page's reader, apply the ten principles, apply the mechanics, then run the checklist at the end on every page you change.

When a rule makes a passage read awkwardly, first rewrite the passage so it keeps the rule's purpose. If the conflict remains, write the departure and list it in your reply, with the rule and your reason. Never drop a rule without saying so. Royce adopted this on 3 Dec 2026 from an outside review of Policies, so that he rules on principles and not on sentences a writer could have fixed.

## What you must not change

- Keep every fact, figure, date, name, and link target. Don't add a claim that the text you were given doesn't already make. When rule 3 or rule 9 asks for a who, a when, or a scope that the text doesn't state, don't supply it from memory. List the question in your reply instead.
- Keep Parliament's own words exactly as the record prints them, including any quote from a debate.
- Keep these words as they are, because each one names something specific: the archive's terms (Person, Membership, Speaker label, Presiding officer, Report, Sitting, Paragraph), the labels in the header and footer, and the names of each era, such as Legislative Assembly and Yang di-Pertuan Negara. A count of paragraphs stays "paragraphs" and never becomes "speeches".
- The four-language paragraphs on About carry the same facts at about the same length. Changing one means rewriting and measuring all four. Royce opened them to rewriting on 25 Dec 2026.
- Keep every `{...}` placeholder in the text. Text inside a condition such as `{CONTACT_EMAIL && (...)}` is hidden when the value is empty, so the sentences around it must still read without it.
- Home and each index page may carry one plain line under the title that says what the page holds. Beyond that line, add no new sentence to Home or About, except the one on About that names Royce (see Voice). Royce allowed the line on 25 Dec 2026. He still wants both pages minimal: "I like the minimalism of our current website. This adds more stuff to our front page which I am quite opposed to." (14 Nov 2026)
- Keep URLs, section anchors, and layout. You change words only.
- If you cut a fact from a page, list it in your reply with the page it belongs on, usually Coverage, so it can move there instead of being lost.
- When a brief or a pass would reorder, cut or merge a sentence Royce wrote, in a ruling's comment or in chat, it names that sentence and holds it for him as an item. The mechanics (Oxford comma, quotes, spelling) still apply to his words, as he ruled on 30 Nov 2026 for the Support refund paragraph. On 3 Dec 2026 a Policies rewrite reordered and cut his 2 Dec text under approved structural advice that never named his sentences.

## Who reads each page

Royce named these readers on 14 Nov 2026.

| Reader                                     | Pages                                                                                                                                                                                                                                   | What they already know                                                                               |
| ------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Someone who knows nothing about Parliament | Home `/`, How Parliament works `/about/how-parliament-works`, About `/about`, Policies `/about/policies`, Coverage `/about/coverage`, AI assistants `/about/ai-assistants`                                                              | Nothing. They don't know what an MP, a Bill, a sitting, or the Hansard is.                           |
| Anyone at all                              | Interface text on every page: the header, footer, buttons, labels, notices, tooltips, empty and error states, and `aria-label` values. That includes the record pages under `/search`, `/sittings`, `/people`, `/acts`, and `/reports`. | Anything from nothing to everything. Write so a newcomer can follow and an expert isn't slowed down. |

Policies holds the long text that was on About until 14 Nov 2026, so it keeps About's reader. Data quality and methods moved to the lay reader on 14 Nov 2026: "Write for the layman. Someone who has no idea how statistics, law, legislation works, with very limited vocabulary." It merged into Coverage on 2 Dec 2026. AI assistants joined this row on 12 Dec 2026, for lawyers and other readers who are not technical.

Interface text also follows the Copy section of `app/STYLE.md`, and a brief for interface text pastes that section in with this guide. Principles 3, 5, and 7 apply to page prose only. A label such as "Link copied" or "Couldn't load the speeches" needs no named actor.

Royce declined on 2 Dec 2026 (round 85) to name a reader for `/design`, `docs/corrections.md`, or the Palette page, removed on 25 Dec 2026, or to leave them out of the writing refine. The two that remain stay out of the reader table, and no refine run touches them until he names a reader.

### What's new entries

What's new `/about/changes` is for someone who has never used the site and knows nothing about computers, Parliament, or the law. Royce set the aim on 27 Dec 2026: "someone who has never used the site can look at the change log and quite immediately understand what changed". In a test that day, 63 of 120 entries made at least one of five new readers stop or reread, so he approved five rules:

1. Give the one change a newcomer would care about. Speak to "you" and name the page it is on.
2. A Minor or Patch entry is one sentence of about 22 words. A Minor entry may add a short sentence that says where to look. A Major entry is two sentences and about 35 words. Go over only when a shorter claim would be untrue.
3. Say what is new or fixed, so the entry never reads like a limit or a fault. Link labels use the same words as the entry.
4. Leave out specialist terms, and leave out a change a newcomer can't use. A Bill is "a proposed law" and an Act is "a law" here, except inside a quoted label from the site.
5. Keep a shortened claim true in every case, and quote the site's labels exactly.

- Before: "Browse an Act's history, including amendments and when it took effect, and open the debates at each Bill reading. On a Bill debate page, the Timeline button links its first, second, and third readings and names the Act it became or amended. [...]"
- After: "You can now follow a law's history on its own page, see its changes and when it took effect, and read the debates from when it was proposed."

### Explanatory pages

About, Policies, How Parliament works, Coverage, and `docs/corrections.md` are the explanatory pages. They are prose that Royce writes to the reader. Their job is to explain and to make promises a person stands behind, so the rules under Voice apply to them and to no other page. Home is mostly links and counts, so it follows the interface text rules on first person.

## Principles

### 1. Answer the question first

The first sentence under a heading answers the heading's question. Background, history, and examples come after it, or not at all. Keep the opening of a page short, and put an example in the section it illustrates.

> "What does parliament do?" (14 Nov 2026, on a draft that opened "Singapore's Parliament has one House")

> "people don't care. What is hansard? Give a direct answer" (14 Nov 2026)

> "This can be introduced later. Keep the intro short" (14 Nov 2026, on an opening paragraph about the page's running example)

- Before: "Hansard is the name many parliaments give their written record of what is said in the House, and in Singapore that record is called the Official Report."
- After: "The Hansard is the official written record of Parliament's debates. In Singapore, it is called the Official Report."

### 2. Define a term the first time, or use a plain word

On a page for someone who knows nothing about Parliament, assume the reader has never met any word that belongs to Parliament, to the law, or to the archive. A researcher knows Parliament's words but not the archive's. Where such a word first appears, explain it in that sentence or the next, or replace it with a plain word. A vaguer phrase put in its place is still a new term. So are a short name ("the Council") and a mark on the screen (a small i). The Terms section under Mechanics says which pages define and which use a plain word.

> "If I have no idea what a "House" is, this would be confusing" (14 Nov 2026)

> "What is a rule? What is a regulation? A reader who encounters these terms for the first time will get confused. Either avoid these words by explaining it simpler, or define these words" (14 Nov 2026)

> "New term here. Confusing to what this means, or how it relates to anything" (14 Nov 2026, on "Legal requirements", the next draft's stand-in for "rules")

- Before: "Rules such as regulations can also be made under an Act. These are called subsidiary legislation and must be presented to Parliament."
- After: "An Act often sets out the main law and leaves some details to be filled in later, without passing a new Act. These details are called subsidiary legislation."
- Before: "Some receive oral answers at Question Time, when MPs can ask follow-up questions."
- After: "Question Time is the period at the start of most sittings when Ministers answer questions aloud and MPs can ask follow-up questions."

The rule covers words that belong to Parliament, the law, or the archive. Royce set two lighter treatments on 3 Dec 2026, after an outside review of Policies found glosses that read like a lesson:

- An everyday web word, such as cookie, browser, or IP address, takes no definition. Where it matters, say what the thing means for the reader, such as what a cookie is for or who receives the address.
- A named product or service, such as Cloudflare, GitHub, or VoiceOver, takes a few words on its role when the role matters to the reader ("VoiceOver, the Mac screen reader"). Don't explain how it works.

- Before: "Cloudflare and DigitalOcean, which hosts the site, see each request's IP address, your device's address on the internet."
- After: "Cloudflare and DigitalOcean, which hosts the site, receive each visitor's IP address."

### 3. Answer the next question

After each sentence, ask what this page's reader would ask next. Usually it is who does this, when, where, or what makes it happen. Answer it in the text when the text you were given already holds the answer. When it doesn't, list the question in your reply and don't make up the answer. Every sentence names who acts. Words such as "some", "others", "it", and "the authority" don't tell the reader who.

> "Who is some? MPs? Ministers? Some other party?" (14 Nov 2026)

> "when?" (14 Nov 2026, on "Each year, the Minister for Finance presents the Budget")

> "Who writes the subsidiary legislation? What if people disagree with it? How does subsidiary legislation become law?" (14 Nov 2026)

> "When you say "may also make statements", what prompts these?" (14 Nov 2026)

- Before: "Each year, the Minister for Finance presents the Budget."
- After: "The Minister for Finance usually presents the annual Budget in February, before the financial year begins on 1 April."
- Before: "The authority named in the Act makes the subsidiary legislation."
- After: "Ministers and government agencies make subsidiary legislation using powers given to them by an Act."

Answer only what this reader would ask. Rule 4 cuts the rest.

### 4. Cut what the reader doesn't need or can work out

Ask two things of every sentence. Would this page's reader miss it if it went? Could they work it out from what the page already says? If they wouldn't miss it, or could work it out, cut it. On a lay page, cut detail that would go over a newcomer's head, and list the fact for Coverage. A block so long that nobody will read it gets cut until someone will.

> "so what?" (14 Nov 2026, on a sentence about how the record prints each speech)

> "If there is too much detail that would fly over most people's heads, drop it." (7 Nov 2026, on About's accuracy section)

> "" It is the authoritative text." Would this be implied making this statement redundant?" (14 Nov 2026)

> "If no one is going to read it because it is a hunk of text, then we keep this page minimal" (14 Nov 2026, on About)

He made the same mark on another product, AutomationHub, on 4 Nov 2026: "This is all very obvious stuff. Remove."

Being accurate doesn't earn a detail its place. Keep a detail because it helps the reader understand the site, use it, or know what to expect from it. Give each matter space in proportion to how much it matters to the reader. How the archive treats Parliament's text deserves more room than which apps' link previews are counted. On Policies, state the promise and what the reader sees. How the software keeps the promise belongs in the ADR or `docs/` page that records it, so cut it from the page and name that file in your reply. Royce adopted this on 3 Dec 2026 from an outside review of Policies, which found every section given the same weight.

- Before: "This is not an official Parliament site. If you're quoting a debate in print or citing it in a court document, use the Official Report on Parliament's website because it is the authoritative text. Report pages here link to Parliament's copy of the same report so you can check it."
- After: "This is not an official Parliament site. When quoting or citing a debate, use Parliament's Official Report."

The same test applies to labels. "Official record, on Parliament's site (opens in a new tab)" became "Official Report", because "Parliament's site is implied" (14 Nov 2026). Keep "(opens in a new tab)" as hidden screen-reader text, because a link that opens a new tab must say so in its accessible name.

### 5. Show how a section is built when the reader can't see it

This principle is optional. Royce ruled it so on 25 Dec 2026, after five test readers said that counts and markers on every section read like a school essay. Say how many kinds or ways there are when that helps a reader follow what comes next. Don't count a list the reader can already see. Use "First," and "Second," only when two long paragraphs would otherwise read as one point, and then give every item its marker. A closing summary needs no "In all,". Don't add a summary the page doesn't have.

> "Start by declaring that there are 3 types of MPs. This creates a mental model for readers for what will be covered in this section, making the rest easier to read" (14 Nov 2026)

> "Are these two paragraphs the same point? If not, the second paragraph should get a "Secondly"." (14 Nov 2026)

> "This ends too awkwardly. Do something like "In all" or "in summary"" (14 Nov 2026)

- Before: "Most MPs are elected at a general election, either alone for a Single Member Constituency (SMC) or [...] Since 1984 the losing opposition candidates [...] And since 1990 the President has appointed Nominated MPs [...]"
- After: "There are three types of MP:" followed by one bullet each for elected MPs, NCMPs, and NMPs.
- Before: "MPs ask Ministers questions about the Government's work. [...] A ministerial statement explains a Government policy or decision."
- After: "MPs can hold the Government to account through questions and motions. First, MPs ask Ministers questions about the Government's work. [...] Second, MPs can propose motions for Parliament to decide on."

### 6. Give parallel things the same shape

When two sentences, paragraphs, or labels do the same job, write them the same way, with the same kind of subject, the same opening, and the same order. A reader who has read the first can then predict the second.

> "Follow how the first paragraph of this section is written to reduce cognitive load" (14 Nov 2026)

> "It should follow the same structure as the "In November 2019, for example, one MP asked" Paragraph. Again, this reduces cognitive load when reading because of predictability in explanation" (14 Nov 2026)

> "Given that everything else is one word, this should fit that convention" (14 Nov 2026, on the page name "How I run the site", which became "Policies")

- Before, with the example folded into the explaining paragraph: "...MPs can ask for clarification but cannot debate it. After the statement on personal mobility devices in August 2019, MPs asked whether more could be done about fires involving the devices..."
- After, as its own paragraph shaped like the question example before it: "In August 2019, for example, a ministerial statement announced an earlier deadline for personal mobility devices to meet a fire and electrical safety standard. MPs then asked whether more could be done about fires involving the devices, and whether shops selling devices that failed the safety standard could be punished more heavily."

On How Parliament works the shape is a paragraph that explains, then a paragraph that opens "In <month> <year>, for example," with one real case.

### 7. Show one real example, briefly, linked to the record

Explain the idea in your own words first. Then give one real case in one or two sentences that say what was asked, announced, or decided, and link those words to the exact speech or report. Don't quote at length, don't retell the debate, and don't make the example do the explaining. Pick an example that can't read as a point scored for or against any party.

> "We are leaning too much into reproducing the example here, or leaning on the example to explain our concepts. We should do neither. [...] We can simply link the examples to illustrate and move on." (14 Nov 2026)

> "Bring up the actual question so users have something tangible to latch on" (14 Nov 2026)

> "this feels like a jab against the ruling party because it comes off as a superflous motion" (14 Nov 2026)

- Before: two paragraphs on the 2019 Budget debate on transport, quoting the MP who moved a cut, and ending "the record closes with the sums the House agreed."
- After: "An MP may, for example, propose a $100 cut to a ministry's budget as a way to debate its work." The words "propose a $100 cut to a ministry's budget" link to that debate.
- Before: "Questions and answers on personal mobility device safety are one example."
- After: "In November 2019, for example, one MP asked what the Ministry of Transport would do to make footpaths as safe as they were before personal mobility devices were allowed on them. In reply, the Government announced that e-scooters would be banned from footpaths from the next day."
- Before: "an MP proposed a motion to honour the contributions of the Singapore Police Force and its officers"
- After: "the Deputy Prime Minister proposed a motion to endorse a Government plan for Singapore's population. After five days of debate, Parliament amended the motion and agreed to it by 77 votes to 13."

(inferred) The link text is the content itself, such as the question the MP asked, and it links to that one speech. After "cite the announcement" (14 Nov 2026), the words "announced that e-scooters would be banned from footpaths from the next day" became the link.

### 8. Keep to the page's subject

Each page explains one subject. How Parliament works explains Parliament and the Hansard, and says nothing about how this site works or what it offers. A link to a site page sits inside a sentence about Parliament. On any page, a fact that belongs to another page's subject goes to that page.

> "We are explaining hansard, not this website. Do not conflate the two" (14 Nov 2026)

> "We should not be promoting features of our website blatantly" (14 Nov 2026, rejecting an ending that sent readers to the site's MP pages)

- Before: "This site copies the Official Report from 1955 to now, but Parliament's own copy is the authoritative text."
- After: "Its records go back to 1955, when Parliament was known as the Legislative Assembly."

A site link that stayed: "Elected MPs, including your MP, bring their constituents' concerns to Parliament." The words "your MP" link to the list of current MPs.

### 9. Say exactly what is true

Check the scope of each claim. Name the body that actually acts, and include every case the claim covers. Don't widen a claim to make it simpler, or narrow it to make it tidier. If you think a claim is too wide or too narrow but the text you were given doesn't say what the right scope is, list it in your reply and leave the claim as it is.

> "Government is grouped together as a whole body to spend. This is not true. [...] So this should be corrected to each ministry" (14 Nov 2026)

> "only government policies? I am pretty sure there government stances such as the stance against, say, a particular war would fall under here. It is not clear" (14 Nov 2026)

- Before: "the Supply Bill, which sets what the Government may spend in the coming financial year."
- After: "the Supply Bill, which sets how much each ministry may spend in the coming financial year."
- Before: "Through motions, Parliament can endorse or criticise Government policies."
- After: "Through motions, Parliament can endorse or criticise Government policies, or express an opinion on other matters."

### 10. Own the limit before the rule

A rule or promise opens with "I" and the limit behind it only when three things hold. A reader who found the fact out would hold it against the site. The rule is the remedy that a ruling, an ADR or Royce's own published text records, and it costs him something. The sentence gives the fact and never its content: that he has views, not which. Then the paragraph opens with "I", states the fact flat, with no hedge and no excuse, and gives the rule as its consequence. When any of the three fails, keep the archive or Parliament as the subject and give the recorded reason or none. Use it once in a section, on the explanatory pages only, where Voice allows "I". The first sentence under the heading still answers the heading.

> "there is something almost noble, selfless, and humble when, before explaining a principle, starting with the word "I". There is a clear signal of taking responsibility for what comes. Then, it is followed by an unabashed description of ones own flaws: the tendency to take sides when it comes to politics. Which at first glance might seem like a flaw, but is actually something that all humans have. Then, stating a policy to counteract this human flaw that I have chosen." (3 Dec 2026)

- Before: "The site doesn't rank MPs, compare parties, or interpret the record because my political views would inevitably influence any analysis I published."
- After: "I have political views of my own, and they would inevitably influence any analysis I published. For that reason, the site does not rank MPs, compare political parties, or offer interpretations of the parliamentary record."

Reversed, the rule reads as a limitation with an excuse attached. An admission that fails the first two tests reads as candour put on for show. A brief gives the writer the recorded reason and never asks the writer to supply one.

## Mechanics

### Sentences

- Split a sentence when it is hard to read aloud in one breath, or when a reader has to go back to its start. Otherwise leave it whole. A comma is no reason to split. A row of very short sentences is as hard to read as one long one, so join sentences that belong together with "because", "but", "so", or "and". A sentence with no comma can still be too dense: look for clauses packed inside clauses. Royce ruled this on 25 Dec 2026, in place of "short sentences" (2 Dec 2026, round 85).
  > "Shorter sentences. We can do a fullstop here and then continue the explanation" (14 Nov 2026, on a 41-word sentence)
  - Before: "Most MPs are elected at a general election, either alone for a Single Member Constituency (SMC) or, since 1988, as a team for a Group Representation Constituency (GRC), where at least one of the team must come from a minority community."
  - After: "Elected MPs win seats at a general election or a by-election. Each represents a Single Member Constituency (SMC) or, as part of a team, a Group Representation Constituency (GRC). A GRC team includes at least one member of a minority community."
- In interface text, keep to one idea per sentence. On AutomationHub, on 4 Nov 2026, he called a prompt that chained three clauses "very clunky".
  - Before: "Ministers answer questions. The Speaker and Deputy Speakers run sittings. So members in those roles ask few or none."
  - After: "Ministers answer questions, and the Speaker and Deputy Speakers run sittings, so members in those roles ask few or none."

### Commas and punctuation

- Use the Oxford comma in every list of three or more, in all site copy, interface text included. Royce asked for it on 14 Nov 2026 ("oxford comma") and made it site-wide the same day.
  - Before: "Parliament makes laws, decides what the Government may spend and holds the Government to account."
  - After: "Parliament makes laws, decides what the Government may spend, and holds the Government to account."
- Don't join a term and its plain meaning with "or", because "or" tells the reader they are two different things.
  > "is assents the same thing as gives approval? If so, "or" is the wrong word to use here" (14 Nov 2026)
  - Before: "Once the President assents, or gives approval, a Bill becomes an Act."
  - After: "Once the President approves a Bill, it becomes an Act."
- Brackets are fine for a short date or a plain meaning that is quicker to read in place, such as "(as of 13 November 2026)" or "(proposed law)". Keep them to a few words. Royce ruled this on 25 Dec 2026.
- An em dash is allowed in page prose, rarely, where a comma, a full stop, or brackets would read worse. Interface text has none. Never use an en dash as one. Royce ruled this on 25 Dec 2026.
- "Please" and "sorry" stay out of interface text. They are fine, used lightly, where one person asks another for something, such as a takedown request, an error report, or the sponsorship rules. Royce ruled this on 25 Dec 2026.
- House rules, repeated from `app/STYLE.md` so this guide stands alone: straight quotes; sentence case for headings, buttons, and page titles, with no full stop at the end; no exclamation marks.

### Footnotes

Royce, 14 Nov 2026: "Footnotes are to be used sparingly. Using footnotes to explain something is a sign that it isn't explained well."

- Fix the explanation in the main text first.
- A footnote holds only an exception the reader doesn't need in order to follow the page.
- A footnote is at most two sentences, and keeps to the core idea: "only drill down to the core concepts" (14 Nov 2026).
- Interface text never has a footnote. A note beside a printed value on a record page follows `docs/adr/0006-display-what-the-record-prints.md`, and this guide doesn't change it.
- Before (66 words): "By convention, Ministers come from the elected MPs of the party that forms the Government, and Parliament's own guides describe them that way. An NCMP comes from a party outside the Government, and an NMP who became a Minister still could not vote on the Bill that approves their own Government's spending or on a vote of no confidence, so either appointment would be highly unusual."
- After (38 words): "By convention, Ministers are elected MPs from the party that forms the Government. NCMPs come from outside the Government, while NMPs cannot vote on Government spending Bills or a vote of no confidence, making either appointment highly unusual."

### Terms

Royce ruled the first three on 14 Nov 2026. The fourth repeats `app/STYLE.md`.

- Terms on Coverage stays the one glossary of the archive's words.
- Where a plain word means the same as Parliament's, the site uses the plain word everywhere, including titles, labels, links and definitions. A division is a "recorded vote". Royce ruled this on 25 Dec 2026: "I would prefer a plain first UI." A sentence that says MPs were counted, or that every MP's choice is shown, says "counted vote", because Recorded votes also lists votes where only dissents or abstentions were recorded (ruled 26 Dec 2026).
- Parliament's word for it appears once on a page, in a quiet line where the thing is introduced: "Parliament calls these divisions." Under a page title that line is the `PageHeader` description, and it counts as the one line that page may carry. Royce picked this on 25 Dec 2026 (inbox round 192, draft 1).
- Debate text stays as the record prints it. A tap on Parliament's word there opens the same definition, headed by the plain word. Mark only phrases that always carry the meaning, such as "division bells", because "division" alone can mean an electoral division or a government department.
- Terms lists every pair, with the plain word as the entry and "Parliament calls this a division." under it.
- A word of Parliament's with no plain twin, such as Bill, Act or MP, stays and is explained. A plain word that is wrong in some case isn't a twin.
- An explanatory page defines a term of Parliament, the law, or the archive the first time it uses it, in that sentence or the next (rule 2). Web words and named services take the lighter treatment rule 2 gives them.
- Any other page a lay reader sees, such as Home, uses a plain word in place of a term it would have to define.
- Interface text links a term to Terms on Coverage, or opens its definition on a tap. A plain meaning of a few words may follow it in brackets instead (see Commas and punctuation). A dotted-underlined term always opens its definition in a popover on tap (`PopoverDefinition`), never in a tooltip on hover. A note beside a printed value is not a term and keeps its tooltip. Royce picked this on 2 Dec 2026 (round 85).
- Put a new term in the group a reader would look in for it, not at the end of the list. Within a group, define a term before any term whose definition uses it. When a definition has to name a term from a later group, link that name to the term's entry, as Parliamentary question does for the three question types. Keep the report types in their own groups, apart from the archive's other words. Royce ruled this on 5 Dec 2026.
- (inferred) Describe the thing first, then give its name: "...leaves some details to be filled in later, without passing a new Act. These details are called subsidiary legislation."
- (inferred) When a plain word does the job and the term isn't needed again, drop the term. "Assents" became "approves".
- Write a body's full name each time, unless the page has already given a short name for it. "What council?" (14 Nov 2026) turned "sent to the Council" into "sent to the Presidential Council for Minority Rights".
- When text names a mark on the screen, say what it looks like and where it sits. "the "i" [...] feels like it came out of nowhere" (7 Nov 2026) turned "Credits to a Deputy Speaker or a Chairman carry an i" into "Credits to a Deputy Speaker or a Chairman carry a small i beside the person's name."

### Notes

A note is the tooltip that carries our reading beside a printed value or a mark on a record page, as ADR 0006 asks: a column marker, a gold leave square, an uncertain party row in a vote, a bar on an office chart. Royce ruled these on 20 Dec 2026.

- Open with a lead: a word or a few words that say why the note is there, then a colon and a capital letter. The explanation follows.
  > "Stating why we have a tooltip upfront makes things easier for readers to latch on to that idea before we delve into an explanation (ie. users need extra cognitive effort in figuring out why we are explaining this)"
  - Before: "Parliament's website gives this column as 123. It breaks the sequence of the surrounding column numbers."
  - After: "Likely misprint: Parliament's website gives this column as 123. It breaks the sequence of the surrounding column numbers."
- Name the problem in the lead in words the reader already knows. "Letter for digit" became "Likely misprint", because Royce found it vague.
- A lead must be true for every case the note shows for. "Likely misprint" on a merged office bar was false where every title on the bar is spelt correctly, so it became "Titles differ".
- Leave the lead off when the mark itself already says why the note is there: the Absent label, "[dead link]", and "+3 Acts".
- A note that flags a possible problem says three things, in this order: what the problem could be, why it exists, and what it means for the reader. "Why it exists" tells the reader whose gap it is: Parliament's record, or a gap in the archive's data.
  > "The tooltip should say what the possible problem is, why the problem exists (is it lack of data? did we not scrape properly? Is this data not publicly available or difficult to obtain?), and what does it mean for the reader"
- Keep it simple. Count the ideas a newcomer has to hold, and cut any the reader can act without: how the archive works something out, where a missing fact might be found, how often the note is wrong, and the archive's own names for things. A gap or a method that is cut goes to `docs/checks-and-gaps.md` (see "Shorten facts, don't delete them" in `app/STYLE.md`).
  > "There are too many things to follow and too much contexual information required. [...] Keep it simple"
  - Before (62 words): "Party uncertain: A member in this row could already have changed party. Hansard leaves parties off division lists and doesn't date every change. Exact dates require searching old newspapers and aren't always recorded. The archive has only a later date and keeps the member's earlier party on votes before it. Many marked rows show the right party for that day."
  - After (32 words): "Party uncertain: Some votes in this row could belong to another party. The official record doesn't list parties on votes and doesn't always record when a member joined or left a party."
- Don't repeat what the reader can already see. The Absent tooltip lost its first sentence ("The sitting's list of who attended marks the member as absent"), and the office bar notes lost the sentence that repeated the bar's title.
  > "The first sentence is obvious; not sure if we still need it"
- Every sentence must hold for every case the note shows for. Say "could" when the note shows for cases where the problem may not be there. Promise nothing about the values that carry no note.

### Numbers and dates

- On a page for lay readers, give a rate as a percentage, the form readers already know. "Let's do percentages instead" (7 Nov 2026). He asked the same of his resume on 6 Nov 2026: "Do percentage."
  - Before: "In reports from 1955 to 2011, 7 paragraphs in 10,000 had one of these mistakes."
  - After: "In reports from 1955 to 2011, 0.07% of paragraphs had one of these mistakes."
- On a lay page, give the finding and what it means for the reader. Confidence limits and sample sizes belong in the check reports that Coverage links to, not on any page (rule 4).
  - Before: "...7 paragraphs in 10,000 had one of these errors, and very likely no more than 12. [...] "Very likely" here means at 95% confidence. The checks picked paragraphs at random..."
  - After: "These checks cover only part of the archive, so they can miss mistakes, including in the current Parliament."
- When text says something happens, say when (rule 3).

### Voice

On explanatory pages:

- Write as "I". About names Royce once, in one sentence, because that is where a reader goes to find out who runs the site. No other page introduces him or carries a byline. A page that says who runs the site links to About. Royce ruled "Name myself only once" on 25 Dec 2026. The name is his first name, linked to fancybinary.sg, and his surname stays off the site (26 Dec 2026).
  > "is it neccesary to mention my name? I don't like plastering my name around my webpage. Feels very vain" (15 Nov 2026)
- Never write "we", since one person runs the site. Things the software does keep the archive or the site as their subject ("The archive splits each report into speeches").
- Keep a reason the reader can't work out alone, and cut one the page already makes plain. Royce ruled this on 2 Dec 2026 (round 85). Over-explaining is a fault of toasts, notices, and labels, but on these pages the reason is often the point, so keep the "because" that says why a rule exists or what a figure means. "It is the authoritative text" went from About (14 Nov 2026), because the sentences before it already said the site isn't official and to quote Parliament's Official Report.
- (inferred) How Parliament works is about Parliament, not about Royce or the site, so it has no "I" (rule 8).

Everywhere else:

- No first person ("we", "I", "our") in interface text or on record pages. State the fact, since the app is a record, not a speaker.
- In page prose, use the active voice and name who acts (rule 3). Interface text follows the Copy section of `app/STYLE.md`.

## Checklist

Run this on each page you change, in order, and fix what fails before you move on.

1. Name the page's reader from the table. If the page isn't in the table, stop and ask.
2. Under each heading, does the first sentence answer the heading?
3. Mark every word a newcomer might not know, including short names and marks on the screen. On an explanatory page, is each defined where it first appears? On Home, is it replaced by a plain word? In interface text, does it link to Terms? Is any web word or named service explained more than rule 2 allows?
4. In page prose, does any sentence leave who, when, or where open? Replace "some", "others", "it", and "the authority" with who they mean when the text you were given says who. Otherwise list the question in your reply.
5. For each sentence, would the reader miss it, and could they work it out from what the page already says? Cut it if they wouldn't miss it or could work it out. Does each section take space in proportion to how much it matters to the reader?
6. Does any sentence count a list the reader can already see? Are "First,", "Second,", and "In all," there only where the reader would lose the thread without them?
7. Do sentences, paragraphs, and labels that do the same job start the same way?
8. Is each example one or two sentences, real, linked to the exact speech or report, and free of any side-taking? Does the link text say what was asked, announced, or decided?
9. On How Parliament works, does any sentence describe or promote this site?
10. Does any claim name a bigger or smaller group than the one that acts, or leave out cases it covers? Does any "or" join two words that mean the same thing?
11. Does every list of three or more have the Oxford comma?
12. For each footnote, can the main text carry it instead? If not, is it one exception in two sentences or fewer? Interface text has none.
13. On a lay page, are rates given as percentages? Does it carry confidence limits or sample sizes, which belong in the check reports?
14. On an explanatory page, is it "I", never "we", with no name outside About? Read each paragraph aloud. Is any sentence hard to say in one breath, and does any run of short sentences sound choppy?
15. Is every fact, figure, date, name, link target, placeholder, and kept word unchanged? On Home and About, did you add no sentence? List every fact you cut and every question you couldn't answer from the text.
16. Does any paragraph open with "I" and a limit? If so, do the three tests of principle 10 hold, and does the rule's reason trace to a ruling, an ADR or Royce's own text?
17. For each note, does it open with a lead and a colon, unless its mark already says why? Is the lead true for every case? If it flags a problem, does it say what the problem could be, why it exists, and what it means for the reader, in that order? Could a newcomer follow it without knowing how the archive works? Does it repeat anything already on screen?
