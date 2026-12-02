# A4 · Sandbridge Treasury Value Tracker

A Python workflow that monitors the 1-, 3-, and 6-month and 1- and 2-year U.S. Treasury daily par yields for a fictional bank.

## Run it offline

With Python 3.12 and the packages in `requirements.txt` installed, run `python selftest.py` from this directory. The fixture suite passed four cases and eight additional checks. It prints a location in the OS temporary directory with TEST-marked reports and simulated local drafts. The [sample report](examples/treasury-summary-test.pdf) comes from the qualifying fixture's second day.

- Parse the latest Treasury XML row and compare against SQLite history. Reports label items **New**, **Changed**, **No change**, or **Failed**.
- Require a rise of at least 3 basis points and a yield at or above the configured floor. Recheck both conditions against the source before staging a draft.
- Suppress another active notice until an 8-basis-point increase above the prior notice. A drop below the floor clears its active state.
- Bind a recorded draft receipt to its exact content and PDF hash. Check the reply sender, thread, and timestamp before staging an approved memo. The demo profile uses fictional names and example.org addresses.

`tracker.py` ingests the feed, `escalation.py` handles approval state, `store.py` persists runs, and `report.py` renders PDFs. Codex drafted the spec prompts before implementation, and an AI coding assistant helped with the code. See [How I build with AI](../README.md#how-i-build-with-ai).

Optional `probe` and `preview` commands fetch the public feed for the configured year. The scheduled dates are the original classroom window. The workflow stages files locally and contains no outbound transport.
