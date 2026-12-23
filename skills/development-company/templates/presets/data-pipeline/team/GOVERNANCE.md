# Data governance  (from the data-pipeline preset)

The team's rules for the data the pipelines move: what each table promises,
where every column came from, and whether a run's numbers can be trusted. The
owner sets platform, cost and access in `team/PRODUCT.md` and CLAUDE.md; this
file is how the team applies them.

Owners of each section are named in its heading. Everyone else reads it. The
scrum master pastes this file into the same prompts as `team/CONVENTIONS.md`.

## Definition of Done additions
<!-- team/TEAM.md adds these to its Definition of Done while this file exists.
Change them only through the owner or a retro action. -->
- [ ] Every new or changed source and output has a data contract, and every
      column the change writes is described in code.
- [ ] Every job that writes data emits column-level lineage, and a lineage
      assertion test (validation ladder rung 5) proves every output column
      traces to a source column (see "Lineage").
- [ ] Every load reconciles its record counts to the source, and a mismatch
      quarantines the batch with a reason (see "Data quality").
- [ ] The job is idempotent: a rerun of the same range gives the same rows,
      shown by a test (see "Backfills and replays").
- [ ] Tests ran on the seeded sample data, with no cloud workspace or live
      source.

## Classification  (security-engineer)
One row per field that is more than `internal`. Classes: `public`,
`internal`, `confidential` (business-sensitive), `personal` (identifies a
person). A `personal` field means the product handles personal data: tell the
owner under "Needs you" and propose switching to the regulated-data-platform
rules before the field is loaded.

| Field (table.column) | Class | Allowed uses | Masking outside production |
|---|---|---|---|

## Data contracts  (data-scientist)
One contract per source and per output, in `team/governance/contract-<name>.md`:
schema and version, keys, required fields, allowed values, expected volume and
arrival time, freshness promise, and what happens on a breaking change.

| Contract | Kind (source/output) | Version | Freshness | File |
|---|---|---|---|---|

## Lineage  (data-scientist)
Every job that writes data records the input datasets and their versions (or
source file checksums), the job's name and code version, the output table, the
run id, the time, and **column-level lineage**: for each output column, the
input columns it comes from and how (copied, transformed, aggregated,
constant). Anyone can trace a column back to its sources and forward to
everything built on it.
- Each job has a lineage assertion test on the sample data: no output column
  without lineage, no lineage naming a column its input contract lacks.
<!-- tech-lead records the lineage format and store in an ADR: OpenLineage run
events with the column-lineage facet, the platform catalog's lineage, or the
dbt manifest -->

## Data quality  (data-scientist)
"Can I trust this table?" has a yes or no answer per run.
- Every table has tests for its keys (unique, not null), accepted values and
  relationships, plus freshness, volume and schema-drift checks.
- Every load compares record counts (and amount sums where the source gives
  them) with the source. A mismatch or a failed blocking test quarantines the
  batch with a reason; nothing is published in part.
- Each run writes a quality report: tests run, passed, failed, quarantined.

| Table | Blocking tests | Freshness target | Volume range | Quarantine reason codes |
|---|---|---|---|---|

## Backfills and replays  (tech-lead)
- Jobs write by key or by partition replacement, never by blind append, so a
  rerun of the same range gives the same rows.
- A backfill is a ticket: the range, the expected row counts, and the cost
  estimate; anything that runs on paid compute needs the owner.
- Replays start from the landed source, unchanged, so a fix can be proved.
