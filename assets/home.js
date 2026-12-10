/* Homepage: filter chips, card counts and the Latest tag. No dependencies.
   Cards carry data-cat and data-date (YYYY-MM). With JavaScript off, every card shows. */
(function () {
  var cards = [].slice.call(document.querySelectorAll('[data-cat]'));
  var bar = document.querySelector('.filters');
  if (!bar || !cards.length) return;
  var chips = [].slice.call(bar.querySelectorAll('button[data-filter]'));
  var names = chips.map(function (b) { return b.getAttribute('data-filter'); });

  // Counts come from the cards, never typed by hand.
  chips.forEach(function (b) {
    var f = b.getAttribute('data-filter');
    var n = cards.filter(function (c) { return f === 'all' || c.getAttribute('data-cat') === f; }).length;
    b.querySelector('.count').textContent = n;
  });

  // Latest: newest data-date; on a tie, the first such card on the page.
  var newest = cards.reduce(function (best, c) {
    return !best || c.getAttribute('data-date') > best.getAttribute('data-date') ? c : best;
  }, null);
  var kind = newest.querySelector('.kind');
  if (kind) {
    var tag = document.createElement('span');
    tag.className = 'latest';
    tag.textContent = 'Latest';
    kind.appendChild(tag);
  }

  var shelves = [].slice.call(document.querySelectorAll('.shelf'));

  function apply(f) {
    if (names.indexOf(f) < 0) f = 'all';
    chips.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-filter') === f)); });
    cards.forEach(function (c) { c.hidden = !(f === 'all' || c.getAttribute('data-cat') === f); });
    shelves.forEach(function (s) { s.hidden = !s.querySelector('[data-cat]:not([hidden])'); });
    return f;
  }

  function fromHash() { return decodeURIComponent(location.hash.slice(1)) || 'all'; }

  function choose(f, scroll) {
    f = apply(f);
    var url = location.pathname + location.search + (f === 'all' ? '' : '#' + f);
    history.replaceState(null, '', url);
    if (scroll) bar.scrollIntoView({ block: 'start' });
  }

  bar.hidden = false;
  bar.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-filter]');
    if (b) choose(b.getAttribute('data-filter'), false);
  });
  [].forEach.call(document.querySelectorAll('[data-filter-link]'), function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      choose(a.getAttribute('data-filter-link'), true);
    });
  });
  window.addEventListener('hashchange', function () { apply(fromHash()); });

  var initial = fromHash();
  if (names.indexOf(initial) > 0) { apply(initial); bar.scrollIntoView({ block: 'start' }); }
  else apply('all');
})();
