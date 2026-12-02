"""Windows: Microsoft Security Response Center CVRF API (no key required).

One item per tracked product per cumulative update (KB). The newest KB in each monthly document is
the current cumulative update for that product. Severity is the highest MSRC severity among the CVEs
that KB fixes for that product.
"""
from datetime import datetime, timedelta, timezone

from .common import Item, SourceFailed, fetch

SEVERITY_RANK = {"Critical": 4, "Important": 3, "Moderate": 2, "Low": 1}


def _build_tuple(build):
    try:
        return tuple(int(p) for p in str(build).split("."))
    except ValueError:
        return (0,)


def collect(src, http_cfg, today):
    listing = fetch(src["url"], http_cfg, accept="application/json").json().get("value", [])
    if not listing:
        raise SourceFailed("no data found (empty update list)")
    cutoff = datetime.now(timezone.utc) - timedelta(days=src.get("lookback_days", 40))
    recent = []
    for doc in listing:
        try:
            initial = datetime.fromisoformat(doc["InitialReleaseDate"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            continue
        if initial >= cutoff and "Security Updates" in (doc.get("DocumentTitle") or ""):
            recent.append(doc)
    if not recent:
        raise SourceFailed(f"no data found (no monthly release in the last {src.get('lookback_days', 40)} days)")

    items = []
    for doc in sorted(recent, key=lambda d: d["InitialReleaseDate"]):
        cvrf = fetch(doc["CvrfUrl"], http_cfg, accept="application/json").json()
        names = {p["ProductID"]: p["Value"] for p in cvrf.get("ProductTree", {}).get("FullProductName", [])}
        release_date = doc["InitialReleaseDate"][:10]
        note_url = src["release_note_url"].format(doc_id=doc["ID"])
        for prod in src["products"]:
            ids = {pid for pid, name in names.items() if name == prod["match"]}
            if not ids:
                continue
            kbs = {}  # kb -> {"build":..., "sev": rank, "cves": n, "exploited": n}
            for vuln in cvrf.get("Vulnerability", []):
                fixed_by = None
                for rem in vuln.get("Remediations", []):
                    if rem.get("Type") == 2 and ids & set(rem.get("ProductID", [])):
                        kb = str(rem.get("Description", {}).get("Value", "")).strip()
                        if kb.isdigit():
                            fixed_by = (kb, rem.get("FixedBuild") or "")
                if not fixed_by:
                    continue
                kb, build = fixed_by
                rec = kbs.setdefault(kb, {"build": build, "sev": 0, "cves": 0, "exploited": 0})
                if _build_tuple(build) > _build_tuple(rec["build"]):
                    rec["build"] = build
                rec["cves"] += 1
                for t in vuln.get("Threats", []):
                    if t.get("Type") == 3 and ids & set(t.get("ProductID", [])):
                        rec["sev"] = max(rec["sev"], SEVERITY_RANK.get(t.get("Description", {}).get("Value", ""), 0))
                    if t.get("Type") == 1 and "Exploited:Yes" in t.get("Description", {}).get("Value", ""):
                        rec["exploited"] += 1
            if not kbs:
                continue
            kb, rec = max(kbs.items(), key=lambda kv: _build_tuple(kv[1]["build"]))
            # Severity and counts cover every CVE this month that the product needs, which the
            # newest cumulative update includes.
            top = max(r["sev"] for r in kbs.values())
            exploited = sum(r["exploited"] for r in kbs.values())
            cves = sum(r["cves"] for r in kbs.values())
            severity = next((k for k, v in SEVERITY_RANK.items() if v == top), "Not stated")
            build = rec["build"].replace("10.0.", "") if rec["build"] else ""
            items.append(Item(
                product=prod["label"],
                update=f"KB{kb}" + (f" (build {build})" if build else ""),
                release_date=release_date,
                severity=severity,
                source_url=note_url,
                date_retrieved=today,
                key=f"windows|{prod['match']}|KB{kb}",
                critical=severity == "Critical" or exploited > 0,
                note=(f"MSRC lists {exploited} exploited CVE" + ("s" if exploited != 1 else "")) if exploited else "",
                extra={"msrc_doc": doc["ID"], "cves": cves, "exploited": exploited},
            ))
    if not items:
        raise SourceFailed("no data found (tracked Windows versions not in recent releases)")
    return items
