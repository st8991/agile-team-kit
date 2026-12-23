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
   versioned canonical model (start with the source the first customer sends).
5. **Data truth:** quality rules per contract, a reconciliation report per
   load, quarantine and replay from the unchanged source file.
6. **Indexing of external sources:** incremental, checksum-based indexes over
   sources that stay where they are (a warehouse, a bucket, a carrier portal
   export). Each object is keyed by its content checksum, so only changed
   objects are re-indexed; the index keeps compressed summaries (schema, column
   statistics, min/max, bloom filters, embeddings where useful) so sources can
   be searched and queried in place without copying everything in. Every index
   entry carries lineage to the source object and its version.
7. **Workflow development:** pipelines and workflows defined as versioned specs,
   tested on synthetic data with the validation ladder, and deployed through a
   reviewed ticket; every run emits lineage. Onboarding a new source is one such
   workflow: a model proposes a mapping, a generator turns the approved mapping
   spec into code, and that code reaches the product only through a ticket.
8. **Model tuning:** fine-tuning of open-weight base models, self-hosted in the
   approved environment (LoRA or QLoRA adapters first, full fine-tunes
   by ADR) and hyperparameter search for the product's tasks (mapping proposals,
   field extraction, classification). Each run records its config, code version
   and the lineage of its de-identified training data, on GPU where the owner
   has approved one.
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
  (or the regulation's equivalent) covers it.
- Model weights, adapters and compressed variants live outside git, versioned,
  with lineage to the parent model and the data they were trained, calibrated
  or evaluated on. A model is chosen from its task's leaderboard, not by taste.
- Personal data never appears in log lines, error messages, metric labels,
  exception text or test names.
- Generated files are never edited by hand: change the spec or the generator.
- GPU code has a CPU path that CI runs; GPU-only tests are marked and skip
  when no GPU is present.
- Never call live carrier, client or third-party systems in tests; recorded,
  synthetic fixtures only.

## Starter: First request (for team/INBOX.md)

Kickoff. First propose goals from PRODUCT.md (goal-scoping skill): for example
lineage coverage (share of output columns traced to a source column; target
100%), time to onboard a new carrier file to a reconciled load, bytes re-read
by an incremental re-index against bytes changed, and cost per 1,000 records at
the accuracy threshold for each model task. Mark targets I haven't given as
proposed and ask me. Then turn the Roadmap in CLAUDE.md into stories. Sprint 1
is the foundation plus the governance skeleton: root build, lint and test
commands, the validation ladder in CI, the seeded synthetic-data generator, the
classification table and first data contract in `team/GOVERNANCE.md`, and
column-level lineage with a lineage assertion test from the first pipeline
step. Ask me anything about regulatory scope under "Questions for owner".

## Allow rules to offer

If the owner has a GPU machine, offer `"Bash(nvidia-smi:*)"` for the standup's
environment check, beside the stack's own build and test commands.
