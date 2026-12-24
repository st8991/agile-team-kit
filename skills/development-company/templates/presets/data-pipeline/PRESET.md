# Preset: data pipeline

For products that are mostly **batch or streaming data pipelines**: a
lakehouse or warehouse fed from files, databases, APIs or event streams, and
the tables, marts and extracts built on it (for example Databricks with Delta
Lake, dbt, Spark, Airflow or Dagster). Lineage and data quality are on by
default, so every table can say where its rows came from and whether they can
be trusted. Example uses: rolling up portfolio companies' general ledgers for a
private equity firm, or a hospitality group's POS sales across locations.

If the pipelines carry personal or regulated data (health, financial,
payroll, anything under HIPAA, GLBA or GDPR), pick `regulated-data-platform`
instead: it has everything here plus classification, access, audit and
de-identification. Setup applies one preset.

`/development-company setup` offers this preset. If the owner picks it, setup:

1. Copies the base template as usual, then adds the files under `team/` here
   (`team/GOVERNANCE.md`, `team/governance/`). Files the owner already has are
   never overwritten, as in normal setup.
2. Records `Preset: data-pipeline` under "Team settings" in
   `team/CONVENTIONS.md`, so `/development-company templates` compares against
   this preset later.
3. Asks the setup questions below and offers the three starters as the default
   answers to setup's questions. The owner edits or replaces them; nothing here
   is project data.

The preset adds no agents and no hooks and changes no guardrail. It works
through `team/GOVERNANCE.md`, which the team's process reads when it exists:
TEAM.md adds its "Definition of Done additions" to the Definition of Done, and
the data-scientist gates contracts, lineage and data quality on flagged
tickets.

## Setup questions
Ask one at a time; write each answer where it says. Never guess: a skipped
answer stays `<…>` and becomes a question for the owner.
- Platform and engine (for example Databricks with Unity Catalog, Snowflake,
  BigQuery, DuckDB locally), and who pays for compute → CLAUDE.md "Decisions
  already made".
- Sources, how each arrives (file drop, CDC, API, stream) and how often →
  CLAUDE.md "Decisions already made".
- Freshness the consumers need (for example "daily marts by 06:00 local") →
  `team/PRODUCT.md` "What good looks like".
- Environments the team may write to (local and CI only, or a dev workspace),
  and that production runs need the owner → `team/PRODUCT.md` "Must / must not".

## Starter: Roadmap (for CLAUDE.md)

Lineage and data quality are part of every step from day one: each table the
product writes records the inputs and code version it came from, and each
load proves its counts against the source before anyone reads it.

1. **Foundation:** build, lint and test from the repo root; the validation
   ladder in CI on pull requests; a small seeded sample dataset so every test
   runs locally without the platform.
2. **Layout and contracts:** the layers (for example bronze, silver, gold, or
   staging, intermediate, marts), naming rules, and a data contract for the
   first source and the first output.
3. **Ingestion:** land each source unchanged with its arrival time and
   checksum; incremental loads keyed by a watermark or change feed;
   reconcile record counts with the source before the batch is published.
4. **Transformations:** models or jobs from layer to layer, each with column
   descriptions, tests (unique, not null, accepted values, relationships) and
   column-level lineage.
5. **Lineage:** emit lineage from every job (OpenLineage run events with the
   column-lineage facet, the platform's own catalog lineage, or dbt's
   manifest, as the lineage ADR picks), and a way to ask "where did this
   column come from?" and "what breaks if this source changes?".
6. **Data quality and observability:** freshness, volume and schema-drift
   checks per table, a quality report per run, and quarantine of failed
   batches instead of partial loads.
7. **Backfills and replays:** every job is idempotent and can be rerun for a
   date range from the landed source, with the same result.
8. **Orchestration and deployment:** the schedule as code, deployed through a
   reviewed ticket; production runs and costs stay with the owner.

## Starter: Conventions (for CLAUDE.md)

- Every table and column the product writes is described in code (for
  example dbt `schema.yml` or table comments) and has an owner.
- Every job that writes data emits column-level lineage, and a lineage
  assertion test proves every output column traces to a source column.
- No silent loads: record counts (and sums, where a source gives them)
  reconcile to the source, or the batch is quarantined with a reason.
- Jobs are idempotent: rerunning a date range gives the same rows. No
  `INSERT` without a key or partition to replace.
- Tests run on the seeded sample data, locally and in CI, without the cloud
  platform or live sources. Recorded fixtures only.
- Schema changes to an output are versioned in its data contract; a breaking
  change is a ticket with the consumers named.
- No credentials, connection strings or tokens in the repo, notebooks or
  logs. Notebooks are exported as source files and reviewed like code.

## Starter: First request (for team/INBOX.md)

Kickoff. First propose goals from PRODUCT.md (goal-scoping skill): for example
freshness of the first output against its target time, share of output
columns with lineage (target 100%), share of runs that pass every quality
check, and the cost of one daily run. Mark targets I haven't given as proposed
and ask me. Then turn the Roadmap in CLAUDE.md into stories. Sprint 1 is the
foundation: root build, lint and test commands, the validation ladder in CI,
the seeded sample dataset, the first source contract in `team/GOVERNANCE.md`,
and one end-to-end job from that source to one table, with lineage, a
reconciliation check and a lineage assertion test. Ask me anything about
platform, cost or access under "Questions for owner".

## Allow rules to offer

Offer the stack's own commands, for example `"Bash(dbt build:*)"`,
`"Bash(dbt test:*)"`, `"Bash(dbt parse:*)"` or `"Bash(spark-submit:*)"`, beside
the build and test commands. Commands that reach a cloud workspace (for
example `databricks` or `snowflake` CLIs) stay out of `allow` unless the owner
asks: the owner approves anything that runs on paid compute.
