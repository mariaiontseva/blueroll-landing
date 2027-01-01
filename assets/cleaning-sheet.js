/* The cleaning schedule for the visitor's own kitchen (kitchen-cleaning-schedule-template.html): a week to initial, and how
   each job is done with its precautions, the same things the cleaning schedule in Safer Food, Better Business asks for.
   Drawn by sheet-core.js (load it first); _build/build_cleaning_extra.py runs this file in node for the PDF pack and
   _build/build_cleaning_maker.py for the buttons on the page. Nothing the visitor types leaves the page. */
(function (root) {
  'use strict';
  var S = root.brSheet || require('./sheet-core.js');
  var H = S.H, MM = S.MM, X = S.X, R = S.R, TOP = S.TOP, DEEP = S.DEEP, TINT = S.TINT, HEAD = S.HEAD, INK = S.INK, SOFT = S.SOFT, GRID = S.GRID, PALE = '#eff6f2';
  var DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], TITLE = 'Kitchen cleaning schedule', HOW = 'How each job is cleaned', OWN = 6;
  var TWO = 'Two-stage clean';
  var GROUPS = [['use', 'After every use', 'After use'], ['day', 'Every day', 'Daily'], ['week', 'Every week', 'Weekly'], ['month', 'Every month', 'Monthly']];
  /* [job, on to begin with, what to do in a few words, precautions, method] */
  var JOBS = {
    use: [
      ['Work surfaces & prep tables', 1, 'Two-stage clean', 'Gloves.', TWO + '. Always after raw food and before ready-to-eat food.'],
      ['Chopping boards & knives', 1, 'Dishwasher, or two-stage clean', 'Never leave knives in the sink.', 'Dishwasher, or two-stage clean. Replace boards with deep cuts.'],
      ['Probe thermometer', 1, 'Wash, then a probe wipe', '', 'Clean off the food, then use a disinfectant probe wipe, before and after each use.'],
      ['Slicer', 0, 'Unplug, take apart, two-stage', 'Switch off and unplug first. Trained staff only.', 'Take it apart as the maker says. ' + TWO + ' on every part that touches food.'],
      ['Mixer & food processor', 0, 'Unplug, two-stage clean', 'Switch off and unplug first.', 'Wash the bowl and blades, then disinfect. Wipe the body and the guard.'],
      ['Can opener', 0, 'Dishwasher, or two-stage clean', '', 'Wash off all food, then disinfect the blade and the wheel.'],
      ['Vacuum packer', 0, 'Wipe out, then disinfect', 'Switch off first.', TWO + ' on the chamber and seal. Keep separate machines for raw and ready-to-eat food.']
    ],
    day: [
      ['Handles, taps & switches', 1, 'Two-stage clean, let it dry', 'Gloves.', TWO + ' on door and fridge handles, taps, switches, till and phone. Let them dry naturally.'],
      ['Handwash basins', 1, 'Two-stage clean, refill soap', 'Gloves.', TWO + ', taps included. Refill the soap and paper towels.'],
      ['Sinks & draining boards', 1, 'Two-stage clean', 'Gloves.', TWO + ', taps and plughole included, and again between raw and ready-to-eat washing up.'],
      ['Hobs', 1, 'Degreaser, then rinse', 'Off and cool first. Gloves and goggles with degreaser.', 'Lift off the pan supports, degrease, rinse and dry. Wipe up spills in the oven.'],
      ['Fryer', 1, 'Degrease outside, cover oil', 'Off and cool first. Trained staff only.', 'Degrease the outside and the floor around it. Filter the oil when it is cool, then cover it.'],
      ['Grill & griddle', 0, 'Scrape, degrease, empty tray', 'Off and cool first. Gloves and goggles with degreaser.', 'Scrape the plate, degrease and rinse it, empty and wash the fat tray.'],
      ['Combi oven', 0, 'Run the cleaning cycle', 'Gloves and goggles with the cleaner.', 'Run the cleaning cycle as the maker says. Wipe the door seal and the glass.'],
      ['Pizza oven', 0, 'Brush out, wipe outside', 'Heatproof gloves.', 'Brush out flour and ash, then clean the outside and the shelf in front.'],
      ['Microwave', 1, 'Two-stage clean inside', 'Switch off first.', TWO + ' inside, with the roof and the door seal. Wash the plate.'],
      ['Fridge handles & seals', 1, 'Two-stage clean', '', TWO + ' on the handles and door seals. Wipe up spills inside.'],
      ['Display fridge', 0, 'Two-stage clean inside', 'Keep the food cold and covered meanwhile.', TWO + ' on the shelves, glass and tongs.'],
      ['Coffee machine', 0, 'Backflush, wipe steam wands', 'Hot water and steam.', 'Backflush with the maker’s cleaner, soak the filter baskets, clean the wands and the drip tray.'],
      ['Ice cream machine', 0, 'As the maker says', 'Switch off first.', 'Empty it, take it apart, then clean and disinfect as the maker says.'],
      ['Tables & chairs', 0, 'Two-stage clean', '', TWO + ' on tables, trays and high chairs. Wipe the chairs and menus.'],
      ['Toilets', 0, 'Toilet cleaner, own cloths', 'Gloves, cloths and mop used only for toilets.', 'Clean the bowl, seat, basin, taps and handles, then the floor. Refill soap, paper and towels.'],
      ['Cloths & mops', 1, 'Hot wash, or throw away', '', 'Throw away disposable cloths. Wash and dry the others on a hot cycle. Rinse mops, hang them up.'],
      ['Floors', 1, 'Sweep, then mop', 'Wet floor sign.', 'Sweep, then mop with detergent, under equipment too. Do not splash food or work surfaces.'],
      ['Bins', 1, 'Empty, wash, disinfect lid', 'Gloves.', 'Empty, wash the lid and the inside, disinfect, let it dry, put in a new bag.']
    ],
    week: [
      ['Fridge shelves & walls', 1, 'Empty, two-stage clean', 'Keep the food cold and covered meanwhile.', 'Move the food to another fridge. ' + TWO + ' on shelves, walls and drawers.'],
      ['Walk-in cold room', 0, 'Shelves, walls, floor', 'Wet floor sign.', 'Move the food off each shelf in turn. ' + TWO + ' on shelves, then walls and floor.'],
      ['Ovens, inside', 1, 'Oven cleaner, then rinse', 'Off and cool first. Gloves and goggles.', 'Take out the racks, use oven cleaner as the label says, rinse well and wipe dry.'],
      ['Extractor hood & filters', 1, 'Degreaser or dishwasher', 'Cookers off and cool. Gloves and goggles.', 'Take the filters out and degrease or dishwash them. Degrease the hood. Refit when dry.'],
      ['Fryer, emptied', 0, 'Drain, boil out, dry', 'Let the oil cool first. Trained staff only.', 'Drain the cool oil, clean out as the maker says, rinse and dry fully before refilling.'],
      ['Walls & splashbacks', 1, 'Detergent, then rinse', 'Gloves.', 'Wash, rinse and dry. Disinfect the splashback behind food prep.'],
      ['Dry store shelves', 1, 'Detergent, look for pests', '', 'Empty, wash and dry the shelves. Look for signs of pests and out-of-date stock.'],
      ['Dishwasher', 1, 'Filters, arms, descale', 'Switch off and let it cool. Gloves with descaler.', 'Clean the filters and spray arms, wipe the door seal, descale when needed.'],
      ['Drains & gullies', 0, 'Clear, then drain cleaner', 'Gloves and goggles.', 'Lift the grate, clear the trap, use drain cleaner as the label says.']
    ],
    month: [
      ['Freezers, defrosted', 1, 'Move food, defrost, wash', 'Switch off first.', 'Move the food to another freezer. Defrost, two-stage clean and dry before the food goes back.'],
      ['Behind & under equipment', 1, 'Pull out, degrease', 'Power and gas off first. Two people for anything heavy.', 'Pull the equipment out. Degrease the floor, wall and sides, look for pests.'],
      ['Ice machine', 0, 'As the maker says', 'Switch off first.', 'Empty it, clean and disinfect as the maker says. Throw away the first batch of ice.'],
      ['Lights, vents & fly screens', 0, 'Detergent, then dry', 'Power off. Steady step.', 'Cover the food and surfaces below, wash or vacuum, let it dry.'],
      ['Ceiling & high shelves', 0, 'Detergent, then rinse', 'Steady step.', 'Cover the food and surfaces below, wash, rinse and dry.']
    ]
  };

  /* Lines of at most max points, broken at spaces. */
  function lines(s, size, weight, max) {
    var out = [], at = '';
    s.split(' ').forEach(function (w) {
      var next = at ? at + ' ' + w : w;
      if (at && S.width(next, size, weight) > max) { out.push(at); at = w; } else at = next;
    });
    return at ? out.concat(at) : out;
  }
  /* What is ticked, in the order of the page: [group index, job, what to do, precautions, method] */
  function chosen(c) {
    var out = [];
    GROUPS.forEach(function (g, i) {
      var on = c.on ? c.on[g[0]] || [] : JOBS[g[0]].filter(function (j) { return j[1]; }).map(function (j) { return j[0]; });
      JOBS[g[0]].forEach(function (j) { if (on.indexOf(j[0]) >= 0) out.push([i, j[0], j[2], j[3], j[4]]); });
      ((c.own || {})[g[0]] || []).slice(0, OWN).forEach(function (n) { n = S.clean(n, 60); if (n) out.push([i, n, '', '', '']); });
    });
    return out;
  }
  function band(p, y, h, g) {
    p.rect(X, y, R - X, h, PALE);
    p.text(X + 5.7, y + h / 2 + 3.1, GROUPS[g][1], 8.5, 700, HEAD);
  }
  function row(p, y, first) { if (!first) p.line(X, y, R, y, GRID); }

  /* The week: a box to initial for every job and day */
  function week(c, jobs, index, count) {
    var p = new S.Page(), y = TOP + 11.2 * MM, hh = 23, bh = 16, i;
    S.head(p, TITLE, 'Initial each box when the job is done, at the time it is done. Leave it blank if the job is not due that day.');
    S.two(p, y, 'Week starting', '', 'Business', c.business);
    y += 8.6 * MM;
    S.two(p, y, 'Detergent', c.detergent, 'Sanitiser, contact time', c.sanitiser);
    y += 4.2 * MM;
    var bands = jobs.filter(function (j, k) { return !k || jobs[k - 1][0] !== j[0]; }).length;
    var left = H - y - hh - bands * bh - 146, rh = Math.min(left / Math.max(jobs.length, 1), 26), more = Math.floor((left - rh * jobs.length) / 24.4);
    var a = (R - X) * 0.295, b = (R - X) * 0.285, d = (R - X - a - b) / 7, at = y + hh;
    p.rect(X, y, R - X, hh, TINT);
    p.text(X + 5.7, y + 14.7, 'Job', 9, 700, HEAD);
    p.text(X + a + 5.7, y + 14.7, 'How', 9, 700, HEAD);
    var grid = [], from = at;
    jobs.forEach(function (j, k) {
      if (!k || jobs[k - 1][0] !== j[0]) {
        if (k) grid.push([from, at]);
        band(p, at, bh, j[0]); at += bh; from = at;
        p.line(X, at - bh, R, at - bh, GRID); p.line(X, at, R, at, GRID);
      } else row(p, at);
      p.fitted(X + 5.7, at + rh / 2 + 3.2, j[1], 9, 600, INK, 'l', a - 9);
      p.fitted(X + a + 5.7, at + rh / 2 + 3, j[2], 8.5, 400, SOFT, 'l', b - 9);
      at += rh;
    });
    grid.push([from, at]);
    for (i = 0; i < 7; i++) {
      p.line(X + a + b + d * i, y, X + a + b + d * i, y + hh, GRID);
      grid.forEach(function (g) { p.line(X + a + b + d * i, g[0], X + a + b + d * i, g[1], GRID); });
      p.text(X + a + b + d * (i + 0.5), y + 14.7, DAYS[i], 8.5, 700, HEAD, 'c');
    }
    p.line(X, y + hh, R, y + hh, DEEP, 1);
    S.box(p, X, y, R, at);
    p.text(X, at + 19, 'Problems found and what you did', 9, 600, INK);
    for (i = 1; i <= 2 + more; i++) p.line(X, at + 22 + 24.4 * i, R, at + 22 + 24.4 * i, '#8e9c95');
    S.two(p, H - 8 * MM - 24, 'Checked by (manager)', '', 'Date', '');
    S.foot(p, 'Free kitchen cleaning schedule', index, count);
    return p;
  }

  /* How each job is done: the columns of the SFBB cleaning schedule */
  var COLS = [0.21, 0.113, 0.237, 0.44], SIZE = 8.5, LEAD = 10.4, PAD = 5.6;
  function cells(j) {
    return [[j[1], 600], [GROUPS[j[0]][2], 400], [j[3], 400], [j[4], 400]].map(function (t, k) { return lines(t[0], SIZE, t[1], (R - X) * COLS[k] - 10); });
  }
  function how(list, index, count) {
    var p = new S.Page(), y = TOP + 5.6 * MM, hh = 23, x = X, k;
    S.head(p, HOW, 'Keep it with your food safety folder, and use it to show new staff.');
    var steps = ['Remove food and dirt you can see.', 'Wash with hot soapy water, mixed as the label says.', 'Rinse with clean water.',
      'Put on disinfectant or sanitiser. Leave it for the contact time.', 'Rinse with clean water.', 'Leave to dry, or use a clean disposable cloth.'];
    p.rect(X, y, R - X, 62, PALE);
    p.text(X + 9, y + 16, TWO, 10, 700, HEAD);
    steps.forEach(function (s, i) {
      var sx = X + 9 + (i > 2 ? (R - X) * 0.49 : 0), sy = y + 30 + 11.6 * (i % 3);
      p.text(sx, sy, i + 1 + '.', 8.5, 600, INK);
      p.text(sx + 11, sy, s, 8.5, 400, INK);
    });
    y += 62 + 4.2 * MM;
    var top = y, at = y + hh;
    p.rect(X, y, R - X, hh, TINT);
    ['Item', 'How often', 'Precautions', 'Method of cleaning'].forEach(function (t, i) { p.text(x + 5.7, y + 14.7, t, 9, 700, HEAD); x += (R - X) * COLS[i]; });
    list.forEach(function (r, n) {
      row(p, at, !n);
      x = X;
      for (k = 0; k < 4; k++) {
        var t = r.cells[k], ty = at + (r.h - t.length * LEAD) / 2 + 8;
        for (var m = 0; m < t.length; m++) p.text(x + 5.7, ty + LEAD * m, t[m], SIZE, k ? 400 : 600, k ? SOFT : INK);
        x += (R - X) * COLS[k];
      }
      at += r.h;
    });
    for (k = 0, x = X; k < 3; k++) { x += (R - X) * COLS[k]; p.line(x, top, x, at, GRID); }
    p.line(X, y + hh, R, y + hh, DEEP, 1);
    S.box(p, X, top, R, at);
    S.foot(p, 'Free kitchen cleaning schedule', index, count);
    return p;
  }

  /* In equal parts, so a long list does not leave a page with two lines on it */
  function parts(list, size, room) {
    var all = 0, out = [[]], used = 0;
    list.forEach(function (x) { all += size(x); });
    var n = Math.max(1, Math.ceil(all / room)), each = all / n;
    list.forEach(function (x) {
      var h = size(x), last = out[out.length - 1];
      if (last.length && (used + h > room || out.length < n && used + h / 2 > each)) { out.push(last = []); used = 0; }
      last.push(x); used += h;
    });
    return out;
  }
  function pages(c) {
    var jobs = chosen(c), k = { business: S.clean(c.business, 60), detergent: S.clean(c.detergent, 60), sanitiser: S.clean(c.sanitiser, 60) };
    var a = parts(jobs, function () { return 1; }, 26);
    var rows = jobs.map(function (j) { var t = cells(j); return { cells: t, h: Math.max.apply(null, t.map(function (l) { return l.length; })) * LEAD + PAD }; });
    var b = jobs.length ? parts(rows, function (r) { return r.h; }, H - (TOP + 5.6 * MM + 62 + 4.2 * MM + 23) - 12 * MM) : [];
    var n = a.length + b.length;
    return a.map(function (l, i) { return week(k, l, i, n); }).concat(b.map(function (l, i) { return how(l, a.length + i, n); }));
  }

  var api = { pages: pages, svg: S.svg, pdf: function (list, fonts) { return S.pdf(list, fonts, TITLE); }, groups: GROUPS, jobs: JOBS, weeks: function (c) { return parts(chosen(c), function () { return 1; }, 26).length; } };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }

  /* ---------------------------------------------------------------- the page */
  var box = document.getElementById('cs');
  if (!box) return;
  var view = box.querySelector('.cs-view'), said = box.querySelector('.cs-pages');

  function state() {
    var c = { on: {}, own: {}, business: box.querySelector('#cs-business').value, detergent: box.querySelector('#cs-detergent').value, sanitiser: box.querySelector('#cs-sanitiser').value };
    GROUPS.forEach(function (g) {
      var set = box.querySelectorAll('[data-group="' + g[0] + '"] input[type="checkbox"]:checked');
      c.on[g[0]] = []; c.own[g[0]] = [];
      [].forEach.call(set, function (i) { c[i.hasAttribute('data-own') ? 'own' : 'on'][g[0]].push(i.value); });
    });
    return c;
  }
  function draw() {
    var c = state(), p = pages(c), w = api.weeks(c), side = box.querySelector('input[name="cs-side"]:checked').value;
    var how = side === 'how' && p.length > w;
    view.innerHTML = (how ? p.slice(w) : p.slice(0, w)).map(function (q) { return S.svg(q, how ? 'How each job in your kitchen is cleaned' : 'Weekly cleaning schedule for your kitchen'); }).join('');
    said.textContent = p.length > 2 ? 'This makes ' + p.length + ' pages.' : '';
  }
  function changed() { S.load(); draw(); }
  box.addEventListener('change', function (e) { if (/^(checkbox|radio)$/.test(e.target.type)) changed(); });
  ['#cs-business', '#cs-detergent', '#cs-sanitiser'].forEach(function (s) { box.querySelector(s).addEventListener('input', changed); });

  /* "Add your own": the button turns into a field, the name becomes one more ticked job */
  box.addEventListener('click', function (e) {
    var b = e.target.closest('.cs-add');
    if (!b) return;
    var f = document.createElement('input');
    f.type = 'text'; f.className = 'cs-new'; f.maxLength = 60; f.placeholder = 'Name the job'; f.setAttribute('aria-label', 'Name the job');
    b.hidden = true; b.parentNode.insertBefore(f, b); f.focus();
    var done = false;
    function end(again) {
      if (done) return;
      done = true;
      var v = S.clean(f.value, 60), group = b.closest('[data-group]');
      f.remove();
      if (v) {
        var l = document.createElement('label'), i = document.createElement('input'), s = document.createElement('span');
        i.type = 'checkbox'; i.checked = true; i.value = v; i.setAttribute('data-own', '');
        s.textContent = v; l.className = 'cs-chip'; l.appendChild(i); l.appendChild(s);
        b.parentNode.insertBefore(l, b); changed();
      }
      b.hidden = group.querySelectorAll('[data-own]').length >= OWN;
      if (again && !b.hidden) b.focus();
    }
    f.addEventListener('keydown', function (k) {
      if (k.key === 'Enter') { k.preventDefault(); end(true); }
      if (k.key === 'Escape') { f.value = ''; end(true); }
    });
    f.addEventListener('blur', function () { end(false); });
  });
  draw();

  root.brCleaningSheet = {
    download: function () {
      var c = state(), p = pages(c), own = 0, on = 0;
      GROUPS.forEach(function (g) { on += c.on[g[0]].length; own += c.own[g[0]].length; });
      if (typeof gtag === 'function') gtag('event', 'cleaning_sheet_make', { jobs: on, own: own, pages: p.length });
      return S.save(p, TITLE, 'kitchen-cleaning-schedule.pdf');
    }
  };
  /* The "PDF" button next to Excel and Word gives the visitor's own sheet here, also after more changes. */
  box.querySelector('[data-gate]').addEventListener('click', function (e) {
    var a = e.target.closest('.g-file');
    if (a && /\.pdf$/.test(a.getAttribute('href'))) { e.preventDefault(); root.brCleaningSheet.download(); }
  });
})(typeof window !== 'undefined' ? window : this);
