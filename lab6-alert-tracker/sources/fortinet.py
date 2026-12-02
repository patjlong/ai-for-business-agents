"""Fortinet PSIRT advisories RSS (industry category: Network and security devices).

Each advisory's description names the affected product and gives a CVSSv3 score. An advisory is
kept when its title or description names a tracked product. Severity is the CVSSv3 score as
published in the feed.
"""
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime

from bs4 import BeautifulSoup

from .common import Item, SourceFailed, clean, fetch

CVSS = re.compile(r"CVSSv3 Score:\s*([0-9]+(?:\.[0-9])?)", re.I)


def collect(src, http_cfg, today, critical_cvss=9.0):
    try:
        root = ET.fromstring(fetch(src["url"], http_cfg).content)
    except ET.ParseError:
        raise SourceFailed("could not parse the RSS feed")
    entries = root.findall("./channel/item")
    if not entries:
        raise SourceFailed("no data found (empty feed)")
    cutoff = datetime.strptime(today, "%Y-%m-%d").date() - timedelta(days=src.get("lookback_days", 30))

    items = []
    for e in entries:
        title = clean(e.findtext("title"), 110)
        link = (e.findtext("link") or "").strip()
        if not link.startswith("https://fortiguard.fortinet.com/psirt/"):
            continue
        try:
            published = parsedate_to_datetime(e.findtext("pubDate")).date()
        except (TypeError, ValueError):
            continue
        if published < cutoff:
            continue
        desc = BeautifulSoup(e.findtext("description") or "", "html.parser").get_text(" ")
        haystack = f"{title} {desc}"
        m = CVSS.search(" ".join(desc.split()))
        score = float(m.group(1)) if m else None
        advisory = link.rsplit("/", 1)[-1]
        for prod in src["products"]:
            if any(word.lower() in haystack.lower() for word in prod["match"]):
                items.append(Item(
                    product=prod["label"],
                    update=f"{advisory}: {title}",
                    release_date=published.isoformat(),
                    severity=f"CVSSv3 {m.group(1)}" if m else "Not stated",
                    source_url=link,
                    date_retrieved=today,
                    key=f"fortinet|{advisory}",
                    critical=score is not None and score >= critical_cvss,
                ))
                break  # one row per advisory, under the first tracked product it names
    return items
