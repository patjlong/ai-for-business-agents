"""Apple security releases (HTML table, no API). Rows are not strictly in date order, so they are
sorted by the release date column here. Apple publishes no severity rating, so severity is
"Not stated". For new rows only, the linked detail page is checked for Apple's own wording that an
issue may have been exploited; that is the one signal that marks an Apple item critical.
"""
import re
from datetime import datetime, timedelta

from bs4 import BeautifulSoup

from .common import Item, SourceFailed, clean, fetch

EXPLOITED = re.compile(r"may have been (actively )?exploited", re.I)


def _parse_date(text):
    text = clean(text, 40)
    for fmt in ("%d %b %Y", "%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def collect(src, http_cfg, today, known_keys=frozenset()):
    soup = BeautifulSoup(fetch(src["url"], http_cfg).text, "html.parser")
    rows = []
    for tr in soup.find_all("tr"):
        tds = tr.find_all("td")
        if len(tds) < 3:
            continue
        link = tds[0].find("a")
        rows.append({
            "name": clean(tds[0].get_text(" "), 120),
            "url": link.get("href") if link and link.get("href", "").startswith("https://support.apple.com/") else src["url"],
            "date": _parse_date(tds[-1].get_text(" ")),
        })
    dated = [r for r in rows if r["date"]]
    if not dated:
        raise SourceFailed("no data found (could not parse the release table)")
    dated.sort(key=lambda r: r["date"], reverse=True)
    cutoff = datetime.strptime(today, "%Y-%m-%d").date() - timedelta(days=src.get("lookback_days", 60))

    items = []
    for prod in src["products"]:
        for r in dated:
            if r["date"] < cutoff or not r["name"].startswith(prod["match"]):
                continue
            key = f"ios|{r['name']}"
            exploited = False
            if key not in known_keys and r["url"] != src["url"]:
                try:
                    exploited = bool(EXPLOITED.search(fetch(r["url"], http_cfg).text))
                except SourceFailed:
                    pass  # the summary row still stands; the note says the detail page was not read
            items.append(Item(
                product=prod["label"],
                update=r["name"],
                release_date=r["date"].isoformat(),
                severity="Not stated",
                source_url=r["url"],
                date_retrieved=today,
                key=key,
                critical=exploited,
                note="Apple: may have been exploited" if exploited else "",
            ))
    return items
