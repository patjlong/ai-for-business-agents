// portfolio-data.js
// The only file that holds card content. One card per business process, in the order used
// for my AI Knowledge handout. To add a card, add one object to this array.
// Fields: id, week, title, audience ("Technical" or "Non-technical"), summary (40 words max),
// image (filename in images/, or null), imageAlt, link, howMadeLink, tools.

const PORTFOLIO = [
  {
    id: "lab2-citations",
    week: 3,
    title: "Research and sourcing: checking AI citations",
    audience: "Technical",
    summary: "I had Claude produce five research citations on a narrow topic. All five were real papers with working DOIs, and every one had something wrong: a title, a sample size or the finding. Each was checked against its DOI record.",
    link: "../lab2-ai-limitations/README.md",
    howMadeLink: "artifacts/how-this-was-made.html#lab2-citations",
    tools: "Claude (Sonnet 5) on claude.ai, DOI records"
  },
  {
    id: "lab4-cowork-report",
    week: 9,
    title: "Data analysis: checking an AI-built report",
    audience: "Technical",
    summary: "Claude Cowork read a help desk ticket file and the service policy from my Google Drive and wrote a one-page Q3 report. A recount from the CSV matched every number, including 31 target breaches out of 154 valid tickets (20.1%).",
    link: "../lab4-helpdesk-audit/README.md",
    howMadeLink: "artifacts/how-this-was-made.html#lab4-cowork-report",
    tools: "Claude (Sonnet 5.5) on claude.ai, Cowork, Google Drive connector"
  },
  {
    id: "a2-ai-adoption-slides",
    week: 7,
    title: "Presentations: what AI adoption costs in power",
    audience: "Non-technical",
    summary: "Two slides on the resource cost of AI adoption, built from EIA's raw data. Virginia's commercial electricity sales rose 55% from 2019 to 2025. All 16 yearly totals in the chart were re-summed from the raw file and matched.",
    image: "a2-virginia-chart.png",
    imageAlt: "Line chart of Virginia commercial electricity sales from 2010 to 2025, rising from 48.0 to 83.6 terawatt-hours, with 2025 marked preliminary.",
    link: "../a2-ai-adoption/ai-adoption-slides.pdf",
    howMadeLink: "artifacts/how-this-was-made.html#a2-ai-adoption-slides",
    tools: "Claude (Sonnet 5.5 and Opus 5.5), EIA-861M data"
  },
  {
    id: "lab3-brand-skill",
    week: 5,
    title: "Brand and content: a brand-voice skill",
    audience: "Technical",
    summary: "A Claude skill that writes in the voice of a fictional bank, Sandbridge Bank & Trust, plus a style summary for it. Testing caught invented loan terms and a gold accent color that measured 2.96:1, too low for text.",
    image: "lab3-style-summary.png",
    imageAlt: "Cover and brand overview from the Sandbridge Bank & Trust style summary.",
    link: "../lab3-brand-skill/style-summary.pdf",
    howMadeLink: "artifacts/how-this-was-made.html#lab3-brand-skill",
    tools: "Claude (Sonnet 5) on claude.ai, Skills"
  },
  {
    id: "ic4-ai-knowledge",
    week: 8,
    title: "AI governance: my AI Knowledge handout",
    audience: "Non-technical",
    summary: "A one-page handout on how I use AI in business work, grouped into six business processes. Every item comes from my semester AI Use Log, where I record what I hand to AI, what I keep, and what I verified.",
    image: "ic4-ai-knowledge-handout.png",
    imageAlt: "Top of my one-page AI Knowledge handout, with the Research and sourcing and Data analysis and charts groups and their skill lists.",
    link: "../ic4-ai-knowledge/ai-knowledge-handout.pdf",
    howMadeLink: "artifacts/how-this-was-made.html#ic4-ai-knowledge",
    tools: "Claude (Opus 5.5), Claude Skills"
  }
];
