# Lab 4 · Auditing an AI-built help desk report

I used Claude Cowork and a Drive connector to turn a ticket CSV and service policy into a quarterly report. The first tool call returned a clipped policy preview. The full policy was needed for reporting rules. A separate search reached the whole Drive and did not find a usable satisfaction metric.

| Recount from course data | Result |
| --- | --- |
| In-quarter distinct tickets | 159 |
| Valid closed tickets | 154 |
| Mean resolution time | 46.70 hours |
| Target breaches | 31 of 154 (20.1%) |
| Hardware breaches | 9 of 31 (29.0%) |

I checked the duplicate and quarter boundaries, normalized category labels, and counted open tickets separately from resolution metrics. An invalid close time also excluded a ticket from those metrics. The report counted four open tickets, whose age deserved separate attention.

Claude assisted the original workflow and recount. Run `python recount.py path/to/tickets.csv` with Python 3.12 and the original export to reproduce the figures. Packaging reproduced the counts from the read-only course copy. This edition includes the recount code and findings.
