// Mobile menu: each section folds open on tap; Pricing, FAQ and Sign in stay plain links.
document.querySelectorAll('#mobile-menu .mm-group').forEach(function (g) {
  var label = g.querySelector('.mm-label');
  if (!label) { g.classList.add('mm-plain'); return; }
  var wrap = document.createElement('div'); wrap.className = 'mm-items'; var inner = document.createElement('div'); wrap.appendChild(inner);
  [].slice.call(g.children).forEach(function (c) { if (c !== label) inner.appendChild(c); });
  g.appendChild(wrap);
  label.setAttribute('role', 'button'); label.setAttribute('tabindex', '0'); label.setAttribute('aria-expanded', 'false');
  function t() { var o = g.classList.toggle('mm-open'); label.setAttribute('aria-expanded', o ? 'true' : 'false'); }
  label.addEventListener('click', t); label.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); t(); } });
});

// Menu previews (Maria, 29.11.2026): each item in a panel has its own small live picture of what it does, with names
// from the demo kitchen. Hovering or focusing an item swaps the picture; it replays while the panel stays open.
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var CK = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2.6 6.3l2.2 2.2 4.6-4.9"/></svg>';
  function tk(d, c) { return '<b class="t' + (c ? ' ' + c : '') + '" style="--d:' + d + 's">' + CK + '</b>'; }
  function a(d, inner, c, st) { return '<span class="a' + (c ? ' ' + c : '') + '" style="--d:' + d + 's' + (st ? ';' + st : '') + '">' + inner + '</span>'; }
  function row(d, name, val, tick, extra) {
    return a(d, '<span class="n">' + name + '</span>' + (val ? '<span class="v">' + val + '</span>' : '') + (extra || '') + (tick ? tk(d + .25) : ''), 'r');
  }
  function ring(d, label) {
    return '<span class="ring"><svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="15" class="bg"/><circle cx="18" cy="18" r="15" class="fg" pathLength="100" style="--d:' + d + 's"/></svg>' + a(d + 1.3, label, 'rl') + '</span>';
  }
  function bar(d, w, name, count, dot) {
    return a(d, '<i class="dot ' + dot + '"></i><span class="n">' + name + '</span><span class="bar"><i style="--d:' + (d + .2) + 's;--w:' + w + '%"></i></span><span class="v">' + count + '</span>', 'r');
  }
  function pill(d, txt, c) { return '<b class="p ' + c + ' t" style="--d:' + d + 's">' + txt + '</b>'; }
  function ty(d, n, txt) { return '<span class="ty" style="--d:' + d + 's;--n:' + n + '">' + txt + '</span>'; }

  // a number that climbs to its value
  function cnt(d, from, to, unit, c) { return '<b class="cnt' + (c ? ' ' + c : '') + '" style="--d:' + d + 's;--f:' + from + ';--to:' + to + '" data-u="' + (unit || '') + '"></b>'; }
  // an icon from the menu's own set
  var USE = (document.querySelector('#br-site-header .mi use') || document.createElement('i')).getAttribute('href') || '#';
  function ic(k) { return '<svg class="mi" viewBox="0 0 24 24"><use href="' + USE.split('#')[0] + '#' + k + '"></use></svg>'; }

  var S = {
    'who:/independent-restaurant-food-safety.html': [3.6,
      '<span class="sh full"><span class="hd"><span><b class="h">Your day</b><span class="mut">One kitchen</span></span>' + ring(.3, '4/4') + '</span>' +
      '<span class="day"><i class="rail"><i></i></i>' + [['08:00', 'Opening checks', ''], ['11:30', 'Fridge round', '3.2°C'], ['13:00', 'Hot holding', '68°C'], ['22:30', 'Closing checks', '']].map(function (r, k) {
        return a(.3 + k * .5, '<em>' + r[0] + '</em>' + tk(.45 + k * .5) + '<span class="n">' + r[1] + '</span><span class="v">' + r[2] + '</span>', 'dr');
      }).join('') + '</span></span>'],
    'who:/multi-site-food-safety.html': [3,
      '<span class="sh full"><span class="hd"><b class="h">Sites</b><span class="mut">Today</span></span>' +
      bar(.2, 100, 'The Mall', '9/9', 'g') + bar(.45, 100, 'Soho', '9/9', 'g') + bar(.7, 80, 'Marylebone', '8/10', 'am') + bar(.95, 100, 'Borough', '9/9', 'g') + bar(1.2, 67, 'Greenwich', '6/9', 'am') + bar(1.45, 100, 'Camden', '9/9', 'g') + '</span>'],
    'who:/franchise-food-safety.html': [3.4,
      '<span class="fr">' + a(.1, '<b class="h">Brand standard</b><b class="p sl">v3</b>', 'sh top') +
      '<svg class="lines" viewBox="0 0 268 100" preserveAspectRatio="none"><path pathLength="100" style="--d:.5s" d="M134 0 C134 50 42 50 42 100"/><path pathLength="100" style="--d:.6s" d="M134 0 L134 100"/><path pathLength="100" style="--d:.7s" d="M134 0 C134 50 226 50 226 100"/></svg>' +
      '<span class="sites">' + ['Leeds', 'York', 'Bath'].map(function (n, k) {
        return a(.2 + k * .1, '<b class="h">' + n + '</b>' + pill(1.4 + k * .3, 'Synced', 'g'), 'sh site');
      }).join('') + '</span></span>'],

    // kinds of kitchen: one thing from the day of each
    'who:/food-safety-app-for-restaurants.html': [3.4,
      '<span class="sh full probe"><span class="hd"><span><b class="h">Roast chicken</b><span class="mut">Core temperature</span></span></span>' +
      '<span class="big">' + cnt(.35, 12, 82, '°C', 'heat') + '</span>' +
      '<span class="gauge"><i class="fill"></i><i class="mark"><em>75°C</em></i></span>' +
      a(2.1, tk(2.2) + '<span class="n">Saved by Sam</span><span class="v">19:40</span>', 'r done') + '</span>'],
    'who:/food-safety-app-for-cafes.html': [3.2,
      '<span class="prn"><span class="slot"><i></i></span><span class="feed"><span class="lb"><b class="h">Ham &amp; cheddar sandwich</b>' +
      '<span class="ing">Malted bread (<b>wheat</b>, <b>barley</b>), cheddar (<b>milk</b>), ham, mayonnaise (<b>egg</b>, <b>mustard</b>)</span>' +
      '<span class="use"><em>Use by</em><b>14 March</b></span><span class="use"><em>Keep chilled</em><b>Below 5°C</b></span></span></span></span>'],
    'who:/food-safety-app-for-pubs.html': [3.2,
      '<span class="sh full"><span class="hd"><span><b class="h">Sunday carvery</b><span class="mut">Hot holding, 13:00</span></span></span>' +
      '<span class="cols"><i class="lim"><em>63°C</em></i>' + [['Beef', 68], ['Gravy', 76], ['Potatoes', 71], ['Cauli', 70], ['Carrots', 69]].map(function (c, k) {
        return '<span class="col"><span class="cb" style="--h:' + (c[1] - 40) * 2.2 + '%;--d:' + (.25 + k * .18).toFixed(2) + 's">' + a(.95 + k * .18, c[1] + '°', 'cv') + '</span><em>' + c[0] + '</em></span>';
      }).join('') + '</span></span>'],
    'who:/food-safety-app-for-takeaways.html': [3.4,
      '<span class="bags">' + [['Smash Yard', 'Cheeseburger', ['Wheat', 'Milk', 'Sesame']], ['Katsu Corner', 'Chicken katsu', ['Wheat', 'Eggs', 'Soya']], ['Satay House', 'Satay skewers', ['Peanuts', 'Soya']]].map(function (o, k) {
        return a(.2 + k * .65, '<span class="mut">' + o[0] + '</span><b class="h">' + o[1] + '</b><span class="chips">' + o[2].map(function (x, i) { return pill((.5 + k * .65 + i * .12).toFixed(2), x, 'g'); }).join('') + '</span>', 'sh bag');
      }).join('') + '</span>'],
    'who:/food-safety-app-for-caterers.html': [3.6,
      '<span class="trip"><svg class="road" viewBox="0 0 268 232"><path class="rb" d="M62 164 C62 96 206 152 206 84"/><path class="rf" pathLength="100" d="M62 164 C62 96 206 152 206 84"/></svg>' +
      a(.1, '<span class="mut">Leaves the kitchen</span><span class="tv"><b>74°C</b><em>13:45</em></span>', 'sh out') +
      a(2, '<span class="mut">At the venue</span><span class="tv"><b>71°C</b><em>14:50</em></span>' + tk(2.3), 'sh in') +
      '<span class="van">' + ic('food-trucks') + '</span></span>'],
    'who:/food-safety-app-for-hotels.html': [3,
      '<span class="rings">' + [['Breakfast', 8, 8], ['Restaurant', 9, 9], ['Room service', 3, 4], ['Banqueting', 6, 6]].map(function (o, k) {
        return a(.1 + k * .15, '<span class="ring lg' + (o[1] < o[2] ? ' am' : '') + '"><svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="15" class="bg"/><circle cx="18" cy="18" r="15" class="fg" pathLength="100" style="--d:' + (.35 + k * .15).toFixed(2) + 's;--o:' + (100 - 100 * o[1] / o[2]) + '"/></svg><span class="rl">' + o[1] + '/' + o[2] + '</span></span><b class="h">' + o[0] + '</b>', 'sh rg');
      }).join('') + '</span>'],
    'who:/food-safety-app-for-food-trucks.html': [3.2,
      '<span class="wal"><b class="h">Papers for the market</b>' + [['HACCP plan', 'Ready', 'g'], ['Public liability', 'Valid', 'g'], ['Gas safety', '19 days left', 'am'], ['Food hygiene, level 2', 'Valid', 'g']].map(function (o, k) {
        return '<span class="wc" style="--d:' + (.25 + k * .35).toFixed(2) + 's;--k:' + k + '">' + ic(k === 0 ? 'pack' : k === 1 ? 'audit' : k === 2 ? 'incidents' : 'team') + '<b class="h">' + o[0] + '</b>' + pill((.6 + k * .35).toFixed(2), o[1], o[2]) + '</span>';
      }).join('') + '</span>'],
    'who:/food-safety-app-for-bakeries.html': [3.4,
      '<span class="sh full"><span class="hd"><span><b class="h">Walnut loaf</b><span class="mut">Allergens from the recipe</span></span></span><span class="mapp">' +
      '<svg viewBox="0 0 240 160" preserveAspectRatio="none">' + [0, 1, 2, 3].map(function (k) { var y = 20 + k * 40, z = 20 + [1, 0, 3, 2][k] * 40; return '<path pathLength="100" style="--d:' + (.7 + k * .3).toFixed(1) + 's" d="M92 ' + y + ' C130 ' + y + ' 122 ' + z + ' 160 ' + z + '"/>'; }).join('') + '</svg>' +
      '<span class="ml">' + ['Strong flour', 'Butter', 'Walnuts', 'Egg wash'].map(function (n, k) { return a(.2 + k * .1, n, 'mi1'); }).join('') + '</span>' +
      '<span class="mr2">' + [['Milk', 1.45], ['Wheat', 1.15], ['Eggs', 2.05], ['Walnuts', 1.75]].map(function (o) { return pill(o[1], o[0], 'g'); }).join('') + '</span></span></span>'],

    'who:/food-safety-app-for-care-homes.html': [3.4,
      '<span class="hse"><svg class="roof" viewBox="0 0 268 46" preserveAspectRatio="none"><path d="M6 45 L126 4 Q134 1 142 4 L262 45 Z"/></svg><b class="h rt">Fridges, 08:20</b>' +
      [['Second floor', 4, 1.9], ['First floor', 3, 1.25], ['Main kitchen', 2, .6]].map(function (o) {
        return '<span class="fl" style="--d:' + o[2] + 's"><span class="win"><i></i><i></i></span><span class="n">' + o[0] + '</span>' + cnt(o[2], 12, o[1], '°C') + tk(o[2] + .9) + '</span>';
      }).join('') + '</span>'],
    'who:/food-safety-app-for-sushi-bars.html': [3.8,
      '<span class="sh full frz"><span class="hd"><span><b class="h">Mackerel for sashimi</b><span class="mut">Frozen before it is served raw</span></span></span>' +
      '<span class="clk"><svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="50" pathLength="240" transform="rotate(-90 60 60)"/></svg><svg class="fg" viewBox="0 0 120 120"><circle cx="60" cy="60" r="50" pathLength="240" transform="rotate(-90 60 60)"/></svg><span class="tmp">' + cnt(.35, 4, -20, '°C') + '<em>24 hours</em></span></span>' +
      a(2.7, tk(2.85) + '<span class="n">Safe to serve raw</span><span class="v">Ken, 10:05</span>', 'r done') + '</span>'],

    'features:/multi-site-food-safety.html': [2.8,
      '<span class="kpi">' + a(.1, '<i>Checks today</i>' + cnt(.3, 0, 96, '%'), 'k kg') + a(.25, '<i>Sites on track</i>' + cnt(.45, 0, 7, '/8'), 'k ks') +
      a(.4, '<i>Open incidents</i>' + cnt(.6, 9, 2), 'k kr') + a(.55, '<i>Overdue</i>' + cnt(.75, 6, 1), 'k kd') + '</span>'],
    'features:/haccp-checklists.html': [3.4,
      '<span class="sh full"><span class="hd"><span><b class="h">Fridges and freezers</b><span class="mut">Morning round</span></span>' + ring(.3, '4/4') + '</span>' +
      row(.3, 'Walk-in fridge', '3.1°C', 0, pill(.55, 'Pass', 'g')) + row(.65, 'Prep fridge', '4.2°C', 0, pill(.9, 'Pass', 'g')) + row(1, 'Display fridge', '4.8°C', 0, pill(1.25, 'Pass', 'g')) +
      row(1.35, 'Freezer', '−19°C', 0, pill(1.6, 'Pass', 'g')) + a(2, tk(2.2) + '<span class="n">Signed off by Sam</span><span class="v">09:02</span>', 'r done') + '</span>'],
    'features:/whatsapp-checklists.html': [4.6,
      '<span class="wapp">' + a(.2, '<span class="n">Fridge temperatures, due 10:30</span><em>Fill in</em>', 'wm') +
      a(1.1, [['Fridge 1', '3.2°C', 1.5], ['Fridge 2', '4.1°C', 1.95], ['Freezer', '−19°C', 2.4]].map(function (r) { return '<span class="wf"><i>' + r[0] + '</i>' + a(r[2], r[1], 'wv') + '</span>'; }).join('') + '<b class="ws">Submit</b>', 'wform') +
      a(3.2, 'Response sent', 'wm me') + a(3.9, tk(4.1) + '<span class="n">Saved in Blueroll</span><span class="v">Leo, 10:14</span>', 'sh wd') + '</span>'],
    'features:/multilingual-checklists.html': [3.4,
      '<span class="sh full"><span class="hd"><span><b class="h">Opening checks</b><span class="mut">In the words your team uses</span></span></span>' +
      [['开店检查', '中文'], ['Kontrola przed otwarciem', 'Polski'], ['খোলার আগের চেক', 'বাংলা'], ['Control de apertura', 'Español'], ['Açılış kontrolleri', 'Türkçe']].map(function (r, k) { return row(.25 + k * .42, r[0], r[1], 1); }).join('') + '</span>'],
    'features:/allergen-matrix.html': [3.2, (function () {
      var codes = ['GLU', 'MLK', 'EGG', 'FSH', 'SES'];
      var rows = [['Burrata', [0, 1, 0, 0, 0]], ['Fried haddock', [1, 0, 0, 1, 0]], ['Chips', [2, 0, 0, 0, 0]],
        ['Parfait &amp; toast', [1, 1, 1, 0, 0]], ['Salmon on rye', [1, 0, 0, 1, 1]]];
      var h = '<span class="sh full mx"><span class="mr mh"><span class="n"></span>' + codes.map(function (c) { return '<i>' + c + '</i>'; }).join('') + '</span>';
      rows.forEach(function (r, i) {
        h += a(.15 + i * .12, '<span class="n">' + r[0] + '</span>' + r[1].map(function (v, j) {
          var d = (.5 + i * .25 + j * .06).toFixed(2);
          return '<i>' + (v === 1 ? tk(d) : v === 2 ? '<b class="m t" style="--d:' + d + 's">M</b>' : '<s></s>') + '</i>';
        }).join(''), 'mr');
      });
      return h + '</span>';
    })()],
    'features:/ai-recipe-import.html': [3.8,
      '<span class="ri"><span class="paper">' + [88, 62, 74, 58, 80, 66, 72, 50].map(function (w) { return '<i style="width:' + w + '%"></i>'; }).join('') +
      '<span class="vf"><i></i><i></i><i></i><i></i></span><span class="scan"></span></span>' +
      '<span class="sh out"><b class="h">' + ty(.9, 18, 'Leek &amp; potato soup') + '</b>' +
      row(1.5, 'Leeks', '400 g') + row(1.7, 'Potatoes', '600 g') + row(1.9, 'Butter', '30 g') + row(2.1, 'Celery', '1 stick') + row(2.3, 'Cream', '100 ml') +
      '<span class="chips">' + pill(2.8, 'Milk', 'g') + pill(3, 'Celery', 'g') + '</span></span></span>'],
    'features:/compliance-reports.html': [3,
      '<span class="pk"><span class="pg b2"></span><span class="pg b1"></span>' + a(.1, '<span class="hd"><span><b class="h">Inspection pack</b><span class="mut">Last 90 days</span></span><b class="p sl">PDF</b></span>' +
      row(.4, 'Daily checks', '', 1) + row(.7, 'Temperatures', '', 1) + row(1, 'Allergens', '', 1) + row(1.3, 'Training', '', 1), 'sh pg front') +
      '<b class="stamp t" style="--d:2s">Ready for the EHO</b></span>'],
    'features:/team-management.html': [3.2,
      '<span class="sh full"><span class="hd"><b class="h">Team</b><span class="mut">4 people</span></span>' +
      [['SM', 'Sam', 'Chef', 'Level 2', 'g', '#e8f4ed', '#1f7a52'], ['OA', 'Ola', 'Front of house', 'Allergens', 'g', '#eef1fb', '#3e5aa8'],
        ['JR', 'Jordan', 'Manager', 'Level 3', 'g', '#f4eefb', '#7a4fb0'], ['PK', 'Priya', 'Kitchen porter', 'Renew in 14 days', 'am', '#fbf1e1', '#b07d1e']].map(function (p, k) {
        return a(.2 + k * .3, '<i class="av" style="background:' + p[5] + ';color:' + p[6] + '">' + p[0] + '</i><span class="n">' + p[1] + '<em>' + p[2] + '</em></span>' + pill(.6 + k * .3, p[3], p[4]), 'r');
      }).join('') + '</span>'],
    'features:/deliveries.html': [3.6,
      '<span class="sh full"><span class="hd"><span><b class="h">Fresh Direct</b><span class="mut">Delivery 08:42</span></span>' +
      '<span class="truck"><svg viewBox="0 0 24 24"><path d="M3 6h11v9H3zM14 9h4l3 3v3h-7z"/><circle cx="7" cy="17" r="1.8"/><circle cx="17" cy="17" r="1.8"/></svg></span></span>' +
      row(.6, 'Chilled', '3.8°C', 1) + row(1, 'Frozen', '−18°C', 1) + row(1.4, 'Packaging', 'Intact', 1) + row(1.8, 'Use-by dates', 'Good', 1) +
      a(2.4, tk(2.6) + '<span class="n">Accepted by Ola</span><span class="v">08:47</span>', 'r done') + '</span>'],
    'features:/document-management.html': [3,
      '<span class="sh full"><span class="hd"><b class="h">Documents</b></span>' +
      [['Pest control contract', 'Valid', 'g'], ['Gas safety certificate', '12 days left', 'am pulse'], ['Hygiene certificates', '6 valid', 'g'], ['Fire risk assessment', 'Valid', 'g']].map(function (d, k) {
        return a(.2 + k * .3, '<i class="doc"><svg viewBox="0 0 16 16"><path d="M4 1.5h5l3 3v10H4z"/><path d="M9 1.5v3h3"/></svg></i><span class="n">' + d[0] + '</span>' + pill(.6 + k * .3, d[1], d[2]), 'r');
      }).join('') + '</span>'],
    'features:/haccp-pack.html': [3.6,
      '<span class="hp">' + a(.1, '<b>HACCP<br>Pack</b><em>The Mall</em>', 'cover') + '<span class="sh list">' +
      ['Cross-contamination', 'Cleaning', 'Chilling', 'Cooking', 'Management', '4-weekly review'].map(function (n, k) { return row(.3 + k * .3, n, '', 1); }).join('') +
      '</span></span>'],
    'features:/incidents.html': [3.8,
      '<span class="sh full"><span class="hd"><span><b class="h"><i class="dot rd"></i>Customer allergy query</b><span class="mut">Table 12, logged by Ola</span></span></span>' +
      '<span class="track"><span class="ln"><i style="--d:.6s"></i></span>' + ['Logged', 'Assigned', 'Resolved'].map(function (s, k) {
        return '<span class="st">' + tk(.3 + k * .9, 'big') + a(.3 + k * .9, s, 'sl') + '</span>';
      }).join('') + '</span>' + a(1.4, '<span class="n">Assigned to Jordan</span><span class="v">12:20</span>', 'r') + a(2.3, '<span class="n">Dish recipe checked</span><span class="v">13:05</span>', 'r') +
      a(2.7, tk(2.9) + '<span class="n">Closed with a note</span><span class="v">14:10</span>', 'r done') + '</span>'],

    'tools:/free-haccp-template.html': [2.8,
      '<span class="a4"><span class="sheet s3"></span><span class="sheet s2"></span>' + a(.1, '<i class="band"></i><b class="h">HACCP pack</b><i class="ln" style="width:80%"></i><i class="ln" style="width:65%"></i><i class="ln" style="width:72%"></i><i class="ln" style="width:50%"></i><i class="ln" style="width:68%"></i><i class="grid"></i><i class="ln" style="width:58%"></i>', 'sheet') +
      a(1.2, '<svg viewBox="0 0 16 16"><path d="M8 2v8M4.5 7L8 10.5 11.5 7M3 13h10"/></svg>PDF', 'dl') + '</span>'],
    'tools:/natashas-law-label-maker.html': [3.6,
      '<span class="sh full mk"><span class="mut">Ham &amp; cheese sandwich</span><span class="txt">' +
      ['Sourdough bread', '(<b>wheat</b>,', '<b>rye</b>),', 'mature cheddar', '(<b>milk</b>),', 'butter', '(<b>milk</b>),', 'ham,', 'wholegrain', '<b>mustard</b>'].map(function (w, k) { return a((.2 + k * .16).toFixed(2), w, 'w'); }).join(' ') +
      '</span>' + a(2.4, tk(2.6) + '<span class="n">Allergens in bold</span><b class="p sl">Print</b>', 'r done') + '</span>'],
    'tools:/audit/': [3.8,
      '<span class="sh full"><span class="hd"><b class="h">Self-audit</b><span class="mut">5 minutes</span></span>' +
      row(.2, 'Fridges at 5°C or below', '', 0, pill(.45, 'Yes', 'g')) + row(.55, 'Allergen info in writing', '', 0, pill(.8, 'Yes', 'g')) +
      row(.9, 'Cleaning schedule signed', '', 0, pill(1.15, 'No', 'am')) + row(1.25, 'Probe checked this month', '', 0, pill(1.5, 'Yes', 'g')) +
      a(1.9, '<span class="n">Likely rating</span><span class="scale">' + [1, 2, 3, 4, 5].map(function (n) { return '<b class="' + (n === 4 ? 'on' : '') + '" style="--d:' + (1.9 + n * .14).toFixed(2) + 's">' + n + '</b>'; }).join('') + '</span>', 'r res') + '</span>'],
    'tools:/check-food-hygiene-rating.html': [3.8,
      '<span class="cr"><span class="search"><svg viewBox="0 0 16 16"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg>' + ty(.3, 13, 'The Mall Café') + '</span>' +
      a(1.3, '<span class="top"><span><b class="h">The Mall Café</b><span class="mut">London SW1</span><span class="mut">Inspected September 2026</span></span><span class="rate"><b class="score t" style="--d:1.6s">5</b></span></span>' +
        [['Food handling', 1.9], ['Building', 2.2], ['Management', 2.5]].map(function (x) { return a(x[1], '<span class="n">' + x[0] + '</span><span class="v">Very good</span>' + tk(x[1] + .2), 'r'); }).join(''), 'sh res') + '</span>'],
    'tools:https://chatgpt.com/g/g-6a0c75c897108191956d8c9f3223abb4-blueroll-uk-food-safety-coach': [4.4,
      '<span class="chat">' + a(.2, 'Can I reheat rice twice?', 'q') + a(.9, '<i></i><i></i><i></i>', 'dots') +
      a(1.7, 'No. Reheat it once, until it is steaming hot all the way through.', 'ans') + a(2.7, 'How fast must it cool?', 'q') + a(3.4, 'Ideally within one hour, then into the fridge.', 'ans') + '</span>'],
    'tools:/london-food-hygiene-map.html': [3,
      '<span class="map"><i class="river"></i><i class="st s1"></i><i class="st s2"></i><i class="st s3"></i><i class="st s4"></i>' +
      [[22, 30, 5, 'g'], [58, 22, 5, 'g'], [40, 55, 3, 'am'], [74, 48, 4, 'g'], [16, 70, 1, 'rd'], [66, 76, 5, 'g'], [86, 26, 2, 'am']].map(function (p, k) {
        return '<b class="pin t ' + p[3] + '" style="--d:' + (.2 + k * .22).toFixed(2) + 's;left:' + p[0] + '%;top:' + p[1] + '%"><span>' + p[2] + '</span></b>';
      }).join('') + '</span>'],
    'who:/kitchens.html': [2.8,
      '<span class="all">' + ['restaurants', 'cafes', 'pubs', 'takeaways', 'caterers', 'hotels', 'food-trucks', 'bakeries', 'care-homes', 'sushi-bars', 'one', 'groups'].map(function (k, i) { return a((.1 + i * .09).toFixed(2), ic(k), 'sh ai'); }).join('') + '</span>'],
    'features:/wifi-temperature-logger.html': [4.2,
      '<span class="lgr"><span class="ph"><img src="/assets/loggers/fridge-door-logger-menu.webp" alt="" width="600" height="316" decoding="sync"></span>' +
      '<span class="sh low"><span class="hd"><b class="h"><i class="dot g live"></i>Walk-in fridge</b><b class="p rdp t" style="--d:1.9s">7.8°C, alert sent</b></span>' +
      '<span class="plot"><svg viewBox="0 0 240 120" preserveAspectRatio="none"><defs><linearGradient id="br-lg" gradientUnits="userSpaceOnUse" x1="0" y1="50" x2="0" y2="54"><stop stop-color="#c4362f"/><stop offset="1" stop-color="#1f9d63"/></linearGradient></defs><path class="lim" d="M0 52 H240"/><path class="tr" style="stroke:url(#br-lg)" pathLength="100" d="M0 78 C12 70 20 86 32 78 S52 70 64 80 S84 72 96 76 C112 80 118 20 136 16 S160 24 168 58 S188 84 200 78 S226 72 240 78"/></svg></span></span></span>'],
    'tools:/tools.html': [3,
      '<span class="wal"><b class="h">Free to print</b>' + [['Fridge temperature log', 'template'], ['Cleaning schedule', 'template'], ['Allergen matrix', 'allergens'], ['Opening and closing checks', 'checklists'], ['SFBB diary 2027', 'pack']].map(function (o, k) {
        return '<span class="wc" style="--d:' + (.2 + k * .28).toFixed(2) + 's;top:' + (30 + k * 43) + 'px">' + ic(o[1]) + '<b class="h">' + o[0] + '</b></span>';
      }).join('') + '</span>']
  };

  document.querySelectorAll('#br-site-header.br-v3 .dd').forEach(function (dd) {
    var card = dd.querySelector('.dd-card');
    var panel = dd.classList.contains('dd-who') ? 'who' : dd.classList.contains('dd-features') ? 'features' : dd.classList.contains('dd-tools') ? 'tools' : '';
    if (!card || !panel) return;
    var items = [].slice.call(dd.querySelectorAll('.dd-item, .dd-all')).filter(function (x) { return S[panel + ':' + x.getAttribute('href')]; });
    if (!items.length) return;
    var stage = document.createElement('span'); stage.className = 'ps';
    var inner = document.createElement('span'); inner.className = 'ps-in'; stage.appendChild(inner);
    card.classList.add('ps-card'); card.textContent = ''; card.appendChild(stage);
    card.setAttribute('tabindex', '-1'); card.setAttribute('aria-hidden', 'true');
    var cur = null, timer = null, open = false, photo = null;
    function play() {
      clearTimeout(timer); stage.classList.remove('run'); void stage.offsetWidth; stage.classList.add('run');
      if (open && !reduce) timer = setTimeout(function () { stage.classList.add('swap'); timer = setTimeout(function () { stage.classList.remove('swap'); play(); }, 260); }, S[cur][0] * 1000 + 2000);
    }
    function show(x) {
      var key = panel + ':' + x.getAttribute('href');
      items.forEach(function (y) { y.classList.toggle('is-on', y === x); });
      if (key === cur) return;
      card.href = x.href;
      var first = !cur; cur = key;
      if (first || reduce) { inner.innerHTML = S[key][1]; play(); return; }
      clearTimeout(timer); stage.classList.add('swap');
      timer = setTimeout(function () { inner.innerHTML = S[key][1]; stage.classList.remove('swap'); play(); }, 160);
    }
    items.forEach(function (x) { x.addEventListener('mouseenter', function () { show(x); }); x.addEventListener('focus', function () { show(x); }); });
    function enter() { if (open) return; open = true; if (panel === 'features' && !photo) { photo = new Image(); photo.src = '/assets/loggers/fridge-door-logger-menu.webp'; } if (!cur) show(items[0]); else play(); }
    function leave() { open = false; clearTimeout(timer); }
    dd.addEventListener('mouseenter', enter); dd.addEventListener('focusin', enter);
    dd.addEventListener('mouseleave', leave); dd.addEventListener('focusout', function (e) { if (!dd.contains(e.relatedTarget)) leave(); });
  });
})();
