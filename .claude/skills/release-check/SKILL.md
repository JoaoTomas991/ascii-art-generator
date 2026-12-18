---
name: release-check
description: Orchestrates the full audit to run before cutting a release (a v* tag) or publishing the repo — runs generator-tester, shape-coverage-auditor and docs-sync-auditor in parallel, plus pitfall-reviewer on everything since the last release, and merges their reports into one release verdict. Use when the user asks whether main is ready to release, or before tagging.
---

# Release check

The broader counterpart of the `pre-commit` skill: instead of one pending
change, it audits the whole state of the branch being released (normally
`main`). It never tags, pushes or creates a release by itself.

## 1. Pin what's being released

```bash
git fetch origin
git status --short          # must be clean: audit committed code only
git log --oneline -1
git describe --tags --abbrev=0 2>/dev/null || echo "no previous tag"
```

Audit the commit you just printed. If the tree isn't clean, stop and ask
the user whether to commit, stash or audit something else.

Pick the interpreter the same way as in `pre-commit`: if `python3
--version` is older than 3.12, tell every agent to use a 3.12+ one
(`python3.12`, ...) in place of `python3`.

## 2. Launch the agents in parallel

In **one** message, with `run_in_background: false`, launch:

- `generator-tester` — regression battery on the current tree.
- `shape-coverage-auditor` — every declared shape/color/font synonym
  through the real pipeline.
- `docs-sync-auditor` — README/docs/CLAUDE/AGENTS/`ascii-art` skill claims
  against the code.
- `pitfall-reviewer` — the seven known bug patterns, on
  `git diff <last-tag>..HEAD -- ascii_art_generator/`. With no previous
  tag there is no meaningful range: skip this agent and say so in the
  report (each PR should already have had it via `pre-commit`).

All four only read the code or run the CLI, so they don't interfere.

Tell every agent two things in its prompt:

- Run with `HOME` set to a scratch directory, so `teach` and the other
  commands never touch the user's real `~/.config/ascii_generator/`. (The
  agents' own instructions say it too; repeating it costs nothing.)
- Every finding that depends on program behaviour must come with the exact
  command and what it printed. Re-run one or two of them yourself before you
  report a finding as fact: an auditor's description of a no-op or a failure
  is a claim until you have seen the command do it.

## 3. Merge the reports

| Check | Result |
|---|---|
| Regression battery | PASS / FAIL |
| Shape/synonym coverage | dead ends, duplicate keys |
| Docs in sync | drift found |
| Known bug patterns since last tag | PASS / findings / skipped |
| Version consistency | one version everywhere, or the places that differ |

Classify every finding:

- **Blocks the release** — battery FAIL, an unreachable shape, a
  pitfall-reviewer finding, an example command in the docs that
  doesn't work, or a version that differs between `setup.py`,
  `__init__.py` and the Makefile.
- **Doesn't block** — stale counts or wording in the docs that don't
  mislead a user.
- **Known gap** — a documented option that silently does nothing (a style or
  border that is ignored on some target). It does not block by itself, but a
  doc that promises it does, and that doc counts as stale.

Mark each finding **new** or **already in `<last-tag>`**. To tell, run the
reproducing command on a checkout of the last tag
(`git worktree add <scratch>/old <last-tag>`, then remove it). A problem that
was already in the last tag is not a regression of this release: list it
separately so the user can put it in the roadmap instead of holding the
release.

Verdict: **ready** only when nothing blocks. Otherwise list the blocking
items with how to reproduce each, and ask the user which to fix before
releasing. Fixes go through the normal flow (a branch, the `pre-commit`
skill, a PR), and the release check is rerun on the result.

## 4. Cutting the release (only when the user asks for it)

The check itself never tags. When the user then asks for the release, this
is the order that worked for v1.1.1:

1. Branch `release/vX.Y.Z` from an up-to-date `main`. Bump the version in
   `setup.py` and `ascii_art_generator/__init__.py` (the Makefile reads it from
   the package), turn `[Unreleased]` in `CHANGELOG.md` into
   `[X.Y.Z] - <date>` with an empty `[Unreleased]` above it, and update the
   compare links at the bottom. Run `make test` and `make version`.
2. Commit, push, open the PR and wait for all CI checks (three operating
   systems, Python 3.12 to 3.14) before merging with a merge commit.
3. Update `main`, then create the tag as an annotated one on the merge
   commit (`git tag -a vX.Y.Z -m vX.Y.Z <merge-commit>`) and push it. The tag
   starts `build-executables.yml`, which builds the three executables and
   creates the GitHub Release.
4. Wait for that workflow (`gh run watch`), then check
   `gh release view vX.Y.Z` lists the three assets and is not a draft.

Pushing a tag is public and hard to undo, so do 3 only after the user has
asked for the release, not just for the check.
