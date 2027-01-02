# AGENTS.md: rahman-tawhid.github.io

The global floor (`~/.codex/AGENTS.md`, `~/.config/opencode/AGENTS.md`, or the first half of `~/.claude/CLAUDE.md`) already carries the protocol, routing and gates. This file adds only what is specific to this repo, for every implementer: Claude, Codex, OpenCode or a local model.

## Identity

- Project: Latitude, Tawhid's personal publication site (articles, the chief of staff series, visual story cards).
- Repo: `~/Developer/rahman-tawhid.github.io`, GitHub `rahman-tawhid/rahman-tawhid.github.io` (public).
- Live site: https://rahman-tawhid.github.io/
- Issue source: Moss work orders for Latitude. No Linear writes from runs in this repo.
- Stack: plain HTML and CSS, one small script (`assets/home.js`), no build step, no dependencies. Python 3 standard library for the publishing script.
- Git context: PR only. Branch in your own worktree off `origin/main`; never commit to `main`. GitHub Pages serves `main`, so a merge is a deploy.

## Commands

Set-up: none. Clone and open. There is nothing to install.

```
git worktree add ../wt-<order> -b <branch> origin/main
cd ../wt-<order>
python3 -m http.server 8000        # serve locally, open http://localhost:8000/
```

Tests and checks (the same set `tools/ci-local.sh` runs, and the gate for `aios-ship --local-ci`):

```
python3 -m unittest discover -s .github/scripts    # publishing script tests
python3 .github/scripts/publish_due.py --check     # every waiting piece in _scheduled/ is well formed
sh tools/ci-local.sh                               # both of the above
```

Ship: `aios-ship --no-merge --local-ci` from the worktree, or `gh pr create` where the AI OS tools are absent.

Manual check for any page change: open the page at desktop width and at 375px. For the homepage, click each filter chip and load `/#visual-stories` directly.

## Work sequence

Draft on a branch, open a pull request, Tawhid approves, merge. A piece never publishes by itself from a pull request: it goes live only by a merge to `main`, or by the publish-due Action releasing a piece that was already merged into `_scheduled/`.

## Project notes

- `README.md` holds the how-to: page layout, adding a homepage card, publishing on a date.
- `DECISIONS.md` holds the settled choices and why. Add a line when a choice is made.
- `STATUS.md` says where to read the current state. It holds no state itself.
- Never type a count on the homepage; the chips count cards on load.
- Visual stories (`/earth-history/` and the others) live in their own repositories; this repo holds only their cards.
- Prose on every page follows the house prose rules (`references/writing-standards/house-prose.md` in the AI OS repo). No em or en dashes.
- `CLAUDE.md` only points here. There are no Claude-only parts in this repo.
