# Changelog

## 0.3.0 · 2026-12-23

- New template `team/DEV_RULES.md`: owner rules (no AI attribution, hard rules
  in hooks and CI rather than prose, lessons turned into code first), plan
  review in a fixed order (product, design, architecture last), the side-bug
  ledger, a reflect step whose lessons need owner approval, a UI checklist with
  named design moves and button feedback, and a 20-row security checklist.
  The scrum master pastes it into the same prompts as the conventions.
- `team/FINDINGS.md` entries carry a key and a `seen` count: repeats bump the
  count instead of adding lines, and the product-manager triages open entries
  at backlog refinement, highest count first.
- New setup preset `regulated-data-platform`, for products that handle personal
  or regulated data. `/development-company setup` now asks whether a preset
  fits. The preset swaps in a `team/PRODUCT.md` with a "Regulated data" section,
  adds `team/GOVERNANCE.md` (classification, data contracts, lineage,
  control-total reconciliation, access and audit, model gates, generated code)
  and offers a starter roadmap, conventions and first request.
- `team/TEAM.md`: when `team/GOVERNANCE.md` exists, the scrum master pastes it
  into the same prompts as the conventions, and its "Definition of Done
  additions" join the Definition of Done. Projects without it are unchanged.
- tech-lead flags personal or regulated data for security and data, and gains a
  short section on GPU stacks, CPU-path CI, model evaluation gates and generated
  code. security-engineer and data-scientist gate the governance rules;
  code-reviewer and developer check generated files and synthetic fixtures.
- `team/CONVENTIONS.md` template gains a `Preset:` line and a GPU example. Run
  `/development-company templates` to see the changes in an existing project.
- New own skill `code-validation`: an eight-rung validation ladder (format and
  lint, type check, unit and property tests, contract and fitness-function
  tests, lineage assertions, golden-data reconciliation, security scan,
  reproducible build). Preloaded by developer, code-reviewer and qa-engineer;
  developer and QA reports carry a `Ladder` line, the reviewer blocks on a
  missing rung, and the Definition of Done requires it. CONVENTIONS.md gains a
  "Validation ladder" section.
- tech-lead runs an architecture design review: ADRs now list options
  considered and fitness functions (measurable architecture checks), tracked
  in a new "Fitness functions" table in DECISIONS.md and run as ladder rung 4.
- New own skill `goal-scoping`: goals with metric, baseline, target and
  guardrails, an MVP slice with non-goals, epics mapped to goals, and a
  per-sprint optimization loop (measure, pick the highest-leverage step, cut
  scope). product-manager owns a "Goals" section in BACKLOG.md and runs the
  goal check at the sprint review; project-manager ties the sprint goal and
  the retro to it; the product sync template gains a Goals table.
- regulated-data-platform preset: the starter roadmap adds the product pillars
  (incremental checksum-based indexing, workflow development, model tuning,
  model selection with leaderboards, parameter compression) with column-level
  lineage (OpenLineage by default) as the first-class requirement;
  GOVERNANCE.md covers lineage for indexes and models, model selection and
  compression.
- regulated-data-platform preset is now sector-neutral, with sector packs
  for finance (distressed-loan private equity), hospitality, health, higher education,
  government, and engineering and defense. Setup asks which apply; each pack
  adds data classes (PHI, education record, nonpublic personal information,
  deal confidential, CUI, ITAR technical data; cardholder data is never
  stored), tightens named GOVERNANCE.md sections and joins the Definition of
  Done. Its examples and starter roadmap use distressed-loan fund loan tapes
  and servicer reports and hospitality POS data. `docs/HARNESS.md` gains "Running in regulated environments".

- Factory operating layer, for one owner running the team on several product
  repos. New `/development-company factory` mode for a headquarters repo: the
  first run copies `factory/` (FACTORY.md with mission, services and the
  portfolio table; INTAKE.md with a request format and triage rules;
  SCORECARD.md; a weekly report template; `packages/` for client delivery
  packages) plus the guardrails; later runs read
  every product's team files read-only, update the factory scorecard and
  portfolio health, triage intake, have the project-manager propose each
  product's share of the usage budget, and write a weekly report that leads
  with the owner's decisions. It commits only to its own `factory-state`
  branch and never writes to a product repo.
- New `team/SCORECARD.md` template: one row per sprint, added by the
  project-manager on day 5. New own skill `factory-operations` defines each
  metric and its source. The reporter copies the scorecard's Latest lines into
  the day-5 and Monday reports; the ceo uses its trend as evidence at the
  weekly strategy review and retro.
- `team/SPRINT.md` gains a Ticket log (dates, send-backs, first QA ladder,
  agent spawns, outcome per ticket) that the scrum master keeps current at
  every checkpoint; `team/TEAM.md` says so. product-manager stories can carry
  `Request: R-0xx` and `Bug of: S-0xx` lines. `team/CONVENTIONS.md` "Team
  settings" gains a `Factory share` line that caps the project-manager's lanes.
- Three more setup presets: `data-pipeline` (batch and streaming lakehouse
  pipelines: data contracts, column-level lineage, data-quality checks with
  quarantine, idempotent backfills), `ml-platform` (evaluation-first model
  training, adapter fine-tuning, parameter compression by quantization,
  pruning and distillation, leaderboard-based model selection, serving with
  rollback) and `web-app` (starter answers only). Presets with a "Setup
  questions" section in `PRESET.md` now get those questions asked during setup.
- The kit checks itself: `python3 scripts/check-kit.py` (JSON, shell, Python,
  frontmatter, the SKILLS.md registry, relative links, doc counts, manifests,
  semver with a CHANGELOG entry) and `python3 tests/test_presets.py`. A hardened
  GitHub Actions workflow runs both and `claude plugin validate .` on every
  pull request and push to `main`.
- `maintainers/RELEASING.md`: semver rules, CHANGELOG format, release checks,
  release steps and rollback.
- Proposal, not shipped: `docs/HARNESS.md` designs a factory harness, the
  engine of the owner's internal software factory, that runs the same team and
  gates across three model tiers (foundation, open-weight and custom internal
  models, with a model registry and a promotion path for custom models) in two lanes (client delivery
  and R&D) (vLLM or SGLang behind a LiteLLM router with fixed role and lane
  aliases, no content-aware routing until it wins paired benchmark runs,
  several swarms at once with one worktree per agent, client delivery
  packages, lineage for generated code, a factory benchmark and a
  phased migration with owner decisions), with a role-routing template in
  `templates/harness/MODELS.md` that setup does not copy. The `ml-platform`
  and `regulated-data-platform` presets now default to open-weight,
  self-hosted models; a hosted model needs an owner decision, and for
  regulated data a signed BAA.

## 0.2.1 · 2026-11-22

The 2026-11-22 weekly skill update, rebased onto 0.2.0.

- New on-demand skills: `accessibility-engineering` (qa-engineer audits pages
  against WCAG 2.2 with pinned axe-core and pa11y), `cvss-scoring`
  (security-engineer adds a CVSS vector to findings) and `mythical-agent-month`
  (project-manager estimates in agent time beside story points).
- Re-pinned ui-ux-pro-max (form-error rules, design tokens), addyosmani and
  trailofbits; the shared accessibility checklist now follows WCAG 2.2.

## 0.2.0 · 2026-11-15

- Two new team skills, written by us: `ux-laws-and-motion` (twelve animation
  principles for UI motion plus eight UX laws: Fitts, hit areas, Hick, Miller,
  Doherty, Postel, Jakob, frequency of use) and `unslop-ui` (twenty fixes that
  stop interfaces looking AI-generated). Every principle has how to apply it and
  a check, with the failures that block a review marked.
- ux-designer preloads both and uses them for UX criteria, specs and its branch
  review. Developers load them on UX-flagged tickets; QA loads
  `ux-laws-and-motion` to check target sizes and loading feedback.
- `team/UX.md` template gains Motion and Interaction sections. Run
  `/development-company templates` to see the change in an existing project.
- Includes 0.1.1, the 2026-11-15 weekly skill update: `modernize` for the
  developer, six addyosmani skills and ui-ux-pro-max re-pinned.

## 0.1.0 · 2026-11-08

First release as a Claude plugin. Until now this repo was a kit you copied into
your project; it is now the plugin and its own marketplace.

- Installs from your Claude account (Customize → Plugins → Add marketplace) or from
  Claude Code's `/plugin`.
- `/development-company` command: `setup`, `run`, `sync`, `status`, `schedule`, `templates`.
- 13 agents ship in the plugin (`development-company:<role>`); 42 team skills ship in the
  plugin with their licenses and notices, no longer copied into projects.
- The cc-safety-net hook ships in the plugin and only acts in projects that
  `/development-company setup` initialised.
- Projects keep `team/`, `CLAUDE.md`, `.claude/settings.json` (now enables the
  plugin) and `.cc-safety-net/`.
- Includes the 2026-11-08 weekly skill update: i-have-adhd for the reporter,
  ui-ux-pro-max re-pinned to 4f2dbb6.
- New "Team settings" in `team/CONVENTIONS.md` for max lanes and model overrides,
  since adopters no longer edit agent files.
- Safety-hook policy template drops the project-level `audit` key, which
  cc-safety-net ignores at project scope and warned about on every blocked command.
