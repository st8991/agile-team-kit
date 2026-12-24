# Product vision  (owner writes this — the team reads it every day)

Time zone: <e.g. America/Chicago>   <!-- used for the Monday product sync -->

## What this product is
<!-- One or two sentences. -->

## Who uses it
<!-- Who, and what they're trying to get done. -->

## What "good" looks like in the next month
<!-- 3–5 concrete, checkable outcomes. Give a number where you can ("a new
     loan tape maps and ties to its purchase agreement in under a day"): the product manager turns each into a goal
     with a metric, baseline and target, and asks you to confirm the target. -->

## Must / must not
- Must: <e.g. everything tested; no test touches the live internet>
- Must not: <e.g. deploy anywhere public, add paid services, or spend money without asking me first>
- Must not: put real personal or regulated data in the repo, tests, fixtures,
  logs, issues or reports. Fixtures are synthetic.

## Regulated data (owner decides; the team never assumes)
<!-- The team reads this before any ticket that touches data. Leave `<…>` where
you haven't decided: the product manager turns each one into a question for you. -->
- **Sector packs:** <e.g. finance (distressed-loan private equity) and hospitality; or health, higher education, government, engineering and defense; or none>
- **Data subjects:** <e.g. borrowers named in loan tapes and servicer reports; limited partners; guests and staff; patients; students>
- **Regulations and contracts:** <e.g. SEC Regulation S-P (registered adviser), the GLBA Safeguards Rule, CFPB Regulation F for collected consumer loans, LP agreements, NDAs and loan sale agreements, PCI DSS, state privacy laws, HIPAA, FERPA, CMMC, ITAR, client agreements>
- **Sources:** <e.g. each seller's loan tape and loan files, servicer remittance reports, bank statements; Toast sales, labor, tips and catering exports; the format each one sends; how files arrive>
- **Who may see personal data:** <roles; everyone else sees de-identified data>
- **Retention:** <how long raw files and loaded data are kept, and how they are deleted>
- **De-identification standard:** <e.g. HIPAA Safe Harbor or expert determination, for analytics and model training>
- **Where data may live:** <e.g. our cloud account in one region; inside the customer's own boundary; never a developer laptop>
- **Compute:** <e.g. CPU only for now / approved GPU machine: model, driver and CUDA version>

## Tech constraints
See CLAUDE.md "Decisions already made". Ask me before changing any of them.
Data handling rules and the Definition of Done additions are in
`team/GOVERNANCE.md`.

---

## Owner decisions log
<!-- product-manager appends lasting decisions from INBOX and product syncs here:
- YYYY-MM-DD · <decision> (source: INBOX / product-sync/YYYY-MM-DD.md) -->
