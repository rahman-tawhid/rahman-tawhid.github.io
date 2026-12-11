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
