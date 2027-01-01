/* The fridge temperature sheet with the visitor's own fridges on it (fridge-temperature-log.html).
   One layout, drawn by sheet-core.js (load it first): SVG for the picture on the page and for the PDF pack
   (_build/build_temperature_pdfs.py runs this file in node), and a real PDF. Nothing the visitor types leaves the page. */
(function (root) {
  'use strict';
  var S = root.brSheet || require('./sheet-core.js');
  var W = S.W, H = S.H, MM = S.MM, X = S.X, R = S.R, TOP = S.TOP, DEEP = S.DEEP, TINT = S.TINT, HEAD = S.HEAD, INK = S.INK, SOFT = S.SOFT, GRID = S.GRID, RULE = S.RULE, NDASH = S.NDASH;
  var Page = S.Page, clean = S.clean, width = S.width, fit = S.fit, wrap = S.wrap, two = S.two, runs = S.runs, box = S.box, TITLE = 'Fridge temperature log';
  var MAX = 10, DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], DEG = '°C';

  function rule(p, y) {
    runs(p, X, y, [['Fridges:', 600], ['5' + DEG + ' or below is the target, 8' + DEG + ' is the legal limit in England, Wales and Northern Ireland.', 400],
                   ['Freezers:', 600], [NDASH + '18' + DEG + ' or below.', 400]], 8.5);
    runs(p, X, y + 11.5, [['Circle any reading out of range, write down what you did, and recheck.', 400]], 8.5);
  }
  function head(p, lead) { S.head(p, TITLE, lead); }
  function foot(p, i, n) { S.foot(p, 'Free fridge temperature log', i, n); }
  var LEAD = 'Read at opening and before close, from the display or a clean probe between packs. Write the number, not a tick.';
  var LEAD1 = 'Read at opening, from the display or a clean probe between packs. Write the number, not a tick.';
  function target(u) { return u.freezer ? NDASH + '18' + DEG : '5' + DEG; }
  function named(units) {
    var n = { f: 0, z: 0 };
    return units.map(function (u) { var k = u.freezer ? 'z' : 'f'; n[k]++; return u.name || (u.freezer ? 'Freezer ' : 'Fridge ') + n[k]; });
  }

  function week(c) {
    var p = new Page(), y = TOP + 11.2 * MM, names = named(c.units), rows = [], half = c.twice ? [' · AM', ' · PM'] : [''];
    head(p, c.twice ? LEAD : LEAD1);
    two(p, y, 'Week starting', '', 'Business', c.business);
    c.units.forEach(function (u, i) { half.forEach(function (h) { rows.push([names[i], h, target(u) + ' or below']); }); });
    rows.push(['Probe check (ice water)', '', '0' + DEG + ', ' + NDASH + '1 to +1']);
    half.forEach(function (h) { rows.push(['Initials', h, '']); });
    y += 4.2 * MM;
    var hh = 23, left = H - y - hh - 177.5, rh = Math.min(left / rows.length, 35), more = Math.floor((left - rh * rows.length) / 24.4);
    var a = (R - X) * 0.3, b = (R - X) * 0.14, d = (R - X - a - b) / 7, end = y + hh + rh * rows.length, i;
    p.rect(X, y, R - X, hh, TINT);
    p.text(X + 5.7, y + 14.7, 'Unit', 9, 700, HEAD);
    p.text(X + a + 5.7, y + 14.7, 'Target', 9, 700, HEAD);
    rows.forEach(function (r, k) {
      var ry = y + hh + rh * k, base = ry + rh / 2 + 3.2, tail = width(r[1], 9, 600), f = fit(r[0], 9, 600, a - 9 - tail);
      if (k) p.line(X, ry, R, ry, GRID);
      p.text(X + 5.7, base, f.s, f.size, 600, INK);
      p.text(X + 5.7 + width(f.s, f.size, 600), base, r[1], 9, 600, INK);
      p.text(X + a + 5.7, base, r[2], 8.5, 400, SOFT);
    });
    for (i = 0; i < 7; i++) {
      p.line(X + a + b + d * i, y, X + a + b + d * i, end, GRID);
      p.text(X + a + b + d * (i + 0.5), y + 14.7, DAYS[i], 8.5, 700, HEAD, 'c');
    }
    p.line(X, y + hh, R, y + hh, DEEP, 1);
    box(p, X, y, R, end);
    rule(p, end + 14);
    y = end + 48;
    p.text(X, y, 'Out-of-range readings and what you did', 9, 600, INK);
    for (i = 1; i <= 2 + more; i++) p.line(X, y + 3 + 24.4 * i, R, y + 3 + 24.4 * i, '#8e9c95');
    two(p, H - 8 * MM - 24, 'Checked by (manager)', '', 'Date', '');
    foot(p, 0, 1);
    return [p];
  }
  function month(c) {
    var all = c.units.length, n = Math.ceil(all / (c.twice ? 6 : 8)), per = Math.ceil(all / n), out = [];
    for (var i = 0; i < n; i++) out.push(monthPage(c, c.units.slice(i * per, i * per + per), i, n));
    return out;
  }
  function monthPage(c, units, index, count) {
    var p = new Page(), y = TOP + 11.2 * MM, k = c.twice ? 2 : 1, day = 25, ini = c.twice ? 25 : 37, i;
    head(p, c.twice ? LEAD : LEAD1);
    two(p, y, 'Month', '', 'Business', c.business);
    y += 4.2 * MM;
    var cell = Math.min((R - X - day - ini * k - 92) / (units.length * k), c.twice ? 46 : 62), x = X + day, uw = cell * k;
    /* Narrow columns: names go on two lines, and AM and PM move down with the header. */
    var names = units.map(function (u) { return u.name && uw < 75 ? wrap(u.name, 8.5, 700, uw - 6) : [u.name]; });
    var low = !c.twice || names.some(function (n) { return n.length > 1; }) ? 10.5 : 0, hh = c.twice ? 46 + low : 46;
    var rh = (H - y - hh - 106) / 31, end = y + hh + rh * 31;
    p.rect(X, y, R - X, hh, TINT);
    for (i = 1; i <= 31; i++) {
      var ry = y + hh + rh * (i - 1);
      if (i > 1) p.line(X, ry, R, ry, '#b5c3bb', 0.6);
      p.text(X + day / 2, ry + rh / 2 + 3, String(i), 8.5, 600, INK, 'c');
    }
    units.forEach(function (u, n) {
      if (u.name) names[n].forEach(function (t, k) { p.fitted(x + uw / 2, y + 12.5 + 10.5 * k, t, uw < 75 ? 8.5 : 9, 700, HEAD, 'c', uw - 5); });
      else p.line(x + 6, y + 15, x + uw - 6, y + 15, RULE, 0.6);
      p.text(x + uw / 2, y + (c.twice ? 24.5 + low : 39), target(u) + (uw > 70 ? ' or below' : ''), 7.5, 400, SOFT, 'c');
      if (c.twice) {
        p.text(x + cell / 2, y + 39 + low, 'AM', 7.5, 700, HEAD, 'c');
        p.text(x + cell * 1.5, y + 39 + low, 'PM', 7.5, 700, HEAD, 'c');
        p.line(x + cell, y + 30 + low, x + cell, end, '#c9d5ce', 0.6);
      }
      p.line(x, y, x, end, '#6f8f80', 0.9);
      x += uw;
    });
    p.line(x, y, x, end, '#6f8f80', 0.9);
    p.text(x + ini * k / 2, y + 12.5, 'Initials', 8.5, 700, HEAD, 'c');
    if (c.twice) {
      p.text(x + ini / 2, y + 39 + low, 'AM', 7.5, 700, HEAD, 'c');
      p.text(x + ini * 1.5, y + 39 + low, 'PM', 7.5, 700, HEAD, 'c');
      p.line(x + ini, y + 30 + low, x + ini, end, '#c9d5ce', 0.6);
    }
    x += ini * k;
    p.line(x, y, x, end, GRID);
    p.text(x + 5, y + 12.5, 'Out of range:', 8.5, 700, HEAD);
    p.text(x + 5, y + 23.5, 'what you did', 8.5, 700, HEAD);
    p.text(X + day / 2, y + 12.5, 'Day', 8.5, 700, HEAD, 'c');
    p.line(X, y + hh, R, y + hh, DEEP, 1);
    box(p, X, y, R, end);
    rule(p, end + 13.5);
    two(p, H - 8 * MM - 22, 'Checked by (manager)', '', 'Date', '');
    foot(p, index, count);
    return p;
  }

  function pages(c) {
    var units = (c.units || []).slice(0, MAX).map(function (u) { return { name: clean(u.name, 40), freezer: !!u.freezer }; });
    if (!units.length) units = [{ name: '', freezer: false }];
    var k = { units: units, twice: c.twice !== false, business: clean(c.business, 60) };
    return c.period === 'week' ? week(k) : month(k);
  }

  function svg(p, label) { return S.svg(p, label || TITLE); }

  var api = { pages: pages, svg: svg, pdf: function (list, fonts) { return S.pdf(list, fonts, TITLE); }, max: MAX };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }

  /* ---------------------------------------------------------------- the page */
  var box0 = document.getElementById('fs');
  if (!box0) return;
  var list = box0.querySelector('.fs-list'), add = box0.querySelector('.fs-add'), view = box0.querySelector('.fs-view'), said = box0.querySelector('.fs-pages');
  var row0 = list.querySelector('.fs-row').cloneNode(true);

  function state() {
    return {
      period: box0.querySelector('input[name="fs-period"]:checked').value,
      twice: box0.querySelector('input[name="fs-checks"]:checked').value === '2',
      business: box0.querySelector('#fs-business').value,
      units: [].map.call(list.querySelectorAll('.fs-row'), function (r) { return { name: r.querySelector('input').value, freezer: r.querySelector('select').value === 'freezer' }; })
    };
  }
  function label() {
    var rows = list.querySelectorAll('.fs-row');
    [].forEach.call(rows, function (r, i) {
      r.querySelector('input').setAttribute('aria-label', 'Name of unit ' + (i + 1));
      r.querySelector('select').setAttribute('aria-label', 'Fridge or freezer, unit ' + (i + 1));
      r.querySelector('button').setAttribute('aria-label', 'Remove unit ' + (i + 1));
      r.querySelector('button').style.visibility = rows.length > 1 ? '' : 'hidden';
    });
    add.hidden = rows.length >= MAX;
  }
  function draw() {
    var c = state(), p = pages(c);
    view.innerHTML = svg(p[0], (c.period === 'week' ? 'Weekly' : 'Monthly') + ' fridge temperature sheet with your fridges');
    said.textContent = p.length > 1 ? 'This makes ' + p.length + ' pages. The first one is shown.' : '';
  }
  function changed() { S.load(); draw(); }
  list.addEventListener('input', changed);
  list.addEventListener('change', changed);
  list.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    var r = b.closest('.fs-row'), near = r.nextElementSibling || r.previousElementSibling;
    if (!near) return;
    r.remove(); label(); changed(); near.querySelector('input').focus();
  });
  add.addEventListener('click', function () {
    if (list.querySelectorAll('.fs-row').length >= MAX) return;
    var r = row0.cloneNode(true);
    r.querySelector('input').value = '';
    r.querySelector('input').placeholder = 'Name';
    r.querySelector('select').value = 'fridge';
    list.appendChild(r); label(); changed(); r.querySelector('input').focus();
  });
  box0.addEventListener('change', function (e) { if (e.target.type === 'radio') changed(); });
  box0.querySelector('#fs-business').addEventListener('input', changed);
  label();

  root.brFridgeSheet = {
    download: function () {
      var c = state(), p = pages(c);
      if (typeof gtag === 'function') gtag('event', 'fridge_sheet_make', { period: c.period, checks: c.twice ? 2 : 1, units: c.units.length });
      return S.save(p, TITLE, 'fridge-temperature-log-' + c.period + '.pdf');
    }
  };
  /* The "PDF" button next to Excel and Word gives the visitor's own sheet here, also after more changes. */
  var gate = box0.querySelector('[data-gate]');
  gate.addEventListener('click', function (e) {
    var a = e.target.closest('.g-file');
    if (a && /\.pdf$/.test(a.getAttribute('href'))) { e.preventDefault(); root.brFridgeSheet.download(); }
  });
})(typeof window !== 'undefined' ? window : this);
