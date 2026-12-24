# Factory harness: multi-model, multi-swarm orchestration

Status: **Proposed — needs owner approval.** Nothing here ships in the plugin
yet. The team still runs in Claude Code as the [README](../README.md)
describes. This page is the design the owner approves or changes, phase by
phase.

The software factory is the firm's own internal tool, built into how the
business works. It is not sold or hosted for anyone else. The harness is its
engine: code generation plus orchestration across three tiers of models
(hosted foundation models, open-weight models, and custom models the firm
trains itself) and across many swarms of agents at once. It
serves two lanes of work, described under "What the factory is for": client
delivery, where it builds each client's Databricks or Snowflake platform from
a configurable delivery package, and R&D on the AI OS. Both lanes run the same
team, gates and lineage.

Today the scrum master and the 13 specialists run inside Claude Code, which is
built for Anthropic's Claude models. Anthropic's gateway documentation says it
does not support routing Claude Code to non-Claude models through any gateway
([LLM gateway](https://code.claude.com/docs/en/llm-gateway)). So a team that
mixes open-weight and foundation models needs its own runtime. The harness is
that layer: it serves the open-weight models, connects the hosted ones, picks a
model per role and lane, runs swarms in parallel and records which model wrote
which change. Claude Code can stay one runtime among several for the roles
that run on Claude. The team files, gates and guardrails stay as they are.

## What the factory is for

| Lane | Work | Models allowed | Data allowed | How it is configured |
|---|---|---|---|---|
| Client delivery | Databricks and Snowflake builds for clients: ingestion pipelines, dbt or Delta Live Tables models, data contracts, quality checks, lineage, migrations, CI and docs | Open-weight by default; a foundation model only where the client's contract allows it | Synthetic data, schemas and metadata in the factory; client data stays in the client's own environment and never enters a prompt unless the contract says so | A delivery package per client (below) |
| R&D on the AI OS | The AI OS itself and this harness: model serving, tuning, compression, indexing, workflow and lineage components | Open-weight and foundation models, by role | Synthetic data only | The AI OS product repo, preset `regulated-data-platform` or `ml-platform` |
| Own products | The owner's other products | By role, per product's "Model overrides" | Per product | That product's repo and preset |

**Delivery packages.** A package is a preset plus one configuration file per
client, kept in the headquarters repo as `factory/packages/<client>.md`. It
names the platform (Databricks with Unity Catalog, or Snowflake), the preset
(`data-pipeline`, plus `regulated-data-platform` and its sector packs where the
client's data needs them), environments and CI, the deliverables and their
acceptance tests, the model policy for that client (which aliases and lanes
may run), and the client's own rules on data and access. A request in
`factory/INTAKE.md` picks a package; setup runs the preset with the package's
answers, so every client build starts from the same tested process with only
the differences written down. Reusable parts (pipeline templates, tests, docs)
improve in one place and flow to every later package.

## Where the factory fits in the firm's plan

The owner's firm grows in stages, and the factory is the tool every stage
runs on:

1. **Consult and deploy foundation models** for small and mid-size
   businesses, led by Databricks and Snowflake work. The factory's client
   delivery lane serves this stage.
2. **Build the factory** itself: this harness and the kit's team process.
3. **Use the factory to build the AI OS,** deployed inside the firm first.
   The factory's R&D lane serves this stage.
4. **Train the firm's own models in the AI OS,** and feed them back into the
   factory as its custom model tier.
5. **Deploy specialized trained models for business workflows** that run at
   the same time, each isolated, with a shared lineage and audit view and
   recorded hand-offs between models.
6. **Sell both products and integrate them at clients** through forward
   deployment, once the owner judges the factory and the AI OS proven (for
   example, inside the firm and on two or more client workflows).

Agents and swarms should read a request in light of this order: work for an
earlier stage comes before work that only pays off at a later one, unless the
owner says otherwise.

## Goals and non-goals

Goals:
- Run each agent role on the cheapest model that passes its threshold, from
  any of three tiers: custom internal models and open-weight models on the
  owner's GPUs, and foundation models where the lane's policy allows, all
  behind one OpenAI-compatible endpoint.
- Choose each role's model by evaluation, with fallbacks.
- Run several **swarms** at once (one per product, client package or R&D
  track) on one or more GPU nodes (a **cluster**), each with its own lane,
  quota and model policy, without weakening review, QA, the integrator or
  owner-only `main`.
- Turn client delivery into configurable packages, so each new client build
  reuses the factory's tested process.
- Record lineage for every generated change.

Non-goals:
- Changing `team/TEAM.md`, the gates or the deny rules. The harness runs the
  same process.
- Agents spawning agents. One orchestrator spawns; agents report back.
- Training a coding model from scratch before fine-tuned adapters have proved
  their worth on the factory benchmark.
- Hosting models for outside customers, or selling the factory as a product.

```
team files (team-state) ─► orchestrator ─► task queue ─► workers (one worktree each, sandboxed)
                               │                              │
                         MODELS.md routing             model gateway (router)
                                                              │
                                              vLLM or SGLang servers on GPU nodes
                         lineage ledger ◄── every run
```

Several swarms share one gateway and cluster; a scheduler above them hands out
GPU time and hosted-model budget by each product's or package's factory share.

## Model gateway

| Layer | Proposal | License (checked 2026-12-23) |
|---|---|---|
| Serving | vLLM by default; SGLang where it benchmarks faster for a model. Both expose an OpenAI-compatible API with tool calling | vLLM Apache-2.0; SGLang Apache-2.0 |
| Router | LiteLLM proxy: one endpoint, one alias per model tier, a key and budget per role, retries and fallbacks, request logs to the lineage ledger | MIT, except its `enterprise/` folder, which has its own commercial license. Use only the MIT part |
| Foundation models | Hosted models (for example Claude, GPT or Gemini) connected as router providers behind the same aliases. Allowed per lane and per role by owner decision; in the client lane only where the client's contract allows; never for regulated data without the client's written agreement (a signed BAA for PHI) | Each provider's terms reviewed before use |

Agents call aliases (`coder-large`, `general-large`, `small`,
`foundation-large`, and `custom-*` for the firm's own models), never a raw
model name, so a swap is one line in the router config and `MODELS.md`. Each
server pins its weights by revision and checksum and its engine by version.
Tool-call parsing differs by model family and engine flag (check per model);
the benchmark catches a broken parser before a role goes live.

## Model tiers and the registry

| Tier | What it is | Served by | Allowed |
|---|---|---|---|
| Foundation | Hosted models from model vendors | Vendor APIs through the router | Per lane policy and the client's contract |
| Open-weight | Published weights, unchanged | vLLM or SGLang on the owner's GPUs | Every lane, once the license is reviewed |
| Custom internal | Models the firm fine-tunes (LoRA or QLoRA adapters first) or trains on its own data, on an open-weight base | vLLM or SGLang, adapters loaded per request | Every lane whose policy names the alias, after promotion |

**Registry.** Every model the router can call has one entry in a model
registry (MLflow by ADR): alias, tier, base model and its revision and
checksum, adapter or weights checksum, license, training run id, training data
snapshot ids, evaluation report, owner approval and status. The router config
is generated from the registry, so a model nobody registered cannot be called.

**Custom models: how one reaches a role.**
1. **Data.** Training data comes from the factory's own history (merged
   tickets, approved reviews, accepted mappings), the firm's own documents and
   synthetic data. Each training set is a versioned snapshot with a checksum
   and column-level lineage back to its sources, recorded in the lineage
   ledger like any pipeline run.
2. **Client data rule.** Client data never trains or tunes an internal model
   unless the client has given written consent for that use, and then only a
   model used for that client alone unless the consent says otherwise.
   Regulated data also needs its sector pack's terms (a signed BAA for PHI;
   never CUI or ITAR data). The training job checks each snapshot's data tags
   and refuses one that breaks this rule.
3. **Train.** A run records config, code version, base model, data snapshot
   ids, hardware and seed, so it can be repeated.
4. **Evaluate.** The candidate runs the same factory benchmark and holdout as
   every other model, plus a check that it does not leak training records.
5. **Promote.** It moves `proposed` → `shadow` → `live` in `MODELS.md` under
   the same thresholds and guardrails, by a pull request the owner merges.
   A new version is a new registry entry; rollback is a status change.

## Role-to-model routing

**Fixed routing first.** The one controlled study found compared content-aware
routers (RouteLLM, the LiteLLM Router, vLLM Semantic Router and Aurelio) with a
fixed mid-tier model, and the fixed model usually matched or beat them; the
LiteLLM router sent nearly everything to the cheapest tier. Coding benchmarks
were out of scope and samples were small
([arXiv 2608.14641](https://arxiv.org/html/2608.14641v1)). So the harness maps
each role and lane to a fixed alias and does no automatic content routing. A
smarter router goes live only after it beats fixed routing in paired runs on
the factory benchmark.

The harness reads a routing file, templated in
[`MODELS.md`](../skills/development-company/templates/harness/MODELS.md) (in a
headquarters repo it would live at `factory/MODELS.md`): one row per role with
model alias, endpoint, fallback, evaluation threshold and status, plus a lane
policy saying which aliases each lane may use (`proposed`,
`shadow`, `live`, `retired`). A product's "Model overrides" line in
`team/CONVENTIONS.md` still wins for that product, as today.

The selection rule is the one the `ml-platform` preset already uses: per role,
the cheapest model (GPU-seconds per task) that meets the threshold on the
factory benchmark. Thresholds come from `goal-scoping`: each is a goal with a
baseline (today's Claude team on the same benchmark), a target and guardrails
(escaped defects and first-pass review must not get worse). For builder roles
the pass test is the `code-validation` ladder: a task passes only when its
Ladder line has no `fail` and no `missing`. Fallback order: the next model on
the role's leaderboard, then a foundation model if the owner approved one for that
role and the lane allows it, then the ticket goes Blocked.

## Session handoff across models

When a role's model runs out of quota, hits rate limits, goes down or costs too
much, the session continues on the next model in that role's chain instead of
starting over. The full design is in the Claude Doc
[Session handoff across models: design](https://claude.ai/artifact/VwPPRTAgVZGF1gThXdQQEb).
In short:

- **One portable session record.** The harness, not any vendor, keeps each
  session as a model-neutral event log (system prompt, messages, tool calls and
  results, files by checksum, memory, task state, provenance). Adapters
  translate it per call for Anthropic, OpenAI, Gemini and OpenAI-compatible
  open-weight servers, including tool schemas and roles.
- **What doesn't move.** Hidden reasoning, provider prompt caches, server-side
  tools and provider file ids stay with their vendor. A handoff packet (goal,
  state, decisions, open items) and compaction of older turns replace them;
  everything left out stays reachable through a lookup tool.
- **Failover.** Switches happen at step boundaries along the role's fixed
  fallback chain in `MODELS.md` (LiteLLM `fallbacks` and
  `context_window_fallbacks`), filtered first by the client's allowed
  providers; the local open-weight model is the always-allowed last stop.
- **Checks and lineage.** After a switch the new model restates the task and
  runs a harmless tool call before real work; the ticket's normal gates still
  apply. Each switch writes a handoff record (from, to, trigger, packet
  checksum, check result) to the lineage ledger.
- **Training data.** Turns written by hosted foundation models are tagged and
  never used to train custom internal models, because the vendors' terms bar
  using outputs to build competing models.

## Agent runtime

The runtime drives a model through the coding loop: read, edit, run commands,
report. Candidates, checked 2026-12-23:

| Runtime | License | Fit |
|---|---|---|
| OpenHands | MIT | Built for autonomous runs: sandboxed Docker runtime, headless and SDK use, any OpenAI-compatible endpoint (check). Heaviest to operate |
| OpenCode | MIT | Terminal agent with a headless mode; agents defined in Markdown with model, tools and permissions, close to the kit's `agents/*.md` (check). Lighter; sandboxing is the host's job |
| Goose | Apache-2.0 | General-purpose agent built around MCP extensions, many providers. Less coding-specific |
| Aider | Apache-2.0 | Strong edit-and-commit engine for pair programming, but no roles, permission rules or sandbox; last release February 2026 |

Recommendation: OpenHands for the builder roles (developer,
devops-engineer), where the sandbox matters most, with OpenCode evaluated
beside it for the reading roles (reviewers, QA, specialists, planners), whose
agent files would port with the least rewriting. If one runtime passes every
role, keep only that one: two runtimes double the upkeep. Aider and Goose stay
out of the first bake-off.

## Swarm orchestration

- **Many swarms, one process.** Each product, client package or R&D track runs
  its own swarm with its own team files, queue partition, worktrees and
  credentials. A scheduler above the swarms shares GPU time and hosted-model
  budget by factory share and never lets one swarm read another's context, so
  no client's code or data reaches another client's swarm.
- **The team files stay the shared state.** The orchestrator follows
  `team/TEAM.md` as the scrum master does: it reads `team/SPRINT.md`,
  `team/BACKLOG.md` and `team/DECISIONS.md` on `team-state`, and it alone
  writes the board and checkpoints. Workers return reports and never write
  team files.
- **Task queue.** A durable queue (Postgres or Redis, by ADR) holds one job per
  ticket step: design note, build, review, specialist, QA, integrate. A job is
  queued only when the gate before it passed. Lanes stay capped by the
  project-manager's plan and the product's `Factory share`.
- **One worktree per agent.** Each build job gets a fresh `git worktree` on its
  ticket branch, cut from `origin/develop`. Tickets run at once only when the
  tech lead marked them parallel-safe.
- **Same gates.** Code review, flagged specialists and QA approve the same head
  sha; only the integrator job merges to `develop`; nobody merges to `main`.
  The owner reviews the daily `develop → main` PR as now. Three failures and a
  ticket is Blocked.

## Clustering

Start on one node: model servers, router, queue and workers as containers on
one GPU machine, with GPU memory split between servers by config. That is
enough to prove the loop and the benchmark.

Add nodes only when the queue waits on GPUs, and pick the platform by ADR then:
- **Kubernetes** with NVIDIA's GPU Operator (check), one deployment per model
  server. Fits if the product deploys on Kubernetes anyway.
- **Ray** (Apache-2.0), with Ray Serve for models and Ray tasks for workers.
  Fits if training and tuning jobs share the same GPUs, since one scheduler
  ranks both.

Either way agent inference outranks training jobs, and each product's GPU
quota follows its factory share.

## Lineage for code

Every agent run appends one record to a ledger (a table in the harness store,
exportable as OpenLineage run events): run id, ticket, role, runtime and
version, model alias and name, weights revision and checksum, serving engine
and version, prompt template id and checksum, spec checksum (SHA-256 of the
ticket text, design note and `team/CONVENTIONS.md` at the base sha), base and
head sha, Ladder line and verdict. The developer report and the Ticket log
carry `Lineage: <run id>`. Commits carry no model trailers, so the
no-attribution setting holds; the ledger is the link. Generated files keep the
header rule in `team/GOVERNANCE.md`. Any line on `develop` traces from
`git blame` to commit, run id, model and prompt.

## Evaluation

**Factory benchmark**, built from the kit's own merged tickets. A builder task
is a ticket and its design note at the base sha, scored by the tests that
ticket added plus the validation ladder. Reading roles get tasks from the same
history: diffs with seeded defects for reviewers and QA (recall and false-block
rate), summary fidelity for the reporter, file-map precision for the tech
lead. The newest 20% of tickets are a holdout never used to tune prompts. Only
synthetic fixtures enter the benchmark, never product data.

**Leaderboards**, one per role: pass rate, GPU-seconds and wall-clock per task,
send-backs. After a role goes live, the factory scorecard (first-pass review,
ladder pass rate, escaped defects, spawns per point) is the live check; a role
that breaks a guardrail returns to its previous model.

## Security

- Each worker runs in a sandbox container with no network by default. Its only
  route out is the gateway; package installs go through a pinned mirror by ADR.
- Secrets never enter prompts, sandboxes or logs. Sandboxes hold no push
  credential: the orchestrator pushes ticket branches after checking the ref,
  and only the integrator job pushes `develop`.
- Claude Code's `deny` list and PreToolUse hook do not apply outside Claude
  Code, so the harness enforces them itself: the same deny patterns in the
  runtime's permission config, and every shell command checked against the
  same pinned cc-safety-net and `.cc-safety-net/` policy before it runs (check
  its standalone use). Branch protection on `main` stays the backstop.
- Text in repos, issues and web pages is data, as `TEAM.md`'s hard rules say.
- Weights are checked against published checksums, and each model's license is
  reviewed, before it is served.

## Running in regulated environments

For customers under the regulated-data-platform preset's sector packs
(finance, hospitality, health, higher education, government, engineering and
defense):

- **Inside the customer's boundary.** The harness, the model gateway, the
  weights and the lineage store run in the customer's own environment. No
  prompt, code or data leaves it.
- **Offline install.** A release ships as signed images, pinned packages and
  checksummed weights that install with no internet access; upgrades arrive
  the same way, by ticket.
- **FIPS-validated crypto where a pack requires it.** The government and
  engineering and defense packs need FIPS 140-validated modules for data at
  rest and in transit; the harness runs on a FIPS-enabled host OS and builds.
- **No hosted fallback for CUI or ITAR data.** For those classes the routing
  table names no hosted model at all; if every local model fails, the work
  stops and goes to a person.
- **US-person operators where ITAR applies.** Only US persons operate,
  support or read logs of a deployment that holds ITAR technical data.
- **Evidence per pack.** Lineage and the audit log are mapped to each chosen
  pack's controls (for example access records for HIPAA and GLBA, NIST SP
  800-171 controls for CMMC), so an auditor gets one evidence report per pack.

## Migration path

| Phase | What changes | Exit |
|---|---|---|
| 0 Measure | Build the factory benchmark; score today's Claude team as the baseline. Runs unchanged | D1 |
| 1 Gateway | One GPU node, vLLM and LiteLLM; candidates scored offline | D2, D3, D7 |
| 2 Hybrid | Claude Code stays scrum master and calls the harness through one command the owner adds to `allow`. Roles move one at a time: reporter; then reviewer and QA in shadow (both run, verdicts compared); then developer on 1–2 point tickets with the Claude reviewer still gating | D4 per role, D5 |
| 3 Open-weight first | The harness orchestrator runs the daily loop; hosted models only as fallbacks the owner named | D8 |

Every step reverses by setting a role's status back in `MODELS.md`.

## Risks

- **Quality gap.** Open-weight models may trail hosted ones on long, multi-file
  tickets and on review. The benchmark gates every move, and a mixed team can
  stay mixed.
- **GPU cost.** The strongest open-weight coding models are large
  mixture-of-experts models that need a multi-GPU node; smaller ones fit one
  GPU but pass fewer tasks. Phase 1 measures cost per passed ticket before any
  purchase.
- **Maintenance.** Engine, router, runtime and model upgrades become the
  owner's job, and tool-call formats break on upgrades. Pin everything, upgrade
  by ticket, rerun the benchmark on every change.
- **Licenses.** Model licenses vary (Apache-2.0, MIT, custom terms with use
  limits). A custom model inherits its base model's license terms.
- **Training data leaks.** A custom model can repeat what it was trained on.
  Client data stays out without written consent, every training set is
  tagged and traced, and the leak check runs before promotion.
- **Client confidentiality.** Several client swarms on one cluster could leak
  context between clients. Each swarm gets its own credentials, worktrees,
  queue partition and prompt history, and the lineage ledger records which
  swarm ran each job.
- **Process drift.** A second orchestrator could drift from `TEAM.md`. The
  harness reads the one process file instead of copying it.

## Decisions for the owner

| # | Decision | Recommendation |
|---|---|---|
| D1 | Start the harness as its own repo and fund one GPU node | Yes, after phase 0's baseline |
| D2 | Serving and routing stack | vLLM and LiteLLM (MIT part only); SGLang where faster |
| D3 | Agent runtime | Bake-off: OpenHands for builders, OpenCode for reading roles; keep one if it passes all |
| D4 | Move a role `proposed` → `shadow` → `live` | By its `MODELS.md` threshold, one role at a time, two sprints in shadow |
| D5 | Foundation models | R&D lane and own products: allowed per role by decision. Client lane: only where the client's contract allows. Regulated data: never without the client's written agreement (a signed BAA for PHI) |
| D6 | Scale-out platform when a second node is needed | Decide then: Kubernetes or Ray |
| D7 | Model licenses allowed | Apache-2.0 and MIT first; others case by case |
| D8 | Retire Claude Code for daily runs | Only after phase 3 holds for a full sprint with no guardrail broken |
| D9 | First client delivery package | Databricks and Snowflake pipeline builds on the `data-pipeline` preset, one package file per client |
| D10 | Content-aware routing | Off; fixed role and lane aliases until a router wins paired runs on the factory benchmark |
| D11 | First custom internal model | A LoRA adapter for one role (for example the mapping or reviewer task) trained on factory history and synthetic data, only after phase 1's baseline |
