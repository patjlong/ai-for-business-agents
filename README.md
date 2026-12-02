# AI for Business Agents

Two Python trackers for a fictional bank, plus work samples showing how I verified AI-assisted research, reporting, and decisions.

Patrick Long | James Madison University | CIS/BSAN 498, AI for Business | Fall 2026

## What it does

- Tracks five Treasury yields and stages escalation drafts for human review.
- Turns official vendor advisories into a one-page report for security operations.
- Documents citation checks, a ticket report recount, and prompt revisions with test records.
- Presents selected work and its AI disclosures in a browser-based portfolio.

## Why I built it

I wanted to see how far I could take a recurring business task before it needed human judgment. A fictional bank gave me a setting where a wrong number, missed source failure, or premature escalation has a clear consequence.

## How I build with AI

I don't build with one coding assistant. I combine several: Claude Code, Codex, Gemini through Antigravity, Grok (the Grok CLI and my Grok Bot), local Qwen models, Inkling 2 Mini models that I run with llama.cpp on my own Mac mini, and other open source tools. That is my general practice. Not every one of them worked on this project.

These tools worked on this project. I chose the business problems and directed the design and controls.

- Claude Code built the Lab 6 alert tracker in Python from a spec prompt I wrote first. Claude Opus 5.5 was the model behind it. The tracker itself does not call a language model when it runs.
- Codex drafted both A4 spec prompts, for the tracker and the escalation workflow, before the A4 code was written. An AI coding assistant then helped with the A4 Python code, but my original A4 folder does not record which one.
- Claude (Sonnet 5 and Sonnet 5.5 on claude.ai, and Opus 5.5), with Claude Skills and Claude Cowork, supported the course work samples (A2, Labs 2 to 5, IC-4, IC-5 and the A3 site). Claude ran or helped run the labs, drafted content and charts, recounted the Lab 4 report and re-summed the A2 chart values. Each project's README and the A3 site's notes on how each piece was made give the details.

This portfolio copy was prepared by Codex, reviewed independently by Grok (a different model family), and orchestrated and leak-screened by Claude Code.

## Project index

| Assignment | What it does | Tech | Status |
| --- | --- | --- | --- |
| [A4 · Treasury Value Tracker](a4-value-tracker/) | Monitors five U.S. Treasury maturities and stages threshold-based drafts. [Fixture report](a4-value-tracker/examples/treasury-summary-test.pdf) | Python, XML, SQLite, ReportLab | Offline fixture suite passed |
| [Lab 6 · Sandbridge Alert Tracker](lab6-alert-tracker/) | Summarizes new vendor advisories and source health. | Python, HTTP, RSS, JSON, ReportLab | Offline smoke test passed |
| [A3 · Portfolio site](a3-portfolio-site/) | Displays selected work and explains how each piece was produced and checked. | HTML, CSS, JavaScript | Browser smoke test passed |
| [A2 · AI adoption and electricity demand](a2-ai-adoption/) | Charts Virginia commercial electricity sales for a business audience. | EIA-861M, CSV, PowerPoint, Claude | Slides and chart data checked |
| [Lab 2 · Citation verification](lab2-ai-limitations/) | Checks AI-suggested citations against original records. | Claude, DOI records | Experiment write-up and audit table |
| [Lab 3 · Brand voice skill](lab3-brand-skill/) | Defines a fictional bank's voice and rules for unsupported claims. | Claude Skills, contrast checks | Skill and style summary |
| [Lab 4 · Help desk report audit](lab4-helpdesk-audit/) | Verifies a quarterly ticket report and documents tool scope. | Claude Cowork, Python, CSV | Write-up and reproduced recount |
| [Lab 5 · Prompt library](lab5-prompt-library/) | Tests reusable banking prompts and tracks revisions. | Markdown, CSV, Claude | Eight templates and test log |
| [IC-4 · AI knowledge handout](ic4-ai-knowledge/) | Shows how I use and disclose AI across business tasks. | Claude, PDF | One-page work sample |
| [IC-5 · Banking data readiness](ic5-data-readiness/) | Audits banking data provenance and fitness for analysis. | CSV, FDIC, CFPB, CISA, O*NET | Provenance and readiness review |

## Architecture

```mermaid
flowchart LR
    T[U.S. Treasury XML] --> A[A4 yield tracker]
    A <--> S[(SQLite history)]
    A --> AP[PDF and local approval drafts]
    V[Vendor advisory feeds] --> L[Lab 6 alert tracker]
    L <--> J[(JSON state)]
    L --> LP[Advisory summary PDF]
    E[Course work samples] --> P[A3 portfolio and disclosures]
```

| Component | Responsibility |
| --- | --- |
| Tracker inputs | Parse official public feeds. Offline tests inject controlled observations. |
| History and rules | Compare current data with saved observations, surface source failures, and apply explicit review thresholds. |
| Review surfaces | Make results inspectable using source-linked reports, fixtures, and case studies. |

## How it works

A4 tracks source freshness and flags failed observations. A candidate must meet a minimum rise and a maturity-specific floor. A second source check precedes draft generation, and an approved memo requires a matching recorded reply. Lab 6 uses stable advisory and product identifiers to avoid repeating alerts. It reports source status alongside new advisories.

## Quickstart and tests

Requires Python 3.12 and the dependencies in each tracker's `requirements.txt`. Run the following from the repository root in separate Python environments if installing both sets of dependencies.

```sh
cd a4-value-tracker
python selftest.py
```

```sh
cd lab6-alert-tracker
python selftest.py
```

A4 passed four fixture cases and eight additional checks. Lab 6 produced two one-page PDFs and verified new, repeat, and failed-source behavior. To browse A3, open [index.html](a3-portfolio-site/index.html) in a JavaScript-enabled browser from a local checkout.

## Status and limitations

These are classroom prototypes and work samples. The tracker checks use fixtures. A4's live configuration uses the 2026 Treasury feed and original scheduled dates. Provider receipts and replies in the A4 tests are simulated. Lab 6 tests the report pipeline with stubbed parser results. See each project for its verification scope.

## Repo layout

```text
.
|-- README.md
|-- REFLECTION.md
|-- LICENSE
|-- docs/                Desktop and mobile browser captures
|-- a2-ai-adoption/       Slides and chart inputs
|-- a3-portfolio-site/    Static site and disclosures
|-- a4-value-tracker/     Tracker, fixtures, and sample report
|-- lab2-ai-limitations/  Citation audit
|-- lab3-brand-skill/     Skill and style summary
|-- lab4-helpdesk-audit/  Case study and recount
|-- lab5-prompt-library/  Templates and test log
|-- lab6-alert-tracker/   Tracker, parsers, and smoke test
|-- ic4-ai-knowledge/     One-page handout
`-- ic5-data-readiness/  Provenance and readiness review
```

[Reflection](REFLECTION.md) | [MIT license](LICENSE) for original repository material
