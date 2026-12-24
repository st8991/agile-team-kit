# Engineering conventions  (owned by tech-lead)

TEMPLATE — the tech lead fills this in on the first run from what the repo actually
uses. Developers, reviewers, specialists, QA and the integrator all follow it.

## Environment
<!-- Tools the run needs and their versions, checked at every standup, e.g.
- node 22.x, pnpm 9.x, uv 0.x, python 3.12
- Optional: docker (needed from S-0xx), Playwright for UI review
- GPU (if approved): GPU model, driver and CUDA versions; GPU-only tests skip without one -->
- Required by the development-company plugin's safety hook (`scripts/cc-safety-net.sh`): node 22+,
  openssl, and npm with registry access on a machine's first run.

## Commands
- Install: `<e.g. npm ci>`
- Build:   `<e.g. npm run build>`
- Lint:    `<e.g. npm run lint>`
- Typecheck: `<e.g. npm run typecheck>`
- Test:    `<e.g. npm test>`
- Dependency audit: `<e.g. npm audit --omit=dev; pip-audit>`

## Validation ladder
<!-- One command per rung (code-validation skill). Every ticket climbs it; CI runs
the same commands. A rung with no tool yet says `missing` and gets a story. -->
1. Format and lint: `<e.g. ruff format --check . && ruff check .>`
2. Type check: `<e.g. mypy src>`
3. Unit and property tests: `<e.g. pytest -q>` (property library: `<e.g. hypothesis>`, seeded)
4. Contract, schema and fitness-function tests: `<e.g. pytest -m contract>`
5. Lineage assertions: `<e.g. pytest -m lineage>` or `n/a: product writes no data`
6. Golden-data reconciliation: `<e.g. pytest -m golden>` or `n/a: product computes no numbers`
7. Security scan: `<e.g. pip-audit; gitleaks detect; semgrep --config auto>`
8. Reproducible build: `<e.g. build twice from a clean checkout and compare hashes>`

## Language & style
## Folder layout
## Testing
## Commits
Format: `T-0xx: <imperative summary>`
## Branches
`feat|fix|chore|docs/T-0xx-<short-slug>`, cut from `origin/develop`.

## Team settings (owner)
<!-- The agents ship with the development-company plugin, so tune them here instead of
editing agent files. The project-manager and Scrum Master read this section. -->
- Max parallel lanes: 2          <!-- 1–3 -->
- Model overrides: none          <!-- e.g. developer=haiku, qa=haiku to save usage -->
- Preset: none                   <!-- set by setup, e.g. regulated-data-platform -->
- Factory share: none            <!-- when you run several products: runs a week and max lanes from your
                                     factory report, e.g. "3 runs/week (Mon, Wed, Fri), 1 lane" -->
