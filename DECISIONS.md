# Decisions

Settled choices for this site, oldest first, with the reason. Add a line when a choice is made; mark a line superseded and point to its replacement when one changes.

- **May 31, 2026. Plain HTML on GitHub Pages, no build step.** The site is a handful of pages. A generator would add a toolchain to install and keep current for no gain, and any agent can edit plain HTML.
- **Sep 29, 2026. One shared stylesheet, `assets/site.css`, light theme only.** The Schematic redesign moved every article onto the same stylesheet, so a style change is made once.
- **Sep 29, 2026. Visual stories live in their own repositories.** Each story has its own code and build. This repo holds only its homepage card.
- **Dec 10, 2026. Homepage counts and the Latest tag come from the cards.** `assets/home.js` counts cards by `data-cat` and tags the newest `data-date`. A typed count goes stale the day a card is added.
- **Dec 10, 2026. Every change reaches `main` through a pull request that Tawhid approves.** A merge to `main` is a deploy, so the approval is the publish decision.
- **Dec 28, 2026. Approved pieces publish on their date through a plain GitHub Action.** A piece waits in `_scheduled/<name>/`, which Pages does not serve, and `.github/workflows/publish-due.yml` moves it onto the site at its time. No AI call and no secrets in the run.
- **Dec 28, 2026. The repo is ready to move off Claude.** Rules for every implementer live in `AGENTS.md`; `CLAUDE.md` only points to it. Set-up and test commands, decisions and where to read state are written in the repo, so another provider or a local model can pick up the work.
- **Dec 30, 2026. The publish Action waits for the minute.** Measured Dec 28 to 30, GitHub started the half-hourly schedule only every three to nine hours. A run now starts on the merge, and any run that finds a piece due within a day waits for its time.
