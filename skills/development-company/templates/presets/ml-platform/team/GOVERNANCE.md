# Model governance  (from the ml-platform preset)

The team's rules for models: how each one is evaluated, where it came from,
how it is tuned, compressed and chosen, and how it is served and rolled back.
The owner sets compute, budget and data rights in `team/PRODUCT.md` and
CLAUDE.md; this file is how the team applies them.

Owners of each section are named in its heading. Everyone else reads it. The
scrum master pastes this file into the same prompts as `team/CONVENTIONS.md`.

## Definition of Done additions
<!-- team/TEAM.md adds these to its Definition of Done while this file exists.
Change them only through the owner or a retro action. -->
- [ ] Model changes: the evaluation set and threshold were written before
      training, and an evaluation report compares the candidate with the
      current model on the frozen evaluation set (see "Evaluation").
- [ ] Every new model, adapter, compressed variant or dataset version records
      lineage to its data, code version, config and parent (see "Lineage").
- [ ] The frozen evaluation set does not overlap the training, tuning,
      calibration or distillation data, shown by a test.
- [ ] No weights or datasets in git, and tests ran without a GPU, paid API
      or large download.
- [ ] A selected or promoted model has an updated card in `team/DATA.md` and
      a rollback to the previous version (see "Serving and rollback").

## Training data  (security-engineer)
- Every dataset has a card: source, license or consent basis, collection
  date, size, known gaps, and whether it holds personal data.
- Personal data in training data means the product handles personal data:
  tell the owner under "Needs you" and propose switching to the
  regulated-data-platform rules before it is used.
- Data with no clear right to use for training is not used.

| Dataset | Version (hash) | Source and license | Personal data? | Card |
|---|---|---|---|---|

## Lineage  (data-scientist)
Every artifact names what made it: dataset versions (by content hash), code
version, config, seed, run id and time, and for tuned or compressed models
the parent model version and the method. A reader can trace any served
prediction to the model version, and the model back to its data and parent.
<!-- tech-lead records the lineage format and store in an ADR: OpenLineage run
events, or the model registry's own lineage -->

## Evaluation  (data-scientist)
- Per task: a frozen, versioned evaluation set, the metrics, and a pass
  threshold, written in `team/data/<story-id>.md` before training starts.
- A candidate ships only if its report meets the threshold and beats or
  matches the current model within the tolerance in the table.
- Slices that matter to users (rare classes, long inputs, each source) are
  reported separately; a regression on a named slice blocks.

| Task | Metric | Threshold | Tolerance vs current | Evaluation set (version) |
|---|---|---|---|---|

## Selection, tuning and compression  (data-scientist)
- **Leaderboard:** each task lists every candidate with its quality metric,
  p50/p95 latency, memory and cost per 1,000 requests or records, all on the
  same evaluation set and hardware.
- **Selection rule:** the cheapest candidate that meets the threshold wins;
  the model card says why and what was rejected.
- **Tuning:** adapters (LoRA, QLoRA) before full fine-tunes; a full fine-tune
  needs an ADR. Hyperparameter searches have a budget in the ticket.
- **Compression:** a quantized, pruned or distilled model is a new candidate,
  evaluated against its parent on the same set, and must stay within the
  threshold; its lineage names the parent and the calibration or
  distillation data.

| Model | Task | Parent / method | Metric | p95 latency | Memory | Cost / 1k | Selected |
|---|---|---|---|---|---|---|---|

## Serving and rollback  (tech-lead)
- The served model is pinned by version; changing it is a ticket with the
  evaluation report.
- The previous version stays deployable, and the rollback is one documented
  step in `team/DEVOPS.md`.
- Production promotion and anything on paid compute need the owner.
