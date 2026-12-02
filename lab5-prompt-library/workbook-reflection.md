# Prompt library iteration notes

P05, the customer acknowledgment email, changed the most. The first version put a note after the sign-off, so I added an email-only rule. In the next test, the note was gone, but the reply skipped the customer’s request for a call. Version 3 tells the model to answer requests for a call, a visit, or another contact method directly while sticking to the update time it was given. The retest answered the call request without promising a time.

I dropped the combined complaint-triage task from my earlier draft. It was trying to create an internal case record and an email to the customer in the same response. I split it into P04 and P05 because the two outputs have different audiences and checks. A supervisor can review the case facts and the wording of the email separately.

P08, the teller drawer balancing check, is the easiest to overtrust. The model calculated the $100 overage correctly in the synthetic case but did not identify the planted cause in deposit 2007. Before posting an overage or shortage, a supervisor should recount the drawer, rerun the journal total, and compare the keyed entries with the original deposit and withdrawal tickets.
