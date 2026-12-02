"""Sandbridge A4 tracker. Fetch public data and stage local artifacts only."""

import argparse
import csv
import json
import re
import socket
import sys
import tempfile
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from zoneinfo import ZoneInfo

import report
from escalation import (
    MailProfile, bind_receipt, bp_change, consider, draft_candidates, process_reply, reminders, stage,
)
from store import save_json, transaction

ROOT = Path(__file__).resolve().parent
MAX_XML_BYTES = 3_000_000


def load_inputs():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    reference = {}
    with (ROOT / "business_reference.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            ident = row["item_id"]
            if ident in reference:
                raise ValueError(f"Duplicate business reference: {ident}")
            reference[ident] = row
    source = cfg["source"]["url"]
    parsed = urlparse(source)
    if (parsed.scheme, parsed.netloc, parsed.path) != (
        "https", "home.treasury.gov", "/resource-center/data-chart-center/interest-rates/pages/xml"
    ):
        raise ValueError("Source is not the documented U.S. Treasury XML service")
    ids = {item["id"] for item in cfg["items"]}
    expected = {item["field"] for item in cfg["items"]}
    if not 5 <= len(cfg["items"]) <= 10 or len(ids) != len(cfg["items"]) or len(expected) != len(ids):
        raise ValueError("Configure 5 to 10 unique items and numeric fields")
    for item in cfg["items"]:
        if (item["source_url"] != source or item["unit"] != "percent"
                or not re.fullmatch(r"BC_[A-Z0-9]+", item["field"])
                or numeric(item["review_floor"]) is None):
            raise ValueError(f"Invalid configuration for item {item['id']}")
    rule = cfg["rule"]
    if any(type(rule[key]) is not int or rule[key] < 1
           for key in ("minimum_rise_bp", "repeat_above_notice_bp")):
        raise ValueError("Trigger increments must be positive whole basis points")
    profile = MailProfile(**cfg["mail_profile"])
    return cfg, reference, profile


def numeric(value):
    if value is None:
        return None
    try:
        parsed = Decimal(value)
        if not parsed.is_finite() or not Decimal("-50") <= parsed <= Decimal("100"):
            return None
        return str(parsed.quantize(Decimal(".01")))
    except (ValueError, InvalidOperation, TypeError):
        return None


def failed(reason, now):
    return {"values": {}, "as_of": None, "retrieved": now.isoformat(), "error": reason}


class TreasuryFeed:
    def __init__(self, config):
        self.source = config["source"]
        self.fields = [item["field"] for item in config["items"]]

    def read(self, now):
        url = self.source["url"]
        request = Request(url, headers={
            "User-Agent": "Sandbridge Value Tracker (CIS 498 coursework)",
            "Accept": "application/atom+xml, application/xml, text/xml",
        })
        try:
            with urlopen(request, timeout=15) as response:
                if response.geturl() != url:
                    return failed("Unexpected source destination", now)
                raw = response.read(MAX_XML_BYTES + 1)
            retrieved = datetime.now(now.tzinfo)
            if len(raw) > MAX_XML_BYTES or b"<!DOCTYPE" in raw.upper():
                return failed("Invalid or oversize XML", retrieved)
            root = ElementTree.fromstring(raw)
        except HTTPError as error:
            return failed(f"HTTP {error.code}", now)
        except (URLError, TimeoutError, socket.timeout) as error:
            cause = getattr(error, "reason", error)
            return failed("Source timeout" if isinstance(cause, TimeoutError) else "Source connection failed", now)
        except ElementTree.ParseError:
            return failed("Invalid XML", now)
        rows = []
        for element in root.findall(".//{*}properties"):
            fields = {cell.tag.rsplit("}", 1)[-1]: cell.text for cell in element}
            try:
                effective = date.fromisoformat(fields[self.source["as_of_field"]][:10])
            except (KeyError, TypeError, ValueError):
                continue
            if effective <= now.date():
                rows.append((effective, fields))
        if not rows:
            return failed("No effective date returned", retrieved)
        effective, row = max(rows, key=lambda rec: rec[0])
        if (now.date() - effective).days > self.source["max_age_days"]:
            return failed("Latest effective date is too old", retrieved)
        values = {f: v for f in self.fields if (v := numeric(row.get(f))) is not None}
        return {
            "as_of": effective.isoformat(), "retrieved": retrieved.isoformat(), "values": values,
            "error": None if values else "No numeric values in the latest published row",
        }


def comparison(item, saved, observation):
    value = observation["values"].get(item["field"])
    item_id = item["id"]
    r = {"item_id": item_id, "item": item["item"], "value": value, "unit": item["unit"],
         "as_of": observation["as_of"], "source_time": "Not stated", "source_url": item["source_url"],
         "date_retrieved": observation["retrieved"], "previous": None, "rise_bp": None,
         "relative_percent": None, "failure": None}
    if value is None:
        return {**r, "label": "Failed", "failure": observation["error"] or "No usable latest field"}
    if not saved:
        return {**r, "label": "New"}
    prior = saved[-1]["value"]
    p, v = Decimal(prior), Decimal(value)
    relative = ((v - p) * 100 / p).quantize(Decimal(".01"), ROUND_HALF_UP) if p else None
    return {**r, "previous": prior, "label": "No change" if p == v else "Changed",
            "rise_bp": bp_change(value, prior), "relative_percent": None if relative is None else str(relative)}


def run(cfg, reference, profile, feed, root, now, mode, run_key):
    root = Path(root)
    with transaction(root) as state:
        if run_key in state["runs"]:
            return state["runs"][run_key], True
        folder = root / "runs" / run_key
        obs = feed.read(now)
        rows, handoff = [], []
        for item in cfg["items"]:
            prior = state["history"].get(item["id"], [])
            row = comparison(item, prior, obs)
            rows.append(row)
            candidate = consider(state, item, row, cfg["rule"], now)
            if candidate:
                handoff.append(candidate)
            if row["label"] != "Failed":
                state["history"].setdefault(item["id"], []).append(row)
        proposed = draft_candidates(handoff, feed, cfg, reference, profile, state, folder, now, mode)
        reminders(state, profile, now)
        value_run = {
            "run_id": run_key, "mode": mode, "generated": now.isoformat(), "as_of": obs["as_of"],
            "rows": rows, "handoff": handoff, "changed": sum(r["label"] == "Changed" for r in rows),
            "failed": sum(r["label"] == "Failed" for r in rows), "dispositions": proposed,
            "output_dir": str(folder.resolve()), "delivery": "Local staging only",
        }
        save_json(folder / "escalations.json", handoff)
        title = f"Value_Tracker_Summary_{now:%Y-%m-%d}.pdf"
        pdf = report.daily(folder / title, cfg, value_run)
        subject = f"[Value Summary] {now:%Y-%m-%d} | {value_run['changed']} changed | {len(handoff)} escalated"
        stage(folder / "summary_email.json", profile, mode, subject,
              "Attached is the value tracker summary. Review the source links and any indicated source failures.", pdf)
        save_json(folder / "run.json", value_run)
        save_json(folder / "escalation_log.json", state["audit"])
        state["runs"][run_key] = value_run
        return value_run, False


def summary(result, reused):
    print(json.dumps({
        "date": result["run_id"], "source_effective_date": result["as_of"],
        "changed": result["changed"], "escalations": len(result["handoff"]),
        "failed": result["failed"], "reused": reused, "folder": result["output_dir"],
        "delivery": result["delivery"],
    }, indent=2))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    for name in ("probe", "preview", "scheduled"):
        sub.add_parser(name)
    for name in ("bind-receipt", "review-reply"):
        command = sub.add_parser(name)
        command.add_argument("notice")
        command.add_argument("record", type=Path)
    sub.add_parser("stage-reminders")
    args = cli.parse_args()
    cfg, refs, profile = load_inputs()
    now = datetime.now(ZoneInfo(cfg["timezone"]))
    feed = TreasuryFeed(cfg)
    live_root = ROOT / "runtime" / "live"
    if args.command == "probe":
        data = feed.read(now)
        print(json.dumps(data, indent=2))
        return int(len(data["values"]) != len(cfg["items"]))
    if args.command == "preview":
        root = ROOT / "runtime" / "preview"
        root.mkdir(parents=True, exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix="source-check-", dir=root))
        result, reused = run(cfg, refs, profile, feed, folder, now, "LIVE SOURCE PREVIEW", now.date().isoformat())
        summary(result, reused)
        return int(result["failed"] > 0)
    if args.command == "scheduled":
        key = now.date().isoformat()
        if key not in cfg["run_dates"]:
            print(f"Outside A4 scheduled dates: {key}")
            return 0
        try:
            result, reused = run(cfg, refs, profile, feed, live_root, now, "LIVE", key)
        except Exception as error:
            save_json(live_root / "errors" / f"{now:%Y%m%dT%H%M%S}.json",
                      {"at": now.isoformat(), "error": type(error).__name__, "reason": str(error)})
            raise
        summary(result, reused)
        return 2 if result["failed"] else 0
    with transaction(live_root) as state:
        if args.command == "stage-reminders":
            answer = reminders(state, profile, now)
        else:
            data = json.loads(args.record.read_text(encoding="utf-8"))
            if args.command == "bind-receipt":
                answer = bind_receipt(state, args.notice, data, profile, now)
            else:
                answer = process_reply(state, cfg, args.notice, data, profile, now)
        save_json(live_root / "review_log.json", state["audit"])
        print(json.dumps(answer, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
