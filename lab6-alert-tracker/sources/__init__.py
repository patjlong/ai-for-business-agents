"""Source registry. To add a source: write a parser with collect(), add it here, add it to config.json."""
from . import apple, fortinet, msrc
from .common import Item, SourceFailed

PARSERS = {
    "msrc_cvrf": lambda src, http, today, ctx: msrc.collect(src, http, today),
    "apple_security_releases": lambda src, http, today, ctx: apple.collect(src, http, today, ctx["known_keys"]),
    "fortinet_rss": lambda src, http, today, ctx: fortinet.collect(src, http, today, ctx["critical_cvss"]),
}

__all__ = ["PARSERS", "Item", "SourceFailed"]
