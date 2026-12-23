# Preset: regulated data platform

For products that ingest, store, transform or model **personal or regulated
data**: health-plan eligibility and claims, benefits, payroll, anything under
HIPAA, GLBA, GDPR or a client contract. It is written with health-benefits data
in mind (carrier feeds such as X12 834/837/835 and NCPDP pharmacy files) and
works for other regulated data by changing the examples.

`/development-company setup` offers this preset. If the owner picks it, setup:

1. Copies the base template as usual, then copies the files under `team/` here
   **in place of** the base files with the same path (`team/PRODUCT.md`) and adds
   the new ones (`team/GOVERNANCE.md`, `team/governance/`). Files the owner
   already has are never overwritten, as in normal setup.
2. Records `Preset: regulated-data-platform` under "Team settings" in
   `team/CONVENTIONS.md`, so `/development-company templates` compares against
   this preset later.
3. Offers the three starters below as the default answers to setup's questions.
   The owner edits or replaces them; nothing here is project data.

The preset adds no agents and no hooks and changes no guardrail. It works
through `team/GOVERNANCE.md`, which the team's process reads when it exists:
TEAM.md adds its "Definition of Done additions" to the Definition of Done, the
tech lead flags tickets that touch classified fields, the security-engineer
and data-scientist gate them, and the code reviewer checks its generated-code
rule.

## Starter: Roadmap (for CLAUDE.md)

1. **Foundation:** build, lint and test from the repo root; CI on pull requests;
   a seeded synthetic-data generator so no test or fixture ever holds real
   personal data.
2. **Governance core:** data classification for every field, data contracts
   per source and per output, lineage records from every step that writes data,
   and an append-only audit log of who read personal data.
3. **Intake:** a landing zone that keeps each source file unchanged with its
   checksum, records where it came from, and reconciles control totals (record
   counts, amount sums) before anything loads. A mismatch quarantines the file.
4. **Parsers and canonical model:** one parser per source format into one
   versioned canonical model (start with the source the first customer sends).
5. **Data truth:** quality rules per contract, a reconciliation report per
   load, quarantine and replay from the unchanged source file.
6. **Source catalog and index:** index external sources (metadata, column
   statistics, compressed summaries) so they can be searched and queried in
   place, without copying everything in or re-indexing it all on every change.
7. **Source onboarding with generated code:** a model proposes a mapping for a
   new source; a generator turns the approved mapping spec into code; that code
   reaches the product only through a reviewed ticket.
8. **Models:** training, fine-tuning, evaluation and serving, on GPU where the
   owner has approved one, each behind an evaluation gate with a model card.
9. **Access and de-identification:** roles, encryption at rest and in transit,
   and de-identified views for analytics and model training.

## Starter: Conventions (for CLAUDE.md)

- No real personal or regulated data in the repo, in tests, fixtures, logs,
  screenshots, issues or reports. Fixtures come from the seeded synthetic-data
  generator. Use synthetic identifiers that cannot be mistaken for real ones.
- Every field is classified in `team/GOVERNANCE.md` before code reads it.
- Every step that writes data emits a lineage record. No silent loads: counts
  and amounts reconcile to the source, or the batch is quarantined.
- Personal data never appears in log lines, error messages, metric labels,
  exception text or test names.
- Generated files are never edited by hand: change the spec or the generator.
- GPU code has a CPU path that CI runs; GPU-only tests are marked and skip
  when no GPU is present.
- Never call live carrier, client or third-party systems in tests; recorded,
  synthetic fixtures only.

## Starter: First request (for team/INBOX.md)

Kickoff. Turn the Roadmap in CLAUDE.md into stories. Sprint 1 is the foundation
plus the governance skeleton: root build, lint and test commands, CI, the
seeded synthetic-data generator, the classification table and first data
contract in `team/GOVERNANCE.md`, and a lineage record from the first pipeline
step. Ask me anything about regulatory scope under "Questions for owner".

## Allow rules to offer

If the owner has a GPU machine, offer `"Bash(nvidia-smi:*)"` for the standup's
environment check, beside the stack's own build and test commands.
