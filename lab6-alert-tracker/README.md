# Lab 6 · Sandbridge Alert Tracker

A one-page advisory report for a fictional bank's security operations team. It reads Microsoft MSRC, Apple security releases, and Fortinet PSIRT feeds, compares items against JSON history, and prioritizes new advisories. A failed source contributes no inferred updates or no-change status. Confirm details at the linked vendor source before acting.

## Run it offline

With Python 3.12 and the packages in `requirements.txt` installed, run `python selftest.py` from this directory. Synthetic source responses produced two one-page PDFs. The first run had one new critical update and one failed source. The second confirmed the update was previously reported.

For a live public-feed check, run `python tracker.py --no-send`. The command writes a PDF and saves state locally. Pass `--state PATH` to keep a separate history. The offline test uses stubbed parser results. This edition has no email integration. Claude Code assisted the original implementation.
