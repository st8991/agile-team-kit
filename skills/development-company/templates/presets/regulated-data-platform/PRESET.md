# Preset: regulated data platform

For products that ingest, store, transform or model **personal or regulated
data** in high-regulation settings: finance (distressed-loan private equity first),
hospitality, health care, universities, government, and engineering and
defense. The base rules here apply to every sector; **sector packs** (below)
add each sector's data classes, rules and operating limits on top. The
examples use the first customers' data: a boutique distressed-loan fund's
loan tapes (each seller's spreadsheet of every loan in a pool, in its own
layout), the loan files behind them, monthly servicer remittance reports and
bank statements, and a hospitality group's
Toast POS sales, catering and event bookings, labor and tips, and inventory
across locations; change them for other data.

`/development-company setup` offers this preset. If the owner picks it, setup:

1. Copies the base template as usual, then copies the files under `team/` here
   **in place of** the base files with the same path (`team/PRODUCT.md`) and adds
   the new ones (`team/GOVERNANCE.md`, `team/governance/`). Files the owner
   already has are never overwritten, as in normal setup.
2. Records `Preset: regulated-data-platform` under "Team settings" in
   `team/CONVENTIONS.md`, so `/development-company templates` compares against
   this preset later.
3. Asks the "Setup questions" below, then offers the three starters as the
   default answers to setup's questions. The owner edits or replaces them;
   nothing here is project data.

The preset adds no agents and no hooks and changes no guardrail. It works
through `team/GOVERNANCE.md`, which the team's process reads when it exists:
TEAM.md adds its "Definition of Done additions" to the Definition of Done, the
tech lead flags tickets that touch classified fields, the security-engineer
and data-scientist gate them, and the code reviewer checks its generated-code
rule.

## Setup questions
Ask one at a time; write each answer where it says. Never guess: a skipped
answer stays `<…>` and becomes a question for the owner.
- Which sectors apply (finance, hospitality, health, higher education,
  government, engineering and defense; one or more, or none)? → the "Sector
  packs" line of `team/PRODUCT.md` "Regulated data", and one row per chosen
  pack, copied from the table below, in `team/GOVERNANCE.md` "Sector packs".

## Sector packs
A pack is a starting checklist, not legal advice: the owner (and their counsel)
confirms which rules apply and records it in `team/PRODUCT.md`. A pack adds
data classes to "Classification", tightens the `team/GOVERNANCE.md` sections it
names, and its rules join the Definition of Done.

| Pack | Rules | Data classes | Tightens in GOVERNANCE.md | Operating limits |
|---|---|---|---|---|
| health | HIPAA Privacy and Security Rules; 42 CFR Part 2 for substance use disorder treatment records | `PHI` | Classification (Part 2 records tagged apart); Access, de-identification and audit (minimum necessary, HIPAA de-identification); Models (de-identified training data) | A signed BAA before any vendor or hosted service touches PHI; Part 2 records stay segmented |
| finance | SEC Regulation S-P for registered investment advisers (as amended in 2024: a written incident response program, notice to affected individuals within 30 days of discovering unauthorized access to sensitive customer information, service-provider oversight); the GLBA Safeguards Rule for firms under the FTC (a named qualified individual, encryption, MFA, FTC notice within 30 days of a notification event affecting 500 or more consumers); the CFPB's Regulation F (Fair Debt Collection Practices Act) where consumer loans are collected, including no suits over time-barred debt; LP agreements, side letters, NDAs and loan sale agreements for fund, LP, seller and deal confidentiality | `nonpublic personal information` (borrower names, contact details, balances, payment histories), `deal confidential` (loan tapes, bid prices, LP identities, deal terms) | Classification (borrower fields tagged on every tape); Access, de-identification and audit (MFA, encryption, audit; access per fund and per pool; borrower fields masked by default); Reconciliation (tape loan count and unpaid principal balance to the purchase agreement; each servicer remittance rolled forward loan by loan, beginning balance less payments and charge-offs equals ending balance; remittances to bank deposits); Generated code (reviewed, evidenced changes to tape mappings and roll-forward logic) | Each fund's and pool's data is walled off by role; each loan carries its statute-of-limitations date, and the product flags loans near or past it before any collection step; `deal confidential` data trains or tunes no model shared across clients without an owner decision; the notice clock starts at discovery |
| hospitality | PCI DSS v4.0.1: card data stays with the processor (for example Toast), so the product never stores card numbers, track data or security codes, only processor tokens; state privacy laws for guest and employee personal data (the owner lists the states; for example Illinois BIPA for a biometric time clock); state wage, hour and tip rules for labor data | `personal` (guests, employees), `cardholder data` (never stored) | Classification (no field may hold `cardholder data`); Access, de-identification and audit (pay and tips only for payroll roles; guest contact data used only for the purpose collected); Reconciliation (POS sales to processor deposits and the general ledger, per location and roll-up) | Integrations read POS and processor APIs and exports with tokens only, keeping the product out of cardholder-data scope; guest marketing only with the guest's consent |
| higher education | FERPA school-official exception: the product performs a function staff would otherwise do, is under the school's direct control for the records, uses them only for that purpose and does not redisclose them, and meets the school's annual-notice criteria for school officials | `education record` | Classification; Access, de-identification and audit (purpose limits, no redisclosure); Models (no training beyond the school's purpose) | Runs under the school's direct control; its contract names the purpose |
| government | FedRAMP for cloud services to federal agencies; the FedRAMP 20x self-hosted options are still in development, so check status before relying on them | `CUI` where data is marked, plus the agency's own classes | Access, de-identification and audit (its "Secrets and keys" rule: FIPS-validated crypto) | Deploys inside the agency's authorized boundary or an authorized cloud |
| engineering and defense | CMMC 2.0 on NIST SP 800-171 for CUI (Phase 1 in effect from Nov 10, 2025); ITAR: encrypted technical data that is stored or sent is not an export only with end-to-end FIPS 140-validated encryption and no storage in a 22 CFR 126.1 country | `CUI`, `ITAR technical data` | Classification; Access, de-identification and audit (US-person access; FIPS 140-validated crypto under "Secrets and keys"); Models (no hosted model or fallback) | US-person-only operators and support for ITAR data; no storage in 126.1 countries; no hosted fallback for CUI or ITAR data |

## Starter: Roadmap (for CLAUDE.md)

Data lineage is the first-class requirement: every pillar below emits
column-level lineage from day one, so any output value, index entry or model
traces back to the source records, code version and parent model it came from.
The product pillars are indexing, workflow development, model tuning, model
selection and parameter compression; the governance items make them
trustworthy.

1. **Foundation:** build, lint and test from the repo root; the validation
   ladder in CI on pull requests; a seeded synthetic-data generator so no test
   or fixture ever holds real personal data.
2. **Lineage and governance core:** column-level lineage from every step that
   writes data (OpenLineage run events with the column-lineage facet, or the
   format the lineage ADR picks), a lineage store that answers "where did this
   value come from?" and "what is built on this file?", data classification for
   every field, data contracts per source and per output, and an append-only
   audit log of who read personal data.
3. **Intake:** a landing zone that keeps each source file unchanged with its
   checksum, records where it came from, and reconciles control totals (record
   counts, amount sums) before anything loads. A mismatch quarantines the file.
4. **Parsers and canonical model:** one parser per source format into one
   versioned canonical model (for example one loan-level record every seller's
   tape and servicer report maps to, or one sales, labor and inventory model that
   rolls every location up). Start with the source the first customer sends.
5. **Data truth:** quality rules per contract, a reconciliation report per
   load (for example tape totals to the purchase agreement, servicer remittances
   to bank deposits, or POS
   sales to processor deposits), quarantine and replay from the unchanged
   source file.
6. **Indexing of external sources:** incremental, checksum-based indexes over
   sources that stay where they are (a warehouse, a bucket, an accounting
   system or POS export). Each object is keyed by its content checksum, so
   only changed objects are re-indexed; the index keeps compressed summaries
   (schema, column statistics, min/max, bloom filters, embeddings where
   useful) so sources can be searched and queried in place without copying everything in. Every index
   entry carries lineage to the source object and its version.
7. **Workflow development:** pipelines and workflows defined as versioned specs,
   tested on synthetic data with the validation ladder, and deployed through a
   reviewed ticket; every run emits lineage. Onboarding a new source is one such
   workflow: a model proposes a mapping (for example a new seller's
   loan tape to the standard loan model), a person approves it, a
   generator turns the approved mapping spec into code, and that code reaches
   the product only through a ticket.
8. **Model tuning:** fine-tuning of open-weight base models, self-hosted in the
   approved environment (LoRA or QLoRA adapters first, full fine-tunes
   by ADR) and hyperparameter search for the product's tasks (loan tape
   mapping proposals, field extraction, classification). Each run records its
   config, code version and the lineage of its de-identified training data,
   on GPU where the owner has approved one.
9. **Model selection:** an evaluation harness with a frozen evaluation set per
   task and a leaderboard per task showing accuracy, p50/p95 latency, memory and
   cost per 1,000 records. The selection rule picks the cheapest model that
   meets the task's accuracy threshold; each selected model has a model card.
10. **Parameter compression:** quantization (8-bit and 4-bit), pruning,
   distillation into smaller student models, and LoRA adapters instead of full
   copies. A compressed model is a new candidate on the leaderboard, must stay
   within the accuracy threshold of its parent, and records lineage to the
   parent weights and its calibration or distillation data.
11. **Access and de-identification:** roles, encryption at rest and in transit,
   and de-identified views for analytics and model training.

## Starter: Conventions (for CLAUDE.md)

- No real personal or regulated data in the repo, in tests, fixtures, logs,
  screenshots, issues or reports. Fixtures come from the seeded synthetic-data
  generator. Use synthetic identifiers that cannot be mistaken for real ones.
- Every field is classified in `team/GOVERNANCE.md` before code reads it.
- Every step that writes data emits column-level lineage, and a lineage
  assertion test proves every output column traces to a source column. No
  silent loads: counts and amounts reconcile to the source, or the batch is
  quarantined.
- Indexes over external sources are incremental and keyed by object
  checksum; a full re-index is a ticket, not a habit.
- Models are open-weight and self-hosted in the approved environment by
  default. A hosted model API is used only under an owner decision recorded
  as an ADR, and never receives personal or regulated data until a signed BAA
  (or the regulation's equivalent) covers it. CUI and ITAR technical data
  never go to a hosted model, fallback included.
- Model weights, adapters and compressed variants live outside git, versioned,
  with lineage to the parent model and the data they were trained, calibrated
  or evaluated on. A model is chosen from its task's leaderboard, not by taste.
- Personal data never appears in log lines, error messages, metric labels,
  exception text or test names.
- Generated files are never edited by hand: change the spec or the generator.
- GPU code has a CPU path that CI runs; GPU-only tests are marked and skip
  when no GPU is present.
- Never call live accounting systems, POS APIs, client or third-party
  systems in tests; recorded, synthetic fixtures only.
- No payment card data is ever stored: card numbers, track data and security
  codes stay with the processor; the product keeps processor tokens only.

## Starter: First request (for team/INBOX.md)

Kickoff. First propose goals from PRODUCT.md (goal-scoping skill): for example
lineage coverage (share of output columns traced to a source column; target
100%), time to onboard a new source (such as a new seller's loan tape,
or a new location's Toast data) to a reconciled load, bytes re-read
by an incremental re-index against bytes changed, and cost per 1,000 records at
the accuracy threshold for each model task. Mark targets I haven't given as
proposed and ask me. Then turn the Roadmap in CLAUDE.md into stories. Sprint 1
is the foundation plus the governance skeleton: root build, lint and test
commands, the validation ladder in CI, the seeded synthetic-data generator, the
classification table and first data contract in `team/GOVERNANCE.md`, and
column-level lineage with a lineage assertion test from the first pipeline
step. Ask me anything about regulatory scope, including which sector packs apply,
under "Questions for owner".

## Allow rules to offer

If the owner has a GPU machine, offer `"Bash(nvidia-smi:*)"` for the standup's
environment check, beside the stack's own build and test commands.
