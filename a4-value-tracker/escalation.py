"""Rechecked escalations and local mail staging. There is no outbound transport."""

import hashlib
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import report
from store import audit, save_json

@dataclass(frozen=True)
class MailProfile:
    inbox: str
    approver: str
    review_archive: str



def bp_change(current, prior):
    return int(((Decimal(current) - Decimal(prior)) * 100).quantize(Decimal("1"), ROUND_HALF_UP))


def trigger_checks(current, prior, floor, rule):
    rise = bp_change(current, prior)
    return rise >= rule["minimum_rise_bp"], Decimal(current) >= Decimal(floor)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stage(path, profile, mode, subject, body, attachment=None, final=False):
    filename = Path(path)
    if final and attachment is None:
        raise ValueError("Final notification requires the approved attachment")
    attachment_fields = None
    if attachment:
        attachment = Path(attachment).resolve()
        attachment_fields = {"file": str(attachment), "filename": attachment.name,
                             "sha256": digest(attachment)}
    payload = {
        "state": "LOCAL DRAFT", "mode": mode, "from_inbox": profile.inbox,
        "to": [profile.approver, profile.review_archive] if final else [profile.approver],
        "subject": (f"[{mode}] " if mode != "LIVE" else "") + subject,
        "text": body, "attachment": attachment_fields,
    }
    save_json(filename, payload)
    return payload


def consider(state, item, row, rule, now):
    current, previous = row["value"], row["previous"]
    if row["label"] == "Failed" or previous is None:
        return None
    ident = item["id"]
    active = state["active"].get(ident)
    floor = item["review_floor"]
    rise, threshold = trigger_checks(current, previous, floor, rule)
    if not threshold:
        state["active"].pop(ident, None)
        return None
    if active and bp_change(current, active["current"]) < rule["repeat_above_notice_bp"]:
        if rise or row["label"] == "No change":
            audit(state, now, "Duplicate skipped", item_id=ident, notice_id=active["id"], value=current)
        return None
    if not rise:
        return None
    return {
        "item_id": ident, "item": item["item"], "previous": previous, "current": current,
        "rise_bp": row["rise_bp"], "floor": floor, "min_rise_bp": rule["minimum_rise_bp"],
        "conditions": {"rise_at_least_minimum": rise, "at_or_above_floor": threshold},
        "source_url": item["source_url"], "source_as_of": row["as_of"],
        "date_retrieved": row["date_retrieved"], "field": item["field"],
    }


def draft_candidates(handoff, feed, cfg, reference, profile, state, run_dir, now, mode):
    dispositions = {}
    if not handoff:
        return dispositions
    second = feed.read(now)
    for index, candidate in enumerate(handoff, 1):
        ident = candidate["item_id"]
        verified = second["values"].get(candidate["field"])
        if verified is None or not second["as_of"] or second["as_of"] < candidate["source_as_of"]:
            state_reason = "Re-fetch failed; no memo drafted"
            dispositions[ident] = state_reason
            audit(state, now, state_reason, item_id=ident,
                  reason=second["error"] or "field absent or effective date regressed")
            continue
        checks = trigger_checks(verified, candidate["previous"], candidate["floor"], cfg["rule"])
        if not all(checks):
            dispositions[ident] = "Trigger cleared before draft"
            audit(state, now, dispositions[ident], item_id=ident, value=verified)
            continue
        active = state["active"].get(ident)
        if active and bp_change(verified, active["current"]) < cfg["rule"]["repeat_above_notice_bp"]:
            dispositions[ident] = "Duplicate skipped on re-fetch"
            audit(state, now, dispositions[ident], item_id=ident, notice_id=active["id"])
            continue
        nid = f"{cfg['last_name'].lower()}-{now:%Y-%m%d}-{index:02d}"
        if nid in state["notices"]:
            raise ValueError(f"Notice ID already used: {nid}")
        path = (run_dir / "notices" / nid).resolve()
        item = {
            **candidate, "id": nid, "current": verified, "mode": mode, "source_as_of": second["as_of"],
            "rise_bp": bp_change(verified, candidate["previous"]), "context": reference.get(ident),
            "folder": str(path), "created_at": now.isoformat(), "status": "Drafted",
            "receipt": None, "reminder_at": None,
        }
        # A missing business row is disclosed on the memo. The item is still based on the verified rate.
        name = f"{cfg['last_name']}_value_notification.pdf"
        doc = report.memo(path / "draft" / name, cfg, item, "DRAFT, pending approval", now.isoformat())
        criticality = (item["context"] or {}).get("criticality", "Not recorded")
        subject = f"[DRAFT, APPROVAL REQUIRED] {nid} | {item['item']} | {criticality}"
        item["draft"] = stage(path / "draft_email.json", profile, mode, subject,
                              "Please verify the linked source and reply APPROVE or REJECT on this thread.", doc)
        state["notices"][nid] = item
        state["active"][ident] = {"id": nid, "current": verified}
        dispositions[ident] = "Local draft staged"
        audit(state, now, "Drafted", item_id=ident, notice_id=nid, value=verified)
    return dispositions


def stamped(value):
    when = datetime.fromisoformat(value)
    if when.utcoffset() is None:
        raise ValueError("An explicit time-zone offset is required")
    return when


def bind_receipt(state, notice_id, receipt, profile, now):
    notice = state["notices"][notice_id]
    match = notice["draft"]
    if notice["receipt"]:
        if notice["receipt"] == receipt:
            return "Already bound"
        raise ValueError("Notice already bound to a different receipt")
    if (receipt["from_inbox"] != profile.inbox or receipt["recipient"] != profile.approver
            or receipt["subject"] != match["subject"] or receipt["text"] != match["text"]
            or receipt["attachment_sha256"] != match["attachment"]["sha256"]
            or digest(match["attachment"]["file"]) != match["attachment"]["sha256"]):
        raise ValueError("Verified AgentMail receipt does not match the staged draft")
    if not receipt["thread_id"].strip() or not receipt["message_id"].strip():
        raise ValueError("Both message ID and thread ID are required")
    if any(other["receipt"] and other["receipt"]["thread_id"] == receipt["thread_id"]
           for key, other in state["notices"].items() if key != notice_id):
        raise ValueError("Thread is already bound to another notice")
    at = stamped(receipt["sent_at"])
    if not stamped(notice["created_at"]) <= at <= now:
        raise ValueError("AgentMail send timestamp does not match the notice window")
    notice["receipt"] = dict(receipt)
    audit(state, now, "Owner supplied provider receipt", notice_id=notice_id,
          receipt_kind="fixture" if notice["mode"] == "TEST" else "manual")
    return "Bound"


def process_reply(state, cfg, notice_id, reply, profile, now):
    notice = state["notices"][notice_id]
    receipt = notice["receipt"]
    reply_id = reply["message_id"]
    if not reply_id.strip():
        raise ValueError("Reply message ID required")
    if reply_id in state["reply_ids"]:
        return audit(state, now, "Reply ignored", notice_id=notice_id, reason="Replay")
    state["reply_ids"].append(reply_id)
    action = reply["text"].lstrip().splitlines()[:1]
    time_received = stamped(reply["received_at"])
    reason = None
    if not receipt or reply["thread_id"] != receipt["thread_id"]:
        reason = "Wrong or unbound thread"
    elif reply["sender"].strip().lower() != profile.approver.lower():
        reason = "Wrong sender"
    elif reply_id == receipt["message_id"] or not stamped(receipt["sent_at"]) < time_received <= now:
        reason = "Reply timestamp or identity did not verify"
    elif notice["status"] != "Drafted":
        reason = "Notice already decided"
    elif not action or action[0].strip().upper() not in {"APPROVE", "REJECT"}:
        reason = "First line must be APPROVE or REJECT"
    if reason:
        return audit(state, now, "Reply ignored", notice_id=notice_id, reason=reason)
    if action[0].strip().upper() == "REJECT":
        notice["status"] = "Rejected"
        return audit(state, now, "Rejected", notice_id=notice_id, reply_message_id=reply_id,
                     reason="\n".join(reply["text"].strip().splitlines()[1:])[:500])
    approved = f"APPROVED by {cfg['approver']} at {time_received.isoformat()}"
    path = Path(notice["folder"])
    pdf = report.memo(path / "approved" / f"{cfg['last_name']}_value_notification.pdf",
                      cfg, notice, approved, now.isoformat())
    criticality = (notice["context"] or {}).get("criticality", "Not recorded")
    subject = f"[VALUE NOTIFICATION] {notice_id} | {notice['item']} | {criticality}"
    notice["final"] = stage(path / "final_email.json", profile, notice["mode"], subject,
                            "The named approver approved this notice on the verified draft thread.", pdf, final=True)
    notice["status"] = "Approved"
    return audit(state, now, "Approved", notice_id=notice_id, reply_message_id=reply_id,
                 delivery="Local final staged")


def reminders(state, profile, now):
    staged = []
    for nid, notice in state["notices"].items():
        receipt = notice["receipt"]
        if (receipt and notice["status"] == "Drafted" and not notice["reminder_at"]
                and now >= stamped(receipt["sent_at"]) + timedelta(hours=24)):
            path = Path(notice["folder"]) / "reminder_email.json"
            stage(path, profile, notice["mode"], f"[APPROVAL REMINDER] {nid} | {notice['item']}",
                  "The value notification is awaiting APPROVE or REJECT on the original thread.")
            notice["reminder_at"] = now.isoformat()
            audit(state, now, "Reminder staged", notice_id=nid, thread_id=receipt["thread_id"])
            staged.append(nid)
    return staged
