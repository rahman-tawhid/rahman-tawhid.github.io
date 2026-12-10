/* Homepage filter. No dependencies. Without JavaScript the page shows every card.
   Cards are the elements with data-cat and data-date; counts and the Latest tag come from them. */
(function () {
  var cards = [].slice.call(document.querySelectorAll('[data-cat][data-date]'));
  var chips = [].slice.call(document.querySelectorAll('.chip[data-filter]'));
  var row = document.querySelector('.filters');
  if (!cards.length || !chips.length || !row) return;

  var shelves = [].slice.call(document.querySelectorAll('.shelf'));
  var status = document.getElementById('filter-status');
  var work = document.getElementById('work');
  var known = chips.map(function (c) { return c.getAttribute('data-filter'); });

  // Counts, read from the cards.
  chips.forEach(function (chip) {
    var f = chip.getAttribute('data-filter');
    var n = cards.filter(function (c) { return f === 'all' || c.getAttribute('data-cat') === f; }).length;
    var slot = chip.querySelector('.n');
    if (slot) slot.textContent = n;
  });

  // Latest tag on the newest card. data-date is YYYY-MM; a day (YYYY-MM-DD) breaks a tie.
  var newest = cards.reduce(function (a, b) {
    return b.getAttribute('data-date') > a.getAttribute('data-date') ? b : a;
  });
  var kind = newest.querySelector('.kind');
  if (kind) {
    var tag = document.createElement('span');
    tag.className = 'tag-latest';
    tag.textContent = 'Latest';
    kind.appendChild(tag);
  }

  function apply(filter) {
    var shown = 0;
    cards.forEach(function (c) {
      var on = filter === 'all' || c.getAttribute('data-cat') === filter;
      c.hidden = !on;
      if (on) shown++;
    });
    shelves.forEach(function (s) {
      s.hidden = !s.querySelector('[data-cat]:not([hidden])');
    });
    chips.forEach(function (chip) {
      chip.setAttribute('aria-pressed', chip.getAttribute('data-filter') === filter ? 'true' : 'false');
    });
    document.documentElement.setAttribute('data-filter', filter);
    if (status) status.textContent = 'Showing ' + shown + ' of ' + cards.length;
  }

  function fromHash() {
    var h = location.hash.replace('#', '');
    return known.indexOf(h) > 0 ? h : null;
  }

  function toFilterRow() {
    if (work) work.scrollIntoView();
  }

  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      var f = chip.getAttribute('data-filter');
      apply(f);
      history.replaceState(null, '', f === 'all' ? location.pathname + location.search : '#' + f);
    });
  });

  window.addEventListener('hashchange', function () {
    var f = fromHash();
    if (f) { apply(f); toFilterRow(); }
    else if (location.hash === '' || location.hash === '#work') apply('all');
  });

  row.hidden = false;
  var first = fromHash();
  apply(first || 'all');
  if (first) {
    toFilterRow();
    window.addEventListener('load', toFilterRow);
  }
})();
