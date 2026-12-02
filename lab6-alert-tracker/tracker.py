"""Collect official vendor advisories and write a local one-page PDF."""
import argparse
import json
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import report
from sources import PARSERS, SourceFailed
from store import Store

ROOT = Path(__file__).resolve().parent
MONTHS = ["Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.", "Nov.", "Dec."]
DAYS = ["Mon.", "Tue.", "Wed.", "Thu.", "Fri.", "Sat.", "Sun."]
SEV_RANK = {"Critical": 4, "Important": 3, "Moderate": 2, "Low": 1}


def ap_time(dt, weekday=True):
    """Tue., Nov. 10, 2026, 7:00 a.m. ET"""
    hour = dt.hour % 12 or 12
    clock = f"{hour}:{dt.minute:02d} {'a.m.' if dt.hour < 12 else 'p.m.'}"
    day = f"{DAYS[dt.weekday()]}, " if weekday else ""
    return f"{day}{MONTHS[dt.month - 1]} {dt.day}, {dt.year}, {clock} ET"


def priority_key(it):
    sev = it["severity"]
    score = SEV_RANK.get(sev, 0)
    if sev.startswith("CVSSv3 "):
        cvss = float(sev.split()[1])
        score = 4 if cvss >= 9 else 3 if cvss >= 7 else 2 if cvss >= 4 else 1
    if it["key"].startswith("ios|"):
        score = 3  # Apple gives no rating, but every listed release is a security fix to deploy
    return (not it["critical"], -int(it["release_date"].replace("-", "") or 0), -score)


def action_for(it, when):
    if it["key"].startswith("windows|"):
        return f"Apply {it['update'].split(' ')[0]} to {it['product']} {when}"
    if it["key"].startswith("ios|"):
        return f"Update iPhones and iPads to {it['update'].split(' and ')[0]} {when}"
    return f"Review {it['update'].split(':')[0]} ({it['product']}, {it['severity']}) {when}"


def run(args):
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    tz = ZoneInfo(cfg["timezone"])
    now = datetime.now(tz)
    today = now.date().isoformat()
    stamp = now.isoformat(timespec="seconds")
    store = Store(ROOT / (args.state or cfg["data_store"]))
    ctx = {"known_keys": store.known_keys(), "critical_cvss": cfg["report"]["critical_cvss_threshold"]}

    statuses, notes, all_items, ok_products = [], [], [], []
    for src in cfg["sources"]:
        try:
            items = PARSERS[src["type"]](src, cfg["http"], today, ctx)
        except SourceFailed as e:
            statuses.append(f"{src['name']}: FAILED ({e})")
            notes.append(f"{src['name']} FAILED: {e}. Its products are not reported in this run; nothing was carried over from earlier runs.")
            continue
        except Exception as e:  # parser bug or unexpected format: still a failed source, never dropped
            statuses.append(f"{src['name']}: FAILED (error)")
            notes.append(f"{src['name']} FAILED: could not parse the response ({type(e).__name__}).")
            (ROOT / cfg["log_dir"]).mkdir(exist_ok=True)
            (ROOT / cfg["log_dir"] / f"error_{today}_{src['id']}.txt").write_text(traceback.format_exc(), encoding="utf-8")
            continue
        statuses.append(f"{src['name']}: OK")
        ok_products += [p["label"] for p in src["products"]]
        if not items:
            notes.append(f"{src['name']}: retrieved and parsed; no tracked entries inside the {src.get('lookback_days')}-day window.")
        all_items += items

    rows = []
    for it in all_items:
        d = it.to_dict()
        d["label"] = store.label(it)
        rows.append(d)
    new = sorted([r for r in rows if r["label"] == "New"], key=priority_key)
    critical = [r for r in new if r["critical"]]
    new_products = {r["product"] for r in new}
    no_change = [p for p in ok_products if p not in new_products]
    prev = sum(1 for r in rows if r["label"] == "Previously reported")

    if store.last_run:
        coverage = "Since last run: " + ap_time(datetime.fromisoformat(store.last_run), weekday=False)
    else:
        coverage = "First run: entries published in each source's lookback window (Windows 40, iOS 60, Fortinet 30 days)"
    if new:
        top = action_for(new[0], "today" if new[0]["critical"] else "this week")
    elif any("FAILED" in s for s in statuses):
        top = "No new updates found; re-check the failed source by hand today"
    else:
        top = "No action needed; no new updates since last run"
    t = cfg["tracker"]
    header = {
        "title": cfg["report"]["title"], "prepared_for": cfg["prepared_for"], "generated": ap_time(now),
        "coverage": coverage, "counts": f"{len(new)} new updates | {len(critical)} critical", "top_action": top,
        "status": " | ".join(statuses),
        "generated_by": f"{t['name']} v{t['version']}, {t['build_path']}, built with {t['model']}",
        "notice": cfg["report"]["verification_notice"],
    }
    def why(r):
        if r["key"].startswith("fortinet|"):
            return ""
        return f" ({r['severity']}" + (f"; {r['note']}" if r["note"] else "") + ")"
    priority = [action_for(r, "today") + why(r) for r in critical[:6]]
    if len(critical) > 6:
        priority.append(f"{len(critical) - 6} more critical items are marked (critical) in the table below.")
    no_change_line = (", ".join(no_change) if no_change else "None; every tracked product has something new.") + \
        (f" ({prev} previously reported items still current at the source.)" if prev else "")
    if not new:
        notes.insert(0, "No new updates since last run.")

    out = ROOT / cfg["output_dir"]
    out.mkdir(exist_ok=True)
    pdf = out / f"Alert_Summary_{today}.pdf"
    shown, pages = report.build(pdf, header, priority, new, no_change_line, notes)
    if pages != 1:
        print(f"ERROR: summary is {pages} pages; expected one page.", file=sys.stderr)
        return 2

    store.record(all_items, stamp)
    store.save(stamp, {"run": stamp, "header": header, "items": rows,
                       "pdf": pdf.name, "rows_shown": shown})
    print(f"{header['counts']} | {header['status']}")
    print(f"PDF: {pdf} (1 page, {shown} of {len(new)} new rows shown)")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", help="Use a separate JSON state file")
    parser.add_argument("--no-send", action="store_true", help="Compatibility flag for local-only runs")
    sys.exit(run(parser.parse_args()))
