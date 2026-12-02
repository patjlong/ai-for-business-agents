"""Exercise the pipeline offline with synthetic parser results."""

import json
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from pypdf import PdfReader

import tracker
from sources import Item, SourceFailed


def windows(source, http, today, context):
    return [
        Item("Windows 11 24H2 (x64)", "Example update", today, "Critical",
             "https://example.org/vendor/advisory", today, "windows|fixture",
             critical=True),
    ]


def unavailable(source, http, today, context):
    raise SourceFailed("fixture timeout")


def empty(source, http, today, context):
    return []


def main():
    parsers = {
        "msrc_cvrf": windows,
        "apple_security_releases": unavailable,
        "fortinet_rss": empty,
    }
    with TemporaryDirectory(prefix="sandbridge-alert-fixture-") as tmp:
        root = Path(tmp)
        (root / "config.json").write_bytes((tracker.ROOT / "config.json").read_bytes())
        with patch.object(tracker, "ROOT", root), patch.dict(tracker.PARSERS, parsers, clear=True):
            args = Namespace(state=None)
            assert tracker.run(args) == 0
            pdf, = (root / "output").glob("*.pdf")
            report = PdfReader(pdf)
            assert len(report.pages) == 1
            text = report.pages[0].extract_text()
            assert "1 new updates | 1 critical" in text and "iOS FAILED" in text
            assert tracker.run(args) == 0
            repeat = PdfReader(pdf)
            assert len(repeat.pages) == 1
            text = repeat.pages[0].extract_text()
            assert "0 new updates | 0 critical" in text and "iOS FAILED" in text
            state = json.loads((root / "data/state.json").read_text(encoding="utf-8"))
            assert list(state["items"]) == ["windows|fixture"]
    print("PASS: 2 runs produced one-page PDFs. New, previously reported, and source failure verified.")


if __name__ == "__main__":
    main()
