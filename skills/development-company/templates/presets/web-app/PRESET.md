# Preset: web app

For products that are mostly a **web application**: pages or a single-page
app, an API behind it, and a database. The base process already covers this
well, so the preset changes no team files; it only offers starters that put
accessibility, end-to-end tests and safe deploys in from the first sprint.

`/development-company setup` offers this preset. If the owner picks it, setup:

1. Copies the base template as usual. This preset has no files that replace
   or add to it.
2. Records `Preset: web-app` under "Team settings" in `team/CONVENTIONS.md`.
3. Asks the setup questions below and offers the three starters as the default
   answers to setup's questions. The owner edits or replaces them; nothing here
   is project data.

The preset adds no agents and no hooks and changes no guardrail. Tickets that
change what users see are flagged `ux` by the tech lead as usual, and the
ux-designer and qa-engineer gate them.

## Setup questions
Ask one at a time; write each answer where it says. Never guess: a skipped
answer stays `<…>` and becomes a question for the owner.
- Frontend, backend and database, and where it will be hosted → CLAUDE.md
  "Decisions already made".
- Who signs in, and how (none in v1, email link, a provider) → CLAUDE.md
  "Decisions already made".
- Which browsers and devices must work → `team/PRODUCT.md` "What good looks
  like".

## Starter: Roadmap (for CLAUDE.md)

1. **Foundation:** build, lint, type check and test from the repo root; the
   validation ladder in CI on pull requests; a preview build per pull request
   if the host offers one for free.
2. **Walking skeleton:** one page that calls one API endpoint that reads one
   table, deployed to a non-production environment, with an end-to-end test.
3. **Design system:** tokens, layout, and the handful of components the first
   features need, with accessibility built in (WCAG 2.2 AA).
4. **First user journey:** the most important thing a user does, end to end,
   with unit, API and end-to-end tests and an accessibility check.
5. **Accounts and data safety:** sign-in, authorization on every endpoint,
   input validation at the edges, and backups.
6. **Release:** a staging environment, a production deploy the owner
   approves, a rollback step, and error monitoring.

## Starter: Conventions (for CLAUDE.md)

- Type-checked code in strict mode; no untyped escape hatches without a
  comment that says why.
- Every page passes an automated accessibility check (WCAG 2.2 AA) in CI,
  and every interactive element works with a keyboard.
- Each user journey has an end-to-end test (for example Playwright) that runs
  in CI against a local build, never against production.
- Tests never call live third-party APIs; use recorded fixtures or local
  fakes.
- Every endpoint checks who is asking and what they may do, and validates
  its input.
- Secrets live in the host's secret store, never in the repo or the client
  bundle.

## Starter: First request (for team/INBOX.md)

Kickoff. First propose goals from PRODUCT.md (goal-scoping skill): for example
time for a new user to finish the first journey, share of pages passing the
accessibility check (target 100%), and p95 page load on a mid-range phone.
Mark targets I haven't given as proposed and ask me. Then turn the Roadmap in
CLAUDE.md into stories. Sprint 1 is the foundation and the walking skeleton:
root build, lint, type check and test commands, the validation ladder in CI,
and one page calling one endpoint with an end-to-end test. Ask me anything
about hosting, sign-in or cost under "Questions for owner".

## Allow rules to offer

The settings template already allows `npm run`, `npm ci`, `npx` and `pnpm
install`. Offer only the stack's other commands, for example
`"Bash(pnpm exec playwright:*)"` or `"Bash(cargo test:*)"`. Deploy commands
stay out of `allow`: the owner approves every production step.
