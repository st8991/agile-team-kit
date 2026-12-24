# Data governance  (from the regulated-data-platform preset)

The team's rules for personal and regulated data: what each field is, who may
see it, where it came from, whether the numbers are true, and how models and
generated code are trusted. The owner sets the policy in `team/PRODUCT.md`
("Regulated data"); this file is how the team applies it.

Owners of each section are named in its heading. Everyone else reads it. The
scrum master pastes this file into the same prompts as `team/CONVENTIONS.md`.

## Definition of Done additions
<!-- team/TEAM.md adds these to its Definition of Done while this file exists.
Change them only through the owner or a retro action. -->
- [ ] No real personal or regulated data anywhere in the diff: fixtures come
      from the seeded synthetic-data generator.
- [ ] Every field the change reads, writes or exports has a row in
      "Classification", and every new source or output has a data contract.
- [ ] Every step that writes data emits column-level lineage, and a lineage
      assertion test (validation ladder rung 5) proves every output column
      traces to a source column (see "Lineage").
- [ ] Every load reconciles to its source's control totals, and a mismatch
      quarantines the batch with a reason (see "Reconciliation").
- [ ] Personal data does not appear in logs, errors, metric labels or test names.
- [ ] Access to personal data is limited to the roles in "Access,
      de-identification and audit" and writes an audit record.
- [ ] Model changes: an evaluation report against the current model on the
      frozen evaluation set, and an updated model card (see "Models").
- [ ] Generated code: follows "Generated code".
- [ ] Sector packs: the change meets the rules of every pack listed in
      "Sector packs" that covers the data it touches.

## Classification  (security-engineer)
One row per field, by canonical name. Classes: `public`, `internal`,
`personal` (identifies a person), `sensitive` (health, financial, government
identifiers). Sector data classes come from the chosen packs (see "Sector
packs"): `PHI`, `education record`, `nonpublic personal information`,
`deal confidential`, `CUI`, `ITAR technical data`. A field with a sector class
is `sensitive` at least, and its pack's rules apply to it. `cardholder data`
(card numbers, track data, security codes) is never a field: it stays with the
processor. A ticket that touches a `personal` or
`sensitive` field is flagged `security` and `data`.

| Field (canonical) | Class | Sector class | Source fields | Allowed uses | Masking in non-production | Retention |
|---|---|---|---|---|---|---|

## Sector packs  (security-engineer)
The packs the owner chose in `team/PRODUCT.md` ("Regulated data"), one row each,
copied from the preset's pack table at setup. Each pack's rules join the
Definition of Done (see above) and tighten the sections it names; its
operating limits (for example US-person-only operators and support for ITAR
data) bind every role. The owner confirms the rules; the team never assumes a
pack applies or does not.

| Pack | Rules | Data classes | Tightens | Operating limits |
|---|---|---|---|---|

## Data contracts  (data-scientist)
One contract per source and per output, in `team/governance/contract-<name>.md`:
schema and version, required fields, allowed values, keys, expected volume, the
control totals it carries, and what happens on a breaking change.

| Contract | Kind (source/output) | Version | File | Owner sign-off |
|---|---|---|---|---|

## Lineage  (data-scientist)
Lineage is the first-class requirement. Every step that writes data records:
the input ids (source file checksum and control number, or upstream dataset
version), the transform's name and code version, the output dataset and row
ids, the time, the run id, and **column-level lineage**: for each output column,
the source columns it comes from and how (copied, transformed, aggregated,
constant). A reader must be able to trace any output value back to the source
record it came from, and forward from a source file to everything built on it.
- Indexes and models are outputs too: an index entry carries the source object
  id and checksum; a tuned or compressed model records its parent model and the
  versions of its training, calibration and evaluation data.
- Each step has a lineage assertion test on synthetic fixtures: no output
  column without lineage, no lineage naming a column the source contract lacks.
<!-- tech-lead records the lineage format and store in an ADR; OpenLineage run
events with the column-lineage facet are the default proposal -->

## Reconciliation  (data-scientist)
"Data truth" means every load proves itself against its source before it counts.
- Compare record counts and amount sums with the source's own trailers or
  manifest, per file and per batch.
- A mismatch quarantines the batch with the reason; it is never loaded in part.
- Replays start from the unchanged source file, so a fix can be proved.

| Source | Control totals checked | Tolerance | Quarantine reason codes |
|---|---|---|---|

## Access, de-identification and audit  (security-engineer)
- **Access:** roles that may read `personal` and `sensitive` fields, from the
  owner's list in PRODUCT.md. Everyone else gets de-identified views.
- **De-identification:** the owner's standard from PRODUCT.md, applied before
  data reaches analytics, model training or any non-production copy.
- **Audit:** every read of `personal` or `sensitive` data writes an append-only
  audit record (who, what, when, why). Audit logging is never switched off to
  make something pass.
- **Secrets and keys:** encryption keys and credentials never in the repo, logs
  or fixtures (team/SECURITY.md covers the rest).

## Models  (data-scientist)
- The evaluation, its frozen evaluation set and its pass threshold are written
  before training starts, in `team/data/<story-id>.md`.
- Training and evaluation data are de-identified unless the owner approved
  otherwise in PRODUCT.md, and the model card says which.
- A model change ships only if its evaluation report beats or matches the
  current model within the threshold below. Every model has a card in
  `team/DATA.md`: data, evaluation, limits, version.
- **Selection:** each task has a leaderboard (accuracy, p50/p95 latency,
  memory, cost per 1,000 records) on its frozen evaluation set; the cheapest
  model that meets the threshold is selected, and the card says why.
- **Tuning and compression:** a fine-tuned, quantized, pruned or distilled
  model is a new candidate, evaluated against its parent on the same frozen
  set, and must stay within the threshold; its lineage names the parent.

| Model | Task | Metric | Threshold | Frozen evaluation set (version) | Parent / method |
|---|---|---|---|---|---|

## Generated code  (tech-lead)
Code the product's own generators write (for example a source mapping turned
into parser code) enters the repo only through a ticket, like any other code.
- The generator and its input spec are committed; the generated file starts
  with a header naming the generator, its version and the spec's checksum.
- Running the generator again on the same spec gives the same file; the code
  reviewer checks this.
- Nobody edits a generated file by hand: change the spec or the generator.
- A generator change regenerates every output it owns in the same ticket, and
  the data-scientist signs off on any change in outputs, as with golden data.
