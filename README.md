# rahman-tawhid.github.io

Source of https://rahman-tawhid.github.io/. Plain HTML and CSS, no build step. GitHub Pages serves the `main` branch, so a merge to `main` is the deploy.

## Layout

- `index.html` is the homepage: hero, filter row, featured card, shelves of cards.
- `assets/site.css` is the shared stylesheet for the homepage and every article.
- `assets/home.js` runs the homepage filter. It has no dependencies. With JavaScript off the page shows every card.
- `work/` holds the articles. The visual stories (`/earth-history/`, `/shannon-game/`, `/six-core-concepts/`) are served from their own repositories.

## Local check

```
python3 -m http.server 8000
```

Open http://localhost:8000/ at desktop width and at 375px. Click each filter chip, then load `/#visual-stories` directly.

## Adding a card

1. Copy an existing card (an `<a class="item">` element) inside the shelf it belongs to. Cards run newest first within a shelf, so a new card usually goes at the top. Set its `href`, glyph, label, title, blurb and meta line. The meta line shows month and year, for example `Dec 2026 · ~10 min read`.
2. Set `data-cat` to one of `architecture`, `methods`, `analysis`, `visual-stories`, `essays`. This decides which filter chip shows the card.
3. Set `data-date` to the month of first publication as `YYYY-MM`. The script puts the Latest tag on the card with the newest `data-date`. If two cards share the newest month, add the day to the newer one (`2026-12-10`).
4. Never type a count. The numbers in the filter chips are counted from the cards when the page loads, and the Latest tag moves by itself.

A new category needs a chip in the filter row (`<button class="chip" data-filter="...">`) with the same value as the cards' `data-cat`. The address hash follows the chip, for example `/#visual-stories`.

## Publishing on a date

An approved piece can be merged before its date. It waits in `_scheduled/<name>/`, a folder GitHub Pages does not serve, and a GitHub Action moves it onto the site when its time comes.

1. Put the page and its images in `_scheduled/<name>/files/`, at the paths they will have on the site, for example `files/work/<page>.html`.
2. Put the homepage card, one `<a class="item">` element, in `_scheduled/<name>/card.html`. Use the publish date as its `data-date`. Use `class="item wide"`, which fills its own row, so the cards around it keep their places. A new glyph goes in `index.html` in the same pull request.
3. Write `_scheduled/<name>/publish.json`:

   ```json
   {"at": "2027-01-07T18:30:00+05:30", "url": "/work/<page>.html", "shelf": "series"}
   ```

   `shelf` is the `id` of the homepage section the card goes in.
4. Run `python3 .github/scripts/publish_due.py --check`, then merge on approval.

The Action starts on the merge and several times a day after it. A run that finds a piece due within a day waits for its minute, so the page appears a few minutes after its time. It commits to `main`, asks Pages for a build and checks that the page opens; if anything fails, the run turns red. To hold a piece, change its date or remove its folder. The repository is public, so a waiting piece can be read in the source before its date.

Tests: `python3 -m unittest discover -s .github/scripts`
