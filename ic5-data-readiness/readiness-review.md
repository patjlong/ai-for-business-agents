# IC-5 Readiness Check - Patrick Long

Industry: banking and financial services. Checked 2026-11-08.

What is in the kit: 2 security update sources (S1, S2), 10 reference documents (R01 to R10), 4 job descriptions (J1 to J4), and 8 task samples, 2 per task. 5 samples are real public data and 3 are synthetic. Item numbers match the provenance log.

## Duplicates

- S1 (KEV catalog): 1,769 rows, 0 repeated CVE IDs.
- J4-A (CFPB complaints): 25 rows, 0 repeated complaint IDs, and no two rows match apart from the ID.
- J2-A and J2-B (FDIC data): no repeated report dates.
- No two files in the kit are identical.
- Overlap, kept on purpose: 8 of the 10 newest items on S2 are "CISA Adds ... to Catalog" alerts, which repeat S1. I kept S2 because the other items are guidance that is not in KEV.
- Overlap, kept on purpose: R03 is the FDIC's plain-language statement on R01. It also gives the problem bank count (47 banks) in plain text.
- R09 already contains the 10-K, so there is no separate 10-K in the kit.

## Missing values

- S1: the CWE column is blank in 175 of 1,769 rows. Every other column is filled.
- J4-A: the tags column is blank in 18 of 25 rows. Blank means no tag, not missing data.
- J4-A: the public CFPB records I pulled do not include the customer's own words. The sample shows what each complaint was about, not what the customer wrote.
- J2-A and J2-B: 0 blank cells.
- J1-B mentions 2025 year-end statements that are not in the file. A real request often arrives like that, and a good review should ask for them.

## Contradictions

- S1 vs S2: for all 8 dates between Oct 26 and Nov 6, the number of entries S2 says CISA added matches the number of S1 entries with that date.
- R01 vs R03: both say $90.1 billion in Q2 2026 net income, a 1.37 percent ROA and one bank failure. They match.
- R01, PDF pages 4, 19, 23, 24 and 33: the hidden text layer in the page header still says "2025 QUARTER 2" above the visible "2026 QUARTER 2" header. Anyone who pastes the PDF text into an AI tool will get both years.
- J2-A, TowneBank: return on assets for the first half of 2026 (year-to-date, annualized) is 2.17 percent, against 0.78 percent for Q1 alone. Q2 net income alone is $193.2 million against $41.0 million in Q1, and Q2 noninterest income is $276.1 million against $88.0 million. The data does not say why. Check TowneBank's own Q2 release before treating it as a normal quarter.
- J2-A, TowneBank: total assets rose 13.6 percent from Dec 2025 to Mar 2026 and 7.8 percent from Jun to Sep 2025. Jumps that size usually mean a merger, so periods may not compare.
- J2-A and J2-B: income figures are year-to-date as filed. The June number is six months of income, not one quarter. Return on assets, return on equity, net interest margin and net charge-offs are year-to-date and annualized too. Both have to be split into quarters before comparing with the quarterly numbers in R01.
- J2-B vs R09 and R10: J2-B is Atlantic Union Bank, the bank. R09 and R10 are Atlantic Union Bankshares, the holding company. Their numbers will not tie exactly.
- Dates do not line up: the FDIC data ends June 30, 2026, while R10 covers the quarter ending Sept 30, 2026.

## Items that do not belong

- S1 covers every industry. Of the 30 entries added since Oct 9, 4 are Plex, a home media server that a bank would not run. Filter S1 to the vendors a bank uses before relying on it.
- J4-A is not all banks. 3 rows are Navy Federal Credit Union, and 5 are Block, PayPal, Novo and Klima, Peters & Daly, P.A., which do not appear to be banks. I kept them because a branch hears the same problems, but they should be filtered out for a bank-only view.
- R07 is from December 2024, more than a year older than every other item. I kept it because it is about AI in financial services directly.
- R08 is JPMorgan Chase, the largest U.S. bank. It is not a peer for a small business bank. It is in the kit for scale and for how a large bank talks about AI.
- J1-A, J1-B and J4-B are synthetic. Data Claude generated is not a fair test of Claude, so those three are for format only. Any test of Claude's output should use the real samples: J2-A, J2-B, J3-A, J3-B and J4-A.

## Verdict

Ready to use, with three fixes when the data gets used: derive standalone income from cumulative values and recompute ratios from quarter-level inputs, check TowneBank's Q2 2026 before treating it as normal, and filter KEV to bank vendors.
