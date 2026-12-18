(function () {
  // R comes from the builder (build_owner_pages.py, NV): the Food Law Code of Practice scores, bands and frequencies,
  // the same numbers the page text is built from.
  var R = __RULES__;
  var $ = function (id) { return document.getElementById(id); };
  var form = $('nv-find'), q = $('nv-q'), go = $('nv-go'), note = $('nv-note'), hits = $('nv-hits'), ans = $('nv-answer');
  var NOTE0 = note.textContent, found = [], cur = null;
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var DAY = 864e5;
  function track(n, p) { if (window.gtag) gtag('event', n, p || {}); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function mY(d) { return MONTHS[d.getMonth()] + ' ' + d.getFullYear(); }
  function sY(d) { return MONTHS[d.getMonth()].slice(0, 3) + ' ' + d.getFullYear(); }
  function dMY(d) { return d.getDate() + ' ' + MONTHS[d.getMonth()] + ' ' + d.getFullYear(); }
  function addM(d, m) { var x = new Date(d.getFullYear(), d.getMonth(), 1); x.setMonth(x.getMonth() + m); var end = new Date(x.getFullYear(), x.getMonth() + 1, 0).getDate(); x.setDate(Math.min(d.getDate(), end)); return x; }
  function gap(n) { return n === 12 ? '1 year' : n % 12 === 0 ? (n / 12) + ' years' : n + ' months'; }
  function say(msg, warn) { note.textContent = msg; if (warn) note.setAttribute('data-tone', 'warn'); else note.removeAttribute('data-tone'); }
  function nation(e) {
    if (e.SchemeType === 'FHIS') return 'scotland';
    var c = parseInt(e.LocalAuthorityCode, 10);
    if (R.wales.indexOf(c) >= 0 || /cy-gb/.test(e.RatingKey || '')) return 'wales';
    if (R.ni.indexOf(c) >= 0) return 'ni';
    return 'england';
  }
  function colour(v) { return { '5': 'var(--r5)', '4': 'var(--r4)', '3': 'var(--r3)', '2': 'var(--r2)', '1': 'var(--r1)', '0': 'var(--r0)' }[v] || '#8a9099'; }
  function tile(e) {
    var v = String(e.RatingValue || '');
    if (/^[0-5]$/.test(v)) return '<span class="rt" style="--c:' + colour(v) + '">' + v + '</span>';
    var w = /Awaiting/i.test(v) ? 'New' : /Exempt/i.test(v) ? 'Exempt' : /Pass/i.test(v) ? 'Pass' : /Improvement/i.test(v) ? 'Improve' : '';
    return '<span class="rt word">' + esc(w) + '</span>';
  }

  // ------------------------------------------------------------------ search
  function search(text) {
    text = text.trim(); if (text.length < 2) { q.focus(); return; }
    var parts = text.split(','), name = parts[0].trim(), where = parts.slice(1).join(',').trim();
    var isPost = !where && /\d/.test(name) && name.replace(/\s/g, '').length <= 8;
    var qs = isPost ? 'address=' + encodeURIComponent(name) : 'name=' + encodeURIComponent(name) + (where ? '&address=' + encodeURIComponent(where) : '');
    go.disabled = true; go.textContent = 'Finding…'; say('Looking up the FSA register…'); ans.hidden = true; hits.hidden = true;
    track('next_inspection_search', { by: isPost ? 'postcode' : (where ? 'name_place' : 'name') });
    fetch('https://api.ratings.food.gov.uk/Establishments?' + qs + '&pageSize=25', { headers: { 'x-api-version': '2', 'Accept': 'application/json' } })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) {
        found = (data.establishments || []).slice(0, 25);
        go.disabled = false; go.textContent = 'Find';
        if (!found.length) { say(isPost ? 'No food businesses at that postcode. Check it, or search by name.' : 'Nothing found under that name. Try the name on your sticker, or add the town after a comma: Rosie\'s Cafe, Leeds.', true); return; }
        if (found.length === 1) { say(NOTE0); show(found[0]); return; }
        say(found.length === 25 ? 'Showing the first 25. Add the town after a comma to narrow it down.' : found.length + ' businesses found. Pick yours.');
        hits.innerHTML = found.map(function (e, i) {
          var addr = [e.AddressLine1, e.AddressLine2, e.AddressLine3, e.PostCode].filter(function (s) { return s && s !== e.BusinessName; }).join(', ');
          var d = e.RatingDate ? new Date(e.RatingDate) : null;
          return '<button type="button" class="hit" data-i="' + i + '">' + tile(e) + '<div><b>' + esc(e.BusinessName) + '</b><span>' + esc(addr) + '</span></div>' +
                 '<time>' + (d && !isNaN(d) && d.getFullYear() > 1990 ? 'Inspected ' + sY(d) : '') + '</time></button>';
        }).join('');
        hits.hidden = false;
      })
      .catch(function () { go.disabled = false; go.textContent = 'Find'; say('The FSA register did not answer. Try again in a moment.', true); });
  }
  form.addEventListener('submit', function (ev) { ev.preventDefault(); search(q.value); });
  hits.addEventListener('click', function (ev) {
    var b = ev.target.closest('.hit'); if (!b) return;
    hits.hidden = true; say(NOTE0); show(found[+b.getAttribute('data-i')]);
  });

  // ------------------------------------------------------------------ the estimate
  function profileFor(e) {
    var p = R.byType[e.BusinessType] || R.byType._other;
    return { food: p.food, special: false, vulnerable: !!p.vulnerable };
  }
  function estimate(e, p) {
    var v = String(e.RatingValue || ''), d = e.RatingDate ? new Date(e.RatingDate) : null, n = nation(e);
    if (n === 'scotland') return { kind: 'scotland', date: d && !isNaN(d) && d.getFullYear() > 1990 ? d : null };
    if (/Awaiting/i.test(v)) return { kind: 'new' };
    if (/Exempt/i.test(v)) return { kind: 'exempt' };
    if (!d || isNaN(d) || d.getFullYear() < 1990) return { kind: 'nodate' };
    if (e.NewRatingPending) return { kind: 'pending', date: d };
    var s = e.scores || {}, has = [s.Hygiene, s.Structural, s.ConfidenceInManagement].every(function (x) { return typeof x === 'number'; });
    if (!has) return { kind: 'noscores', date: d };
    var hazard = R.food[p.food] + (p.special ? R.processing : 0) + R.consumers + (p.vulnerable ? R.vulnerable : 0);
    var total = hazard + s.Hygiene + s.Structural + s.ConfidenceInManagement;
    var bands = n === 'wales' ? R.bands.wales : R.bands.uk, cat = bands[bands.length - 1];
    for (var i = 0; i < bands.length; i++) if (total >= bands[i].min) { cat = bands[i]; break; }
    var due = addM(d, cat.months), now = new Date();
    return { kind: 'ok', nation: n, date: d, scores: s, hazard: hazard, total: total, cat: cat, due: due,
             state: now < due ? 'ahead' : now - due <= R.graceDays * DAY ? 'due' : 'late' };
  }

  function leaf(big, small, late) {
    return '<div class="leaf' + (late ? ' late' : '') + '" aria-hidden="true"><div class="bar"></div><div class="m">' + big + '</div><div class="y">' + small + '</div></div>';
  }

  function fit(p) {
    var food = R.foodChoices.filter(function (c) { return c.k === p.food; })[0].label;
    var extra = [p.special ? R.labels.special : '', p.vulnerable ? R.labels.vulnerable : ''].filter(Boolean)
      .map(function (t) { return t.charAt(0).toLowerCase() + t.slice(1); });
    var line = '<p class="a-fit">Worked out for: ' + esc(food) + (extra.length ? ', ' + esc(extra.join(', ')) : '') + '. ' +
      '<button type="button" class="chg" data-open aria-expanded="' + !!cur.open + '">' + (cur.open ? 'Done' : 'Change') + '</button></p>';
    if (!cur.open) return line;
    var seg = R.foodChoices.map(function (c) {
      return '<button type="button" role="radio" aria-checked="' + (p.food === c.k) + '" data-food="' + c.k + '">' + esc(c.label) + '</button>';
    }).join('');
    var tg = function (k, label) { return '<button type="button" class="tog" role="switch" aria-checked="' + !!p[k] + '" data-tog="' + k + '">' + esc(label) + '</button>'; };
    return line + '<div class="a-opts"><div class="seg" role="radiogroup" aria-label="What you serve">' + seg + '</div>' +
      '<div class="seg">' + tg('special', R.labels.special) + tg('vulnerable', R.labels.vulnerable) + '</div></div>';
  }

  function render(first) {
    var e = cur.e, p = cur.p, x = estimate(e, p);
    var top = '<div class="a-top">' + tile(e) + '<div><b>' + esc(e.BusinessName) + '</b><span>' + esc([e.PostCode, e.LocalAuthorityName].filter(Boolean).join(', ')) + '</span></div>' +
      '<button type="button" class="a-again" data-again>Check another</button></div>';
    var body, facts = '', more = '', act = '';
    var cta = '<a class="btn" href="https://app.blueroll.app/onboarding" data-cta="nextvisit-answer">Get inspection-ready with Blueroll</a>';
    document.querySelectorAll('#nv-cats .cat').forEach(function (c) { c.classList.remove('on'); });
    if (x.kind === 'ok') {
      var head, sub, late = x.state === 'late';
      if (x.state === 'ahead') {
        var m = Math.round((x.due - new Date()) / (DAY * 30.44));
        head = m <= 1 ? 'Within a month' : 'In about ' + (m >= 24 && m % 12 === 0 ? (m / 12) + ' years' : m + ' months');
        sub = '';
      } else if (x.state === 'due') {
        head = 'Due now'; sub = 'Councils have 28 days after the due date.';
      } else {
        head = 'Overdue'; sub = R.backlog[x.nation];
      }
      var s = x.scores;
      body = '<div class="a-body">' + leaf(MONTHS[x.due.getMonth()].slice(0, 3), x.due.getFullYear(), late) +
        '<div><p class="a-lab">' + 'Your next food hygiene inspection' + '</p><p class="a-when' + (late ? ' late' : '') + '">' + head + '</p>' + (sub ? '<p class="a-sub">' + sub + '</p>' : '') + '</div></div>';
      facts = '<div class="a-facts"><div><b>' + sY(x.date) + '</b>Last inspected</div><div><b>' + s.Hygiene + ', ' + s.Structural + ', ' + s.ConfidenceInManagement + '</b>Scores on your letter</div>' +
        '<div><b>Category ' + x.cat.c + '</b>' + x.total + ' points, ' + (x.cat.months === 12 ? 'every year' : 'every ' + gap(x.cat.months)) + '</div></div>';
      more = fit(p);
      act = x.state === 'ahead' ? '<button type="button" class="btn" data-ics>Add a reminder to my calendar</button>' : cta;
      var el = document.querySelector('#nv-cats .cat[data-c="' + x.cat.c + '"]'); if (el) el.classList.add('on');
    } else {
      var T = R.text[x.kind];
      body = '<div class="a-body' + (x.kind === 'new' ? '' : ' solo') + '">' + (x.kind === 'new' ? leaf('28', 'days', false) : '') +
        '<div><p class="a-lab">Your next food hygiene inspection</p><p class="a-when">' + T.head + '</p><p class="a-sub">' + T.sub.replace('{date}', x.date ? dMY(x.date) : '') + '</p></div></div>';
      if (x.kind !== 'scotland') act = cta;
    }
    ans.innerHTML = top + body + facts + more + (act ? '<div class="a-act">' + act + '</div>' : '<div class="a-end"></div>');
    ans.hidden = false; cur.x = x;
    if (first) {
      track('next_inspection_result', { kind: x.kind, state: x.state || '', category: x.cat ? x.cat.c : '', nation: x.nation || '', business_type: e.BusinessType || '' });
      ans.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
    }
  }
  function show(e) { cur = { e: e, p: profileFor(e), open: false }; render(true); }

  // ------------------------------------------------------------------ actions
  function ics(x, e) {
    var remind = addM(x.due, -1); if (remind < new Date()) remind = new Date(Date.now() + DAY);
    var f = function (d) { return d.getFullYear() + String(d.getMonth() + 1).padStart(2, '0') + String(d.getDate()).padStart(2, '0'); };
    var body = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Blueroll//Next inspection//EN', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT',
      'UID:nextvisit-' + (e.FHRSID || 0) + '-' + f(x.due) + '@blueroll.app', 'DTSTAMP:' + new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, ''),
      'DTSTART;VALUE=DATE:' + f(remind), 'DTEND;VALUE=DATE:' + f(new Date(remind.getTime() + DAY)),
      'SUMMARY:Food hygiene inspection due by ' + mY(x.due),
      'DESCRIPTION:' + ('Estimate for ' + e.BusinessName + ' from blueroll.app (category ' + x.cat.c + '). Check your records, allergen information and cleaning sign-off: https://blueroll.app/eho-inspection-checklist.html').replace(/\\/g, '\\\\').replace(/[,;]/g, function (c) { return '\\' + c; }),
      'BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:Food hygiene inspection due by ' + mY(x.due), 'TRIGGER:PT9H', 'END:VALARM',
      'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([body], { type: 'text/calendar' })); a.download = 'food-hygiene-inspection.ics';
    document.body.appendChild(a); a.click(); a.remove();
    track('next_inspection_calendar', { category: x.cat.c });
  }
  ans.addEventListener('click', function (ev) {
    var t = ev.target.closest('button,a'); if (!t || !cur) return;
    if (t.hasAttribute('data-open')) { cur.open = !cur.open; render(false); if (cur.open) track('next_inspection_refine', { open: true }); }
    else if (t.hasAttribute('data-food')) { cur.p.food = t.getAttribute('data-food'); render(false); track('next_inspection_refine', { food: cur.p.food }); }
    else if (t.hasAttribute('data-tog')) { var k = t.getAttribute('data-tog'); cur.p[k] = !cur.p[k]; render(false); track('next_inspection_refine', { toggle: k, on: cur.p[k] }); }
    else if (t.hasAttribute('data-ics')) ics(cur.x, cur.e);
    else if (t.hasAttribute('data-again')) { ans.hidden = true; say(NOTE0); q.select(); q.focus(); window.scrollTo({ top: 0, behavior: 'smooth' }); }
    else if (t.hasAttribute('data-cta')) track('trial_start_click', { placement: t.getAttribute('data-cta') });
  });
  document.querySelectorAll('main > section [data-cta]').forEach(function (a) { a.addEventListener('click', function () { track('trial_start_click', { placement: a.getAttribute('data-cta') }); }); });
})();
