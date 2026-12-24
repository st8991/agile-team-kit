# Factory reports

One file per weekly factory review, `YYYY-MM-DD.md`, written by
`/development-company factory`. Read "Decisions only you can make" first; the
rest is there if you want it. Under 400 words.

---

## Template

```
# Factory report · YYYY-MM-DD
**Portfolio:** <n> products · green <g> · yellow <y> · red <r> · unknown <u>
**This week:** <s> stories / <p> pts accepted · <e> escaped defects · owner queue <q>, oldest <d> days

## Decisions only you can make
1. <decision> · options: <A> / <B> · recommended: <A>, because <one line> · answer in: <file or repo>
<!-- In this order, only what is really waiting on the owner: red products and
what would fix them; capacity shares to change; owner-only intake requests;
develop → main PRs waiting (repo, age); product "Needs you" items older than
7 days; proposed goal targets. Empty only if nothing waits. -->

## Paste into product inboxes
- <product> (`team/INBOX.md`): `- YYYY-MM-DD · R-0xx · <request in one line> (Done when: <...>)`

## Portfolio
| Product | Health (why) | Sprint / day | Goals | Throughput | First-pass review | Ladder | Escaped |
|---|---|---|---|---|---|---|---|

## Shipped since last week
- <product>: <what the owner can now do, one line>

## Capacity
Proposed shares (project-manager): <product> <runs/week, lanes> · ... Why: <one line>
Change one by copying it into that product's team/CONVENTIONS.md "Team settings".

## Intake
New <n> · routed <n> · parked <n> · declined <n> · waiting on you <n>
```
