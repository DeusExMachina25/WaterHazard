# Rules for every AI agent working on WaterHazard

Three AI agents work on this repo: **Claude Code**, **Codex** (ChatGPT) and **Antigravity** (Gemini).
All of them follow this file. Claude reads `CLAUDE.md`, Codex reads `AGENTS.md`, Antigravity reads `GEMINI.md`;
the other two just point here, so there is one set of rules.

## Before you start

1. `git fetch origin --prune`, then `git status`. Never start on a dirty tree you did not make. If your branch is only behind its upstream, `git pull --ff-only`.
2. Read `docs/HANDOFF.md` first, especially **Who is working on what**, then skim the newest `docs/CHANGELOG.md` entry.
3. List open pull requests and the `claude/*`, `codex/*`, `antigravity/*` and `feat/*` branches.
   If one already touches the files you need, build on top of it or stop and ask the founder. Do not start a parallel version.
4. Add a row for your task to **Who is working on what** in `docs/HANDOFF.md` (agent, branch, files, started). Remove it when your PR merges or closes.

## Branches: who owns what

| Prefix | Owner |
|---|---|
| `claude/*` | Claude Code |
| `codex/*` | Codex |
| `antigravity/*` | Antigravity (Gemini) |
| `feat/*`, `fix/*`, `chore/*` | The founder. Older `feat/*` branches (PRs #12 to #14) came from Codex or Antigravity before this rule |

- One branch and one pull request per change, always cut from the latest `main`.
- Never push to, rebase, reset or force-push another agent's branch, and never overwrite uncommitted edits you did not make. If you need its work, wait for it to merge, or branch from it and say so in your PR.
- Name the agent in the PR title's first word in brackets, e.g. `[codex] Dashboard: …`, so the founder can tell who wrote what (all commits carry the founder's name).
- `main` only moves through merged pull requests, with CI green.

## Numbers and prices

- Code is the source of truth: `engineering/calcs.py` (dimensions), `hardware/bom_v1.py` (parts and prices), `finance/model.py` (business assumptions). Docs, sheets and decks copy from them, never the other way round.
- Never change a price, fee, payment term or sales volume without the founder's written yes. Put the yes (date and words) in the `docs/DECISIONS.md` entry.
- After a finance change: `python finance/model.py --check`. After a BOM change: `python hardware/bom_v1.py` then `git diff --exit-code hardware/bom.csv`. After a calcs change: `python engineering/simulate.py --check`.
- Every engineering figure is a design estimate until a bench or tank test confirms it. Label demo or sample data as such wherever a sponsor might see it.

## Shared docs (the hot spots)

- `docs/CHANGELOG.md`: add your entry at the top, under a heading that names your branch. When two branches both add entries, resolve the conflict by keeping both.
- `docs/HANDOFF.md`: change only the rows your work touched. Do not rewrite the whole file.
- `docs/DECISIONS.md`: before you add `D<n>`, check open PRs for the same number.

## Secrets and junk

- Secrets live only in `firmware/include/config.h` and `.env*` files (git-ignored). Use the `*.example` files for shapes.
- Never commit `node_modules/`, `.next/`, `.pio/` or other build output.
- Line endings are normalised to LF by `.gitattributes`, so Windows edits do not show up as whole-file changes.
