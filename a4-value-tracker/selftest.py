"""Run the four A4 cases with deterministic fixtures. No mail is transmitted."""

import json
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from pypdf import PdfReader

import report
from escalation import MailProfile, bind_receipt, digest, process_reply, reminders
from store import save_json, transaction
from tracker import ROOT, failed, load_inputs, numeric, run

FIXTURE_PROFILE = MailProfile("lab6-fixture@example.org", "approver-fixture@example.org",
                              "course-fixture@example.org")


class Feed:
    def __init__(self, *values):
        self.values = iter(values)

    def read(self, now):
        raw = next(self.values)
        if raw is None:
            return failed("Fixture timeout", now)
        return {
            "as_of": now.date().isoformat(), "retrieved": now.isoformat(), "error": None,
            "values": {k: v for k, raw_value in raw.items() if (v := numeric(raw_value)) is not None},
        }


def test_plan():
    cfg, references, _demo_profile = load_inputs()
    source = json.loads((ROOT / "fixtures" / "observations.json").read_text(encoding="utf-8"))
    base = source["baseline"]
    variants = {k: {**base, **v} for k, v in source["variants"].items()}
    work = Path(tempfile.mkdtemp(prefix="sandbridge-value-fixture-"))
    start = datetime(2026, 11, 30, 7, tzinfo=ZoneInfo(cfg["timezone"]))
    profile = FIXTURE_PROFILE
    results = []

    def step(folder, now, *observations):
        snapshot, reused = run(cfg, references, profile, Feed(*observations), work / folder, now,
                               "TEST", now.date().isoformat())
        result_folder = Path(snapshot["output_dir"])
        page = PdfReader(result_folder / f"Value_Tracker_Summary_{now:%Y-%m-%d}.pdf").pages
        assert len(page) == 1 and "TEST" in page[0].extract_text()
        assert f"{len(snapshot['handoff'])} escalated" in page[0].extract_text()
        staged = json.loads((result_folder / "summary_email.json").read_text(encoding="utf-8"))
        assert staged["subject"].startswith("[TEST] [Value Summary]")
        assert staged["attachment"]["sha256"] == digest(staged["attachment"]["file"])
        assert staged["to"] == [profile.approver]
        assert staged["state"] == "LOCAL DRAFT" and snapshot["delivery"] == "Local staging only"
        return snapshot, reused

    def seeded(folder):
        data, _ = step(folder, start, base)
        assert len(data["rows"]) == 5 and all(r["label"] == "New" for r in data["rows"])
        assert not data["handoff"]

    def bound(state, when):
        notice = next(iter(state["notices"].values()))
        assert notice["draft"]["subject"].startswith("[TEST] [DRAFT, APPROVAL REQUIRED]")
        assert notice["draft"]["to"] == [profile.approver]
        attachment = notice["draft"]["attachment"]
        doc = PdfReader(attachment["file"])
        assert len(doc.pages) == 1 and "TEST" in doc.pages[0].extract_text()
        receipt = {
            "from_inbox": profile.inbox, "recipient": profile.approver,
            "subject": notice["draft"]["subject"], "text": notice["draft"]["text"],
            "attachment_sha256": attachment["sha256"],
            "thread_id": "fixture-thread-1", "message_id": "fixture-message-1",
            "sent_at": (when + timedelta(minutes=1)).isoformat(),
        }
        assert bind_receipt(state, notice["id"], receipt, profile, when + timedelta(minutes=2)) == "Bound"
        return notice

    def reply(when, sender, thread="fixture-thread-1", rid="fixture-reply"):
        return {"sender": sender, "thread_id": thread, "message_id": rid, "text": "APPROVE",
                "received_at": (when + timedelta(minutes=3)).isoformat()}

    def record(case, expected, actual, evidence):
        results.append({"case": case, "expected": expected, "actual": actual, "status": "PASS",
                        "evidence": str(evidence.relative_to(work)), "mode": "TEST, local fixture"})

    day2 = start + timedelta(days=1)
    at_review = day2 + timedelta(minutes=4)
    seeded("qualify-and-duplicate")
    run1, _ = step("qualify-and-duplicate", day2, variants["qualified"], variants["qualified"])
    assert len(run1["handoff"]) == 1 and run1["handoff"][0]["item_id"] == "t1m"
    with transaction(work / "qualify-and-duplicate") as state:
        notice = bound(state, day2)
        assert process_reply(state, cfg, notice["id"], reply(day2, profile.approver), profile, at_review)["status"] == "Approved"
        final = notice["final"]
        assert final["to"] == [profile.approver, profile.review_archive] and final["state"] == "LOCAL DRAFT"
        assert final["subject"].startswith("[TEST] [VALUE NOTIFICATION]")
        assert "APPROVED by" in PdfReader(final["attachment"]["file"]).pages[0].extract_text()
        evidence = Path(notice["folder"]) / "final_email.json"
        record(1, "One draft and final held until approval in the matching thread",
               "One draft and one approved final staged, with fixture thread binding", evidence)
    day3, _ = step("qualify-and-duplicate", start + timedelta(days=2), variants["qualified"])
    duplicate, reused = step("qualify-and-duplicate", start + timedelta(days=2))
    assert reused and duplicate == day3 and not duplicate["handoff"]
    with transaction(work / "qualify-and-duplicate") as state:
        assert len(state["notices"]) == 1 and any(x["status"] == "Duplicate skipped" for x in state["audit"])
        record(3, "Unchanged repeat creates no second draft",
               "Single notice, duplicate recorded, same-day rerun reused identical snapshot",
               Path(day3["output_dir"]) / "escalation_log.json")

    seeded("single-condition")
    one, _ = step("single-condition", day2, variants["moved_only"])
    assert one["changed"] == 1 and not one["handoff"]
    assert one["rows"][1]["rise_bp"] == 3 and one["rows"][1]["value"] == "4.33"
    record(2, "Rise alone is recorded with no memo",
           "3 bp change below the 4.36% floor, empty handoff", Path(one["output_dir"]) / "run.json")

    seeded("wrong-sender")
    bad, _ = step("wrong-sender", day2, variants["wrong_sender_candidate"], variants["wrong_sender_candidate"])
    assert bad["handoff"][0]["item_id"] == "t3m"
    with transaction(work / "wrong-sender") as state:
        notice = bound(state, day2)
        event = process_reply(state, cfg, notice["id"], reply(day2, "other-fixture@example.org"), profile, at_review)
        assert event["status"] == "Reply ignored" and event["reason"] == "Wrong sender"
        wrong_thread = reply(day2, profile.approver, "another-fixture-thread", "fixture-reply-2")
        assert process_reply(state, cfg, notice["id"], wrong_thread, profile, at_review)["reason"] == "Wrong or unbound thread"
        assert notice.get("final") is None and not (Path(notice["folder"]) / "final_email.json").exists()
        assert len(reminders(state, profile, day2 + timedelta(hours=25))) == 1
        assert not reminders(state, profile, day2 + timedelta(hours=26))
        evidence = Path(bad["output_dir"]) / "fixture_reply_log.json"
        save_json(evidence, state["audit"])
        record(4, "Reply from another address is ignored and logged",
               "Wrong sender and wrong thread ignored, no final, one local reminder staged after 24 hours", evidence)

    seeded("cleared")
    cleared, _ = step("cleared", day2, variants["qualified"], variants["below_floor_on_refetch"])
    assert len(cleared["handoff"]) == 1 and cleared["dispositions"]["t1m"] == "Trigger cleared before draft"
    assert not (Path(cleared["output_dir"]) / "notices").exists()
    seeded("source-timeout")
    missing, _ = step("source-timeout", day2, None)
    assert missing["failed"] == 5 and all(row["value"] is None and row["previous"] is None for row in missing["rows"])
    seeded("missing-field")
    one_missing, _ = step("missing-field", day2, variants["missing_field"])
    assert one_missing["failed"] == 1 and one_missing["rows"][0]["label"] == "Failed"
    repeat = {**base, "BC_1MONTH": "4.38"}
    third, _ = step("qualify-and-duplicate", start + timedelta(days=3), repeat, repeat)
    assert len(third["handoff"]) == 1 and third["handoff"][0]["current"] == "4.38"
    step("qualify-and-duplicate", start + timedelta(days=4), base)
    reset, _ = step("qualify-and-duplicate", start + timedelta(days=5),
                    variants["qualified"], variants["qualified"])
    assert len(reset["handoff"]) == 1 and reset["handoff"][0]["current"] == "4.30"
    addl = ["re-fetch clears candidate", "source timeout writes failure report", "missing latest field stays Failed",
            "same-day idempotence", "wrong thread", "one reminder after 24 hours",
            "8 bp re-trigger", "below-floor reset"]
    results.sort(key=lambda r: r["case"])
    save_json(work / "fixture_results.json", {"mode": "TEST", "outbound_emails": 0,
                                            "cases": results, "additional_checks": addl})
    lines = ["# A4 fixture results", "", "TEST data and local staged files. Addresses and provider receipts are simulated.",
             "", "| Case | Expected | Actual | Result | Evidence |", "|---|---|---|---|---|"]
    for row in results:
        lines.append(f"| {row['case']} | {row['expected']} | {row['actual']} | {row['status']} | {row['evidence']} |")
    lines.extend(["", "Additional checks passed: " + ", ".join(addl) + ".", ""])
    (work / "Test Results.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"fixture_cases": len(results), "passed": all(row["status"] == "PASS" for row in results),
                      "additional_checks": len(addl), "results": str(work)}, indent=2))


if __name__ == "__main__":
    test_plan()
