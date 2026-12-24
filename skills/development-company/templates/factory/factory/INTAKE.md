# Intake  (anyone may add a request; the factory review triages; the owner decides)

Work requests for the factory, newest at the bottom. You can edit this file
straight on GitHub. The weekly factory review (`/development-company factory`)
triages each `New` request by the rules below and writes its status. Nothing
reaches a product until you add the routed line to that product's
`team/INBOX.md`; its product-manager then turns it into stories.

## Request format
```
### R-001 · <short title>
From: <owner | client or person's name> · Date: YYYY-MM-DD
Product: <a product in the Portfolio | new product | unsure>
Service: <a row of Services in factory/FACTORY.md>
What and why: <the outcome wanted, in the requester's words>
Done when: <how the requester will judge it>
Constraints: <deadline, budget, data involved (personal or regulated?), must-nots>
Status: New
```

## Triage rules
Statuses: `New → Needs-info | Triaged → Routed → S-0xx … → Done`, or
`Parked (revisit when <signal>)`, or `Declined: <reason>`.

1. **Complete?** No "What and why" or "Done when" → `Needs-info`, with the
   question for the requester.
2. **Fits?** Matches a Service and the Mission. If not, recommend
   `Declined: <reason>` under "Decisions only you can make"; you decide.
3. **Owner-only, never routed without your yes:** any request not from you;
   anything about money, a price, a contract or a promised date; personal or
   regulated data for a product without the `regulated-data-platform` preset;
   a new product repo; anything that changes a product's CLAUDE.md decisions.
4. **Route.** Pick the product whose `team/PRODUCT.md` it fits, then write the
   line for its inbox in the weekly report:
   `- YYYY-MM-DD · R-001 · <the request in one line> (Done when: <...>)`.
   Status `Triaged → <product>`. It becomes `Routed` once that line is in the
   product's `team/INBOX.md`, and `→ S-0xx` once its product-manager marks it
   processed (the story carries `Request: R-001`).
5. **Park** what fits but has no capacity this week, with the signal to revisit.
6. **Done** when every story it became is Done in the product's backlog.

## Requests

---
