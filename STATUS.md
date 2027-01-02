# Status

This file says where the current state of the site is kept. It holds no state itself: read it from the sources below each time, because a copied state goes stale.

## Where to read it

- What is live: the `main` branch, served at https://rahman-tawhid.github.io/. `git log --oneline -10 origin/main` shows the latest changes.
- What is waiting to publish on a date: `ls _scheduled/` on `main`, and each folder's `publish.json` for its time and address. `python3 .github/scripts/publish_due.py --check` tests them all.
- What is in review or in draft: `gh pr list --state open`. Draft pull requests are pieces still being written and are not to be merged.
- Whether the publish-due Action is running cleanly: `gh run list --workflow publish-due.yml --limit 5`.
- The series plan, publish dates and open work orders for Latitude: the Moss record for Latitude (`project-latitude`). They are kept there, not in this repo.

## Handing over

A session that stops mid-piece leaves its branch pushed and its pull request open, as a draft if the piece is unfinished, with a line in the pull request body on what is done and what is left. The next agent starts from `gh pr list`.
