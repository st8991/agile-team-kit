# Preset: ML platform

For products whose core is **models**: training and fine-tuning them,
shrinking them with parameter compression (quantization, pruning,
distillation, adapters), choosing between them on evidence, and serving the
chosen one. Every model is a versioned artifact with lineage to its data,
code and parent model, and no model reaches users without passing its
evaluation gate.

If the models train or run on personal or regulated data, pick
`regulated-data-platform` instead: its `team/GOVERNANCE.md` already has model
selection, tuning and compression gates plus classification, access, audit
and de-identification. Setup applies one preset.

`/development-company setup` offers this preset. If the owner picks it, setup:

1. Copies the base template as usual, then adds `team/GOVERNANCE.md` from
   here. Files the owner already has are never overwritten, as in normal
   setup.
2. Records `Preset: ml-platform` under "Team settings" in
   `team/CONVENTIONS.md`, so `/development-company templates` compares against
   this preset later.
3. Asks the setup questions below and offers the three starters as the default
   answers to setup's questions. The owner edits or replaces them; nothing here
   is project data.

The preset adds no agents and no hooks and changes no guardrail. It works
through `team/GOVERNANCE.md`, which the team's process reads when it exists:
TEAM.md adds its "Definition of Done additions" to the Definition of Done, the
tech lead flags every ticket that trains, tunes, compresses or swaps a model
for `data`, and the data-scientist gates the evaluation.

## Setup questions
Ask one at a time; write each answer where it says. Never guess: a skipped
answer stays `<…>` and becomes a question for the owner.
- The model tasks (for example classification, extraction, ranking,
  generation) and the base models or families allowed, with their licenses
  (open-weight and self-hosted by default) → CLAUDE.md "Decisions already
  made".
- Where training data comes from, and whether the product may use it for
  training (license, consent, contract) → `team/PRODUCT.md` "Must / must not".
- Compute: CPU only, an approved GPU machine (model, driver and CUDA version),
  or a paid GPU service, and the monthly budget → CLAUDE.md "Decisions already
  made". A paid service or new GPU stays `Proposed — needs owner approval`.
- Where weights, adapters and datasets live, outside git (for example an
  object store or a model registry) → CLAUDE.md "Decisions already made".
- How the chosen model is served (batch job, API, on-device) and the latency
  and cost limits → `team/PRODUCT.md` "What good looks like".

## Starter: Roadmap (for CLAUDE.md)

Evaluation comes first and lineage is never optional: a task has a frozen
evaluation set and a pass threshold before anyone trains for it, and every
model records the data, code, config and parent it came from.

1. **Foundation:** build, lint and test from the repo root; the validation
   ladder in CI on pull requests, on CPU; a seeded synthetic or public sample
   dataset so tests run anywhere; GPU-only tests marked and skipped without a
   GPU.
2. **Evaluation harness:** per task, a frozen, versioned evaluation set, the
   metrics, the pass threshold, and one command that scores any candidate and
   writes a report.
3. **Datasets and lineage:** versioned datasets (by content hash), dataset
   cards, and lineage from each model back to the dataset versions, code
   version and config that made it (OpenLineage or the registry's lineage, as
   the ADR picks).
4. **Training and fine-tuning:** reproducible training runs from a config
   file with a fixed seed; parameter-efficient fine-tuning first (LoRA or
   QLoRA adapters), full fine-tunes by ADR; hyperparameter search with a
   budget.
5. **Model registry and selection:** every candidate registered with its
   card; a leaderboard per task (quality metric, p50/p95 latency, memory,
   cost per 1,000 requests or records); the selection rule picks the cheapest
   candidate that meets the threshold.
6. **Parameter compression:** post-training quantization (8-bit, 4-bit),
   pruning, and distillation into smaller students. Each compressed model is
   a new leaderboard candidate, must stay within the threshold of its parent,
   and records lineage to the parent weights and calibration data.
7. **Serving:** the selected model, self-hosted on the owner's compute by
   default, behind a versioned interface, with a
   rollback to the previous model, latency and error monitoring, and drift
   checks on inputs and outputs.
8. **Promotion:** moving a model to production is a reviewed ticket with its
   evaluation report; the owner approves production and paid compute.

## Starter: Conventions (for CLAUDE.md)

- Models are open-weight and self-hosted by default (on the owner's
  approved compute, behind an OpenAI-compatible endpoint). A hosted model API
  is used only under an owner decision recorded as an ADR.
- No model is trained or swapped without its task's evaluation set and
  threshold written first, in `team/data/<story-id>.md`.
- The frozen evaluation set never enters training, tuning, calibration or
  distillation data; a test checks the overlap is empty.
- Weights, adapters, compressed variants and datasets live outside git,
  versioned, and are referenced by version or content hash.
- Every training run is reproducible from its config, code version, data
  version and seed, and records lineage to each of them.
- A model is chosen from its task's leaderboard by the selection rule, not by
  taste; the model card says why.
- GPU code has a CPU path that CI runs; GPU-only tests are marked and skip
  when no GPU is present.
- Tests never call paid model APIs or download large weights; use tiny
  fixture models and recorded responses.

## Starter: First request (for team/INBOX.md)

Kickoff. First propose goals from PRODUCT.md (goal-scoping skill): for example
the quality metric per task at or above its threshold, cost per 1,000
requests or records of the selected model, p95 latency, and share of models
with full lineage (target 100%). Mark targets I haven't given as proposed and
ask me. Then turn the Roadmap in CLAUDE.md into stories. Sprint 1 is the
foundation plus the evaluation harness: root build, lint and test commands,
the validation ladder in CI on CPU, the sample dataset, the first task's
frozen evaluation set and threshold in `team/GOVERNANCE.md`, and a baseline
model scored by the harness with its card and lineage. Ask me anything about
compute, budget or data rights under "Questions for owner".

## Allow rules to offer

If the owner has a GPU machine, offer `"Bash(nvidia-smi:*)"` for the standup's
environment check, beside the stack's own build and test commands. Commands
that start paid compute or upload weights stay out of `allow`.
