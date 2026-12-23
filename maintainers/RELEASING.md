# Releasing the plugin

How a change becomes a version adopters can install. The owner merges every
release; nothing here runs on its own.

## Versioning

The version lives in one place: `"version"` in `.claude-plugin/plugin.json`,
as semver `MAJOR.MINOR.PATCH`. Claude Code compares it with the installed copy
to decide whether there is an update, so **every change adopters should get
bumps it**; a merge without a bump may not reach installed copies.

| Bump | When | Examples |
|---|---|---|
| MAJOR | An adopter must change their repo by hand, or something they rely on goes away | a command or agent removed or renamed; a `team/` file renamed or restructured so old projects break; a guardrail model changed |
| MINOR | New behaviour that old projects can ignore or pick up with `/development-company templates` | a new agent, skill, preset or command; a process rule added to a template; a skill re-pinned with new behaviour |
| PATCH | Fixes and wording that change no behaviour | typos, broken links, clearer prompts, a re-pin with no behaviour change |

While the version is `0.x`, the process still moves fast: a change that would
be MAJOR bumps MINOR instead, and the CHANGELOG entry says what adopters must
do. The first `1.0.0` is a decision for the owner.

Versions only go up. Several merged PRs can share one bump if they ship
together; the CHANGELOG entry then lists all of them.

## CHANGELOG

Every version has an entry at the top of `CHANGELOG.md`, newest first:

```
## 0.4.0 · 2027-01-04

- What changed, in words an adopter understands, and what they must do
  (for example "run `/development-company templates` to see the new section").
```

`python3 scripts/check-kit.py` fails when `plugin.json` names a version with no
`## <version>` heading, and, on a pull request (`--base origin/main`), when the
version goes backwards.

## Checks before a release

CI (`.github/workflows/ci.yml`) runs these on every pull request and push to
`main`. Run them locally first:

```
python3 scripts/check-kit.py --base origin/main   # kit self-checks (needs shellcheck)
python3 tests/test_presets.py                     # setup templates and presets
claude plugin validate .                          # manifests, skills, agents, hooks
```

`claude plugin validate .` needs no sign-in; CI runs a CLI version pinned in
`.github/plugin-validate/package-lock.json`. To move that pin, change the
version in `.github/plugin-validate/package.json`, run
`npm install --package-lock-only --ignore-scripts` in that folder, and commit
both files in a PR.

Then a manual smoke test, which CI can't do: load the checkout with
`claude --plugin-dir .`, run `/development-company setup` on a scratch repo
(once with no preset and once with each preset the change touches), then one
`/development-company` run, and say in the PR what you saw.

## Release steps

1. On the release branch, bump `version` in `.claude-plugin/plugin.json`.
2. Add the CHANGELOG entry for that version, dated the day it merges.
3. Update the docs adopters read if they must do something differently:
   `README.md`, `docs/GETTING_STARTED.md`, the `team/SETUP.md` template, and the
   skill and agent counts (the kit check compares them with the folders).
4. New or re-pinned skills: `SKILLS.md` and `THIRD_PARTY_NOTICES.md` in the same
   PR (see CONTRIBUTING.md).
5. Open the PR to `main`; CI must be green. The owner reviews and merges.
6. Optional, by the owner after the merge: tag the merge commit `v<version>`
   and create a GitHub release whose notes are the CHANGELOG entry.

Adopters get the release with `/plugin` → update (or
`/plugin marketplace update development-company`), then
`/development-company templates` to see template changes.

## Rolling back

The marketplace serves `main`, so a bad release is fixed forward: revert the
merge in a PR, bump PATCH (a lower version would not reach installed copies),
and add a CHANGELOG entry that names the version it undoes. Adopters who
copied templates from the bad version keep them until they run
`/development-company templates`; say so in the entry.
