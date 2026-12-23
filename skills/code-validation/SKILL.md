---
name: code-validation
description: The validation ladder every ticket climbs before it counts as done - format and lint, type check, unit and property tests, contract, schema and architecture fitness-function tests, lineage assertions, golden-data reconciliation, security scan and reproducible build. Says when each rung applies, what blocks, and the one-line Ladder record developers, reviewers and QA report. Use when finishing a ticket, reviewing one, verifying one in QA, or setting up a project's validation commands.
---

# Code validation

Our own wording. Where this skill differs from CLAUDE.md, `team/TEAM.md`,
`team/CONVENTIONS.md` or `team/GOVERNANCE.md`, those win.

Every ticket climbs the same ladder, cheapest rung first. A rung either passes,
fails, or does not apply for a stated reason. "Tests pass" is not the claim;
the Ladder line is.

## The ladder

| # | Rung | Applies when | Passes when |
|---|---|---|---|
| 1 | **Format and lint** | always | the format check and linter report nothing on the whole repo, with no new disable comments |
| 2 | **Type check** | the language has one | zero errors; no new `any`/`ignore`/`cast` without a one-line reason |
| 3 | **Unit and property tests** | always | full suite green; every acceptance criterion has a test that would fail if it broke; parsers, serializers, mappings and calculations add a property (roundtrip, invariant or oracle; see `property-based-testing`) with a fixed seed |
| 4 | **Contract, schema and fitness-function tests** | the ticket touches a public interface, a data contract, a schema, or code an ADR fitness function covers | inputs and outputs validate against the versioned contract or schema; breaking changes carry a new version; every fitness function in `team/DECISIONS.md` stays within its threshold |
| 5 | **Lineage assertions** | the ticket adds or changes a step that writes data, an index or a model | a test runs the step on synthetic fixtures, collects the lineage it emits, and asserts every output column traces to at least one source column (or a declared constant or derivation with named inputs), every named input exists in the source contract, and no output column lacks lineage |
| 6 | **Golden-data reconciliation** | the ticket produces or changes a number or a loaded dataset | outputs match the data-scientist's hand-checked golden set exactly or within the stated tolerance, and output control totals (row counts, amount sums) reconcile to the source's; any golden change has the data-scientist's sign-off |
| 7 | **Security scan** | always | dependency audit, secret scan and the static analyser report no new high or critical finding; personal-data patterns do not appear in logs, errors or fixtures (with `team/GOVERNANCE.md`) |
| 8 | **Reproducible build** | always | a build from a clean checkout with the lockfile succeeds; built artifacts (and generated code, when the product generates code) come out byte-identical on a second run |

The commands for each rung live in the "Validation ladder" section of
`team/CONVENTIONS.md`, written by the tech-lead and run in CI by the
devops-engineer. Developers, reviewers and QA run those commands, not their own.

## Rules

- **No rung is skipped by weakening it.** Never disable a test, lint rule,
  type check, scan or CI job, lower a threshold, or mark a test skipped to make
  a rung pass (TEAM.md hard rule). Fix the code or report BLOCKED.
- **`n/a` needs the reason from the table.** "Rung 5 n/a: ticket writes no
  data" is fine; "n/a: no time" is a fail.
- **A rung with no command yet is `missing`, not a pass.** Report it as a
  `Findings:` line so the tech-lead adds a story. If the ticket itself needs
  that rung (it writes data and rung 5 has no harness), the ticket adds the
  check or comes back BLOCKED.
- **Tests check behaviour, not the code's own output.** Expected values are
  hand-derived or come from the data-scientist's spec, never pasted from a run.
- **Fixtures are synthetic and seeded.** Rungs 3, 5 and 6 never use real
  personal data or live external systems.
- **Same head sha.** A Ladder line is about one commit. New commits mean a new
  line.

## The Ladder record

Every developer DONE report and every QA report carries one line:

```
Ladder @<short sha>: 1 ok · 2 ok · 3 ok 128/128 (+4 prop) · 4 ok · 5 ok 23/23 cols · 6 n/a: no numbers · 7 ok · 8 ok
```

Use `ok`, `fail: <what>`, `n/a: <reason>` or `missing`. Counts help where they
exist (tests, columns with lineage, golden rows).

## Who does what

- **developer** climbs every rung on its branch before reporting DONE and
  pastes the Ladder line. Fails are fixed, not reported as done.
- **code-reviewer** checks that the line is present and honest for the diff:
  a new output column needs a lineage assertion, a new contract or schema
  needs a contract test, a parser needs a property, an ADR with fitness
  functions needs them wired. A missing or wrong rung is blocking.
- **qa-engineer** re-runs the whole ladder from a clean checkout of the head
  sha and reports its own Ladder line beside the criteria. A rung that passed
  for the developer and fails for QA is a FAIL with both outputs.
- **data-scientist** (flagged `data`) owns the golden sets and signs off rungs
  5 and 6 on its review.
- **tech-lead** keeps the commands in CONVENTIONS.md and the fitness functions
  in DECISIONS.md current, and adds the story when a rung is `missing`.
