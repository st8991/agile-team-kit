# Model routing  (owned by the owner; proposed by tech-lead)

TEMPLATE, not copied by setup. It belongs to the factory harness, a design
that needs the owner's approval ([docs/HARNESS.md](../../../../docs/HARNESS.md)).
Once approved, it lives in the headquarters repo as `factory/MODELS.md`, and
the harness reads it to decide which model each agent role runs on.

Rules:
- A role's model is picked by evaluation: the cheapest alias that meets the
  role's threshold on the factory benchmark, held-out tickets only. Taste and
  vendor claims don't count.
- Status moves `proposed` → `shadow` (runs beside the current model, verdicts
  compared, nothing merges on it) → `live` → `retired`. Every move is a pull
  request the owner merges, with the benchmark report attached. Moving back is
  always allowed.
- Thresholds are `proposed` until the owner confirms them; each is a goal with
  a baseline (today's Claude team on the same benchmark), as `goal-scoping`
  describes. Guardrails for every role: escaped defects and first-pass review
  on the factory scorecard must not get worse.
- Fixed routing: each role and lane maps to one alias. No automatic content
  routing until a router beats fixed routing in paired benchmark runs (see
  "Role-to-model routing" in the harness design).
- Fallback order: the listed fallback alias, then a foundation model only
  where the owner approved one for that role and the lane allows it (the
  client's written agreement first, and a signed BAA for PHI, if the work
  touches regulated data), then the ticket goes Blocked.
- A product's "Model overrides" line in `team/CONVENTIONS.md` wins for that
  product.

## Roles

| Role | Model (alias) | Endpoint | Fallback | Evaluation threshold | Status |
|---|---|---|---|---|---|
| scrum master (orchestrator) | general-large | `<gateway>/v1` | hosted: none | Replayed runs follow the `team/TEAM.md` loop step order and checkpoint after every ticket in 100% of cases | proposed |
| ceo | general-large | `<gateway>/v1` | hosted: none | Strategy reviews score at or above baseline on the owner's rubric; moves last | proposed |
| product-manager | general-large | `<gateway>/v1` | coder-large | Stories meet the Definition of Ready in 100% of cases; story rubric at or above baseline | proposed |
| project-manager | general-large | `<gateway>/v1` | coder-large | Replayed day plans obey lane, dependency and Factory share rules in 100% of cases | proposed |
| tech-lead | general-large | `<gateway>/v1` | coder-large | `Touches:` precision ≥ 0.8 against the files each merged ticket changed; points within one Fibonacci step on ≥ 80% | proposed |
| developer | coder-large | `<gateway>/v1` | coder-medium | Held-out tickets: Ladder line with no `fail` or `missing` and the ticket's own tests pass, within 5 points of baseline | proposed |
| devops-engineer | coder-large | `<gateway>/v1` | coder-medium | Held-out CI and build tickets pass the ladder, within 5 points of baseline | proposed |
| code-reviewer | coder-large | `<gateway>/v1` | general-large | Seeded-defect recall ≥ 90%, false blocks ≤ 10% | proposed |
| qa-engineer | coder-large | `<gateway>/v1` | general-large | Seeded regressions caught ≥ 90%, false fails ≤ 10% | proposed |
| security-engineer | coder-large | `<gateway>/v1` | general-large | Seeded vulnerability recall ≥ 90%, false blocks ≤ 10% | proposed |
| ux-designer | general-large | `<gateway>/v1` | coder-large | Seeded accessibility and UX defect recall ≥ 85% | proposed |
| data-scientist | general-large | `<gateway>/v1` | coder-large | Seeded formula, lineage and golden-data errors caught ≥ 90% | proposed |
| integrator | coder-medium | `<gateway>/v1` | coder-large | Replayed merges: merges only with every approval on the same head sha, pushes only allowed refs, 100% | proposed |
| reporter | small | `<gateway>/v1` | general-large | Replayed days: every "Needs you" item carried, no fact absent from the team files, 100% | proposed |

## Lane policy

| Lane | Aliases allowed | Foundation models | Notes |
|---|---|---|---|
| client delivery | coder-large, general-large, coder-medium, small, custom-* trained without that client's data or with its written consent | Only where the client's package allows | Client data never in prompts unless the contract says so |
| R&D (AI OS) | all, including custom-* | Allowed per role by owner decision | Synthetic data only |
| own products | all | Per product's "Model overrides" | |

## Model aliases

The router maps each alias to one served model. Candidates are examples to
evaluate, not choices; check each one's current version, license and GPU need
before serving it.

| Alias | Candidates to evaluate (check) | Served by | Weights (revision, checksum) | License reviewed |
|---|---|---|---|---|
| coder-large | Large open-weight coding models, e.g. the Qwen3-Coder, GLM, DeepSeek or Kimi families | `<vLLM or SGLang, version>` | `<…>` | `<yes / no>` |
| general-large | Large open-weight instruct or reasoning models, e.g. gpt-oss-120b or the families above | `<…>` | `<…>` | `<…>` |
| coder-medium | Mid-size coding models that fit one GPU, e.g. 20–35B-class coders | `<…>` | `<…>` | `<…>` |
| small | Small instruct models for summaries, e.g. gpt-oss-20b-class | `<…>` | `<…>` | `<…>` |
| foundation-large | Hosted foundation models, e.g. Claude, GPT or Gemini | `<provider, through the router>` | `<model version>` | `<terms reviewed: yes / no>` |
| custom-`<task>` | The firm's own fine-tuned or trained models on an open-weight base; one alias per task, each with a registry entry (training run, data snapshots, evaluation report) | `<vLLM or SGLang, adapter loaded per request>` | `<base revision; adapter checksum>` | `<base license reviewed>` |

## Change log

| Date | Role or alias | Change | Benchmark report | Approved by |
|---|---|---|---|---|
