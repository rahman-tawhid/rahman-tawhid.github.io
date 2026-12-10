# rahman-tawhid.github.io

Personal site of Tawhid Rahman, served by GitHub Pages from `main`. Plain HTML and CSS: `index.html` is the homepage, `assets/site.css` styles every page, `assets/home.js` runs the homepage filter, and articles live in `work/`.

## Adding a card

1. Copy an existing card (`<a class="item" ...>`) in `index.html` and paste it into the shelf it belongs in. Cards run newest first within a shelf.
2. Set `data-cat` to one of `architecture`, `methods`, `analysis`, `visual-stories`, `essays`. This decides which filter chip shows it.
3. Set `data-date` to the first publish month as `YYYY-MM`, and write the same month in the meta line, for example `Dec 2026 &middot; ~10 min read`.
4. Never type a count. The chip counts and the Latest tag come from the cards' `data-cat` and `data-date` when the page loads. If two cards share the newest month, the first one on the page gets the Latest tag.
5. No em or en dashes in copy.
6. Check the page locally (`python3 -m http.server` from the repo root, then open http://localhost:8000/) at desktop width and at 375px.
