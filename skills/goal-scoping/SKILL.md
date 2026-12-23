---
name: goal-scoping
description: Turns the owner's vision into measurable goals (outcome metric, baseline, target, guardrail metrics), scopes the smallest MVP slice with explicit non-goals, maps goals to epics, and runs an optimization loop every sprint - measure against the goals, pick the highest-leverage next step, cut scope that moves no goal. Use at kickoff, when the roadmap or PRODUCT.md changes, when ordering the backlog, at the day-5 goal check and in the retro.
---

# Goal scoping and optimization

Our own wording. Where this skill differs from CLAUDE.md, `team/TEAM.md`,
`team/PRODUCT.md` or the owner's decisions, those win. The owner sets
direction; this skill makes it measurable. It never invents a business target.

Goals live in the "Goals" section at the top of `team/BACKLOG.md`, which only
the product-manager edits. The CEO's north star in `team/STRATEGY.md` sits
above them: every goal should explain how it moves the north star.

## 1. Goals from the vision

Read `team/PRODUCT.md` ("What this product is", "What good looks like", Must /
must not), the CLAUDE.md Roadmap, the north star and new INBOX items. Write at
most five active goals, each as one row:

| Field | What it holds | Test |
|---|---|---|
| **Id and outcome** | `G<n>`: what changes for the user, in the owner's words | A user would notice |
| **Metric** | One number, its definition, and how the team computes it (test, script, query on synthetic data or a frozen evaluation set) | The team can measure it without asking anyone |
| **Baseline** | Today's value, measured; or `unknown, S-0xx measures it` | Never guessed |
| **Target** | Value and date | Owner-stated, or `proposed` |
| **Guardrails** | Metrics that must not get worse while chasing this one (cost per run, p95 latency, reconciliation mismatches, PHI in logs, open high findings) | Each has a limit |
| **Status** | `proposed`, `confirmed` (owner said so), `met`, `dropped` | |

A target the owner did not state is `proposed`: add it to "Questions for owner"
with your recommended value and why. A goal whose metric the team cannot
compute is not a goal yet; its first story builds the measurement. Every rule in
CLAUDE.md, `team/GOVERNANCE.md` and the Definition of Done is a standing
guardrail and is never traded for a goal.

## 2. The MVP slice and non-goals

Pick the top goal and scope the thinnest end-to-end slice that moves its
metric: one source, one output, one user, real-shaped synthetic data, the full
validation ladder (`code-validation`). Then write the non-goals: what the MVP
deliberately leaves out, each with "revisit when <signal>". Non-goals go under
the Goals table so grooming can point at them when a request drifts.

## 3. Goals to epics

Each epic names the goal(s) it moves and its exit signal (the metric value at
which it is done). An epic that moves no goal is a non-goal or a question for
the owner. Order epics by which goal is furthest from target and most
important to the owner. Break epics into features and stories with the usual
skills (`spec-driven-development`, `to-tickets`); the first story of a new epic
gets the tech-lead's architecture design review before its tickets start.

## 4. The optimization loop (every sprint)

1. **Measure** (day 5, at the sprint review): each goal's metric and
   guardrails now, beside baseline and target. Append one row per goal to the
   "Goal check" log with the date and the evidence (test output, report file).
2. **Explain**: which accepted stories moved which metric, and which moved
   nothing. A story that shipped and moved nothing is a lesson, not a failure;
   write it down.
3. **Pick the next step**: rank Ready candidates by leverage =
   expected metric movement × confidence ÷ points, then adjust for
   dependencies and risk. Reorder the backlog so the top of it is the
   highest-leverage work. Use `mythical-agent-month` when wall-clock or usage
   matters more than points.
4. **Cut**: stories and features that move no confirmed goal leave the sprint
   and drop to non-goals or the bottom of the backlog, with one line why. Scope
   is cut before quality: never cut a guardrail, a Definition of Done item or a
   validation rung.
5. **Re-target only with the owner**: a target that looks wrong, or a goal
   that is met, goes to the next product sync as a recommendation.

The goal check feeds three places: the next sprint planning (the sprint goal
names the `G<n>` it moves), the retro's data, and the Monday product sync's
roadmap status.

## Goals section format (team/BACKLOG.md)

```
## Goals
North star: <from team/STRATEGY.md>

| Id | Outcome | Metric (how measured) | Baseline | Target (by) | Guardrails | Status |
|---|---|---|---|---|---|---|
| G1 | ... | ... | ... | ... | ... | proposed |

### Non-goals (MVP)
- <what we are not doing> (revisit when <signal>)

### Goal check log
| Date | Sprint | Goal | Value | Target | Guardrails ok? | Evidence | Next step |
|---|---|---|---|---|---|---|---|
```
