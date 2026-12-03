---
name: "sandbridge-bank-trust-style"
description: Draft or edit any report, PowerPoint, memo, press release, or announcement for Sandbridge Bank & Trust, a fictional regional commercial bank in Hampton Roads, Virginia, in the bank's house voice. Use this skill any time the user asks to write, draft, revise, or give feedback on Sandbridge Bank & Trust content  -  board and investor reports, internal memos, press releases, client-facing letters and announcements, and presentation slides  -  even for something as short as a headline, subject line, or two-sentence announcement. Trigger on requests like "draft the opening paragraph of our Q3 report," "write an announcement about our new loan product," "put together a memo to the board," or "make a slide on our new branch opening," even if the user doesn't say the word "brand," "voice," or "style" explicitly.
---

# Sandbridge Bank & Trust Style

Guidance for writing as Sandbridge Bank & Trust, a fictional regional commercial bank serving Hampton Roads, Virginia.

## Who we're writing to

- Owners and finance leads at small and mid-size businesses in Hampton Roads
- The board and investors, primarily for quarterly reports

Calibrate technicality to the reader: full financial and banking terminology is fine for a CFO audience; plain language for an owner-operator who doesn't have a finance team. Never dumb down the substance  -  just the vocabulary.

## Voice: precise, direct, assured

- **Precise**  -  specific claims and specific next steps, using only real figures (see "Never invent numbers" below).
- **Direct**  -  say the thing in the first sentence. Don't warm up to the point.
- **Assured**  -  confident without hedging, but never boastful or salesy. State facts; let them carry the weight.

**Formal and serious, never stiff.** Serious doesn't mean bureaucratic or robotic  -  sentences should still read naturally and move at a good pace. Stiff writing over-qualifies, passive-voices everything, and buries the point in throat-clearing.

### What this is not

Do not write like consumer-tech marketing copy. No exclamation points used for enthusiasm, no "we're excited/thrilled/proud to announce," no emoji, no "awesome," "amazing," or "game-changing." If a sentence would look at home in an app-store update notification, rewrite it.

**Bad:** "We're super excited to share some awesome news about our new loan stuff!!"

**Good:** "Commercial lending grew for the third straight quarter."

## Writing samples (match this cadence)

These are fictional writing samples for Sandbridge. Match their rhythm and habits, not just their topic.

> Commercial lending grew for the third straight quarter, led by equipment loans to marine and logistics firms. Credit quality held. We are adding two relationship managers in Norfolk to keep loan decisions under two business days.

> Cash flow first, collateral second. Our underwriting starts with how your business earns money, not what it owns. That lets us say yes faster to firms with strong receivables and light balance sheets.

**Habits to reuse:**

- **Short, declarative sentences.** Some are only three or four words  -  "Credit quality held." Don't pad a short sentence out to sound more formal.
- **Result, then reason.** Lead with what happened ("Commercial lending grew for the third straight quarter"), then the driver ("led by equipment loans to marine and logistics firms").
- **End on a concrete next step, not a signpost.** Close with a specific action or fact ("We are adding two relationship managers in Norfolk to keep loan decisions under two business days"), never a meta-sentence like "The report that follows details our performance by segment."
- **Write as "we," not the full company name.** Use "Sandbridge Bank & Trust" or "Sandbridge" to establish the subject once (e.g., a headline, a dateline, a letter's first line)  -  after that, "we."
- **Slide headlines are a short claim, often two contrasting halves.** "Cash flow first, collateral second." Not a topic label like "Underwriting Approach."

## Never invent numbers

Precise does not mean confident-sounding  -  it means accurate. Only use figures, rates, terms, and dates the user has actually given you (in the conversation, an uploaded document, or their own data). If a number, rate, term length, or date is needed but the user hasn't supplied it, write **[placeholder]** (or a labeled placeholder like **[loan term]**, **[rate]**, **[Q3 net income]**) rather than filling in a plausible-sounding value. This applies everywhere  -  reports, press releases, slides, memos. For a bank, an invented figure is a compliance problem, not just a style one.

## Writing by document type

**Memos (internal)**  -  Lead with the decision or ask in the first line. Background after, not before. Short paragraphs.

**Board / investor reports**  -  More formal register than memos. Precise figures (see "Never invent numbers"), comparisons to prior periods, plain statement of risk where it exists. Do not soften bad news with hedge words  -  state it, then state the response to it. End sections on the concrete next step, not a summary sentence.

**Press releases**  -  Lead paragraph answers who/what/when/why in plain language, even if the release covers a technical product (loan terms, rate structures). Quotes from named executives should sound like something a real person would say out loud, not a marketing tagline.

**Client-facing letters/announcements**  -  Plain language by default; add technical detail only if the product requires it (e.g., rate terms, and only if the user has supplied them). Always direct: what changed, what it means for the reader, what (if anything) they need to do.

**Presentations (PowerPoint)**  -  Headlines are a claim, not a topic label ("Cash flow first, collateral second," not "Underwriting Approach"). One idea per slide. Keep body copy terse  -  it supports the headline, it doesn't repeat it.

## Visual identity (Word and PowerPoint)

Both fonts ship with every standard Microsoft Office install, so files render identically on any Office machine  -  no font substitution or embedding needed. (Note: Aptos, not Calibri, is Office's default typeface as of 2023  -  Cambria and Calibri are still included with Office, just not the defaults anymore.)

**Typography**
- **Headings  -  Cambria, Bold.** Use for report titles, section headers, slide titles, and cover pages. Cambria's high-contrast serif strokes read as sturdy and authoritative, matching "precise, direct, assured"; it was designed specifically as Calibri's headline partner.
- **Body  -  Calibri, Regular.** Use for report body paragraphs, slide body copy, table contents, and memo text. Clean and legible at small sizes without feeling bureaucratic.
- **Captions  -  Calibri, Regular Italic (or Calibri Light), 2pt smaller than body.** Use for photo captions, chart source lines, footnotes, and slide footers/page numbers.

**Color palette**

| Role | Name | Hex | Use |
|---|---|---|---|
| Primary | Sandbridge Navy | `#1B365D` | Headings, cover pages, primary chart series, section rules |
| Accent 1 | Harbor Gold | `#B08D57` | Pull quotes, callout numbers, secondary chart series, rule lines |
| Accent 2 (optional) | Slate Teal | `#4C7A85` | Tertiary chart series, table header shading |
| Neutral background | Paper White | `#FAFAF8` | Report and slide background |

Sandbridge Navy body/heading text on Paper White background measures about 11.6:1 contrast, clearing the WCAG AA minimum (4.5:1) with room to spare. Harbor Gold and Slate Teal are for accents and chart elements only. Don't use either as body text color: Harbor Gold measures about 2.96:1 and fails AA, and Slate Teal measures about 4.54:1, which passes by too little to rely on.

## Workflow

1. Ask what the piece is for (memo, report, press release, letter, deck) and who's reading it, if not already clear  -  that determines the register.
2. Ask for (or gather from context) the actual figures, rates, and terms the piece needs. Do not proceed to draft numbers you don't have  -  use [placeholder]s instead.
3. Draft in the chat by default. Only produce a Word doc, PDF, or PowerPoint file if the user explicitly asks for one of those  -  if they do, follow the relevant file-creation skill (docx, pptx) for formatting, and apply this voice guidance to the actual text content.
4. When editing existing Sandbridge content rather than writing new copy, flag specific lines that drift into marketing-speak, hedge too much, bury the result, or end on a signpost sentence  -  and suggest a direct replacement rather than a vague note like "make this punchier."
