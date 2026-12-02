# Lab 5 · Banking prompt library

I developed prompts for a fictional regional bank. Each has an explicit task, required inputs, output format, and checks for the person reviewing it.

| Prompt | Task |
| --- | --- |
| [P01](prompts/p01.md) | Loan request intake |
| [P02](prompts/p02.md) | Quarterly call report trend |
| [P03](prompts/p03.md) | Industry or earnings brief |
| [P04](prompts/p04.md) | Internal complaint triage |
| [P05](prompts/p05.md) | Customer acknowledgment draft |
| [P06](prompts/p06.md) | Compare approved terms with a draft commitment letter |
| [P07](prompts/p07.md) | Extract findings and actions from an audit excerpt |
| [P08](prompts/p08.md) | Reconcile a teller drawer report |

The [de-identified test log](test-log.csv) preserves 26 self-tests, two peer tests, and one verification record. My [iteration notes](workbook-reflection.md) describe why I split the complaint workflow and how a failed acknowledgment test changed the third version. Claude assisted prompt development and the original test runs. Packaging verified the exported records and versions offline.
