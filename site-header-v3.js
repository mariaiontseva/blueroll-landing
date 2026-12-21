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

  var S = {
    'who:/independent-restaurant-food-safety.html': [3.4,
      '<span class="sh full"><span class="hd"><span><b class="h">Today</b><span class="mut">4 checks</span></span>' + ring(.3, '4/4') + '</span>' +
      row(.3, 'Opening checks', '', 1) + row(.7, 'Fridge temperatures', '3.2°C', 1) + row(1.1, 'Hot holding', '68°C', 1) + row(1.5, 'Closing checks', '', 1) + '</span>'],
    'who:/multi-site-food-safety.html': [3,
      '<span class="sh full"><span class="hd"><b class="h">Sites</b><span class="mut">Today</span></span>' +
      bar(.2, 100, 'The Mall', '9/9', 'g') + bar(.45, 100, 'Soho', '9/9', 'g') + bar(.7, 80, 'Marylebone', '8/10', 'am') + bar(.95, 100, 'Borough', '9/9', 'g') + bar(1.2, 67, 'Greenwich', '6/9', 'am') + '</span>'],
    'who:/franchise-food-safety.html': [3.4,
      '<span class="fr">' + a(.1, '<b class="h">Brand standard</b><b class="p sl">v3</b>', 'sh top') +
      '<svg class="lines" viewBox="0 0 288 80" preserveAspectRatio="none"><path pathLength="100" style="--d:.5s" d="M144 0 C144 40 48 40 48 80"/><path pathLength="100" style="--d:.6s" d="M144 0 L144 80"/><path pathLength="100" style="--d:.7s" d="M144 0 C144 40 240 40 240 80"/></svg>' +
      '<span class="sites">' + ['Leeds', 'York', 'Bath'].map(function (n, k) {
        return a(.2 + k * .1, '<b class="h">' + n + '</b>' + pill(1.4 + k * .3, 'Synced', 'g'), 'sh site');
      }).join('') + '</span></span>'],

    // kinds of kitchen: one thing from the day of each
    'who:/food-safety-app-for-restaurants.html': [3.2,
      '<span class="sh full"><span class="hd"><span><b class="h">Cooking</b><span class="mut">Dinner service</span></span></span>' +
      row(.3, 'Roast chicken', '82°C', 1) + row(.7, 'Beef burger', '78°C', 1) + row(1.1, 'Lasagne', '80°C', 1) + row(1.5, 'Moussaka', '79°C', 1) + a(2.1, tk(2.3) + '<span class="n">Signed off by Sam</span><span class="v">19:40</span>', 'r done') + '</span>'],
    'who:/food-safety-app-for-cafes.html': [3,
      '<span class="sh full lbl"><span class="hd"><span><b class="h">' + ty(.2, 22, 'Ham &amp; cheddar sandwich') + '</b><span class="mut">Packed today, use by tomorrow</span></span></span>' +
      a(.9, '<span class="n">Malted bread (<b>wheat</b>, <b>barley</b>)</span>', 'r') + a(1.15, '<span class="n">Cheddar (<b>milk</b>)</span>', 'r') + a(1.4, '<span class="n">Ham (pork, salt)</span>', 'r') +
      a(1.65, '<span class="n">Mayonnaise (<b>egg</b>, <b>mustard</b>)</span>', 'r') + '<span class="foot">' + pill(2.2, 'Label from the recipe', 'g') + '</span></span>'],
    'who:/food-safety-app-for-pubs.html': [3.2,
      '<span class="sh full"><span class="hd"><span><b class="h">Sunday carvery</b><span class="mut">Hot holding, 13:00</span></span></span>' +
      row(.3, 'Roast beef', '68°C', 1) + row(.7, 'Roast potatoes', '71°C', 1) + row(1.1, 'Gravy', '76°C', 1) + row(1.5, 'Cauliflower cheese', '70°C', 1) + row(1.9, 'Carrots', '69°C', 1) + '</span>'],
    'who:/food-safety-app-for-takeaways.html': [3.2,
      '<span class="chat">' + a(.2, 'Is there peanut in the satay?', 'q') + a(.9, '<i></i><i></i><i></i>', 'dots') +
      a(1.8, '<span>Yes. Our chicken satay contains <b>peanuts</b>, <b>soya</b> and <b>wheat</b>. The salt and pepper chicken has no peanuts in the recipe.</span>', 'ans') + '</span>'],
    'who:/food-safety-app-for-caterers.html': [3.4,
      '<span class="sh full"><span class="hd"><span><b class="h">Wedding, 120 guests</b><span class="mut">Van leaves 11:20</span></span></span>' +
      row(.3, 'Cold box', '4°C', 1) + row(.7, 'Hot box', '74°C', 1) + row(1.1, 'Arrived 12:05, hot box', '71°C', 1) + row(1.5, 'Allergen list sent', '', 1) + a(1.9, '<span class="n">No nuts, no dairy</span>' + pill(2.1, '9 guests', 'sl'), 'r') + '</span>'],
    'who:/food-safety-app-for-hotels.html': [3,
      '<span class="sh full"><span class="hd"><b class="h">Kitchens</b><span class="mut">Today</span></span>' +
      bar(.2, 100, 'Breakfast', '8/8', 'g') + bar(.5, 100, 'Restaurant', '9/9', 'g') + bar(.8, 75, 'Room service', '3/4', 'am') + bar(1.1, 100, 'Banqueting', '6/6', 'g') + bar(1.4, 100, 'Bar', '5/5', 'g') + '</span>'],
    'who:/food-safety-app-for-food-trucks.html': [3.2,
      '<span class="sh full"><span class="hd"><span><b class="h">Before opening</b><span class="mut">Saturday market</span></span>' + ring(.3, '4/4') + '</span>' +
      row(.4, 'Fridge', '3°C', 1) + row(.8, 'Hand wash water', 'Hot', 1) + row(1.2, 'Gas and extinguisher', '', 1) + row(1.6, 'Certificates on the phone', '', 1) + '</span>'],
    'who:/food-safety-app-for-bakeries.html': [3.2, (function () {
      var h = '<span class="sh full mx"><span class="mr mh"><span class="n"></span>' + ['GLU', 'MLK', 'EGG', 'NUT', 'SES'].map(function (c) { return '<i>' + c + '</i>'; }).join('') + '</span>';
      [['Croissant', [1, 1, 1, 0, 0]], ['Banana bread', [1, 1, 1, 1, 0]], ['Seeded loaf', [1, 0, 0, 2, 1]], ['Meringue', [0, 0, 1, 2, 0]], ['Brownie', [1, 1, 1, 1, 0]]].forEach(function (r, i) {
        h += a(.15 + i * .12, '<span class="n">' + r[0] + '</span>' + r[1].map(function (v, j) {
          var d = (.5 + i * .25 + j * .06).toFixed(2);
          return '<i>' + (v === 1 ? tk(d) : v === 2 ? '<b class="m t" style="--d:' + d + 's">M</b>' : '<s></s>') + '</i>';
        }).join(''), 'mr');
      });
      return h + '</span>';
    })()],

    'features:/multi-site-food-safety.html': [2.6,
      '<span class="kpi">' + a(.1, '<i>Checks today</i><b>96%</b>', 'k kg') + a(.3, '<i>Sites on track</i><b>7/8</b>', 'k ks') +
      a(.5, '<i>Open incidents</i><b>2</b>', 'k kr') + a(.7, '<i>Overdue</i><b>1</b>', 'k kd') + '</span>'],
    'features:/haccp-checklists.html': [3.4,
      '<span class="sh full"><span class="hd"><b class="h">Fridge &amp; freezer temperatures</b></span>' +
      row(.3, 'Walk-in fridge', '3.1°C', 0, pill(.6, 'Pass', 'g')) + row(.7, 'Prep fridge', '4.2°C', 0, pill(1, 'Pass', 'g')) +
      row(1.1, 'Freezer', '−19°C', 0, pill(1.4, 'Pass', 'g')) + a(1.9, tk(2.1) + '<span class="n">Signed off by Sam</span><span class="v">09:02</span>', 'r done') + '</span>'],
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
      '<span class="ri"><span class="paper">' + '<i></i><i></i><i></i><i></i><i></i><i></i>'.replace(/<i><\/i>/g, function () { return '<i style="width:' + (55 + Math.round(Math.random() * 40)) + '%"></i>'; }) +
      '<span class="vf"><i></i><i></i><i></i><i></i></span><span class="scan"></span></span>' +
      '<span class="sh out"><b class="h">' + ty(.9, 18, 'Leek &amp; potato soup') + '</b>' +
      row(1.5, 'Leeks', '400 g') + row(1.7, 'Potatoes', '600 g') + row(1.9, 'Butter', '30 g') + row(2.1, 'Celery', '1 stick') +
      '<span class="chips">' + pill(2.6, 'Milk', 'g') + pill(2.8, 'Celery', 'g') + '</span></span></span>'],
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
    'features:/deliveries.html': [3.4,
      '<span class="sh full"><span class="hd"><span><b class="h">Fresh Direct</b><span class="mut">Delivery 08:42</span></span>' +
      '<span class="truck"><svg viewBox="0 0 24 24"><path d="M3 6h11v9H3zM14 9h4l3 3v3h-7z"/><circle cx="7" cy="17" r="1.8"/><circle cx="17" cy="17" r="1.8"/></svg></span></span>' +
      row(.6, 'Chilled', '3.8°C', 1) + row(1, 'Frozen', '−18°C', 1) + row(1.4, 'Packaging', 'Intact', 1) +
      '<span class="foot">' + pill(2.1, 'Accepted by Ola', 'g') + '</span></span>'],
    'features:/document-management.html': [3,
      '<span class="sh full"><span class="hd"><b class="h">Documents</b></span>' +
      [['Pest control contract', 'Valid', 'g'], ['Gas safety certificate', '12 days left', 'am pulse'], ['Hygiene certificates', '6 valid', 'g'], ['Fire risk assessment', 'Valid', 'g']].map(function (d, k) {
        return a(.2 + k * .3, '<i class="doc"><svg viewBox="0 0 16 16"><path d="M4 1.5h5l3 3v10H4z"/><path d="M9 1.5v3h3"/></svg></i><span class="n">' + d[0] + '</span>' + pill(.6 + k * .3, d[1], d[2]), 'r');
      }).join('') + '</span>'],
    'features:/haccp-pack.html': [3.6,
      '<span class="hp">' + a(.1, '<b>HACCP<br>Pack</b><em>The Mall</em>', 'cover') + '<span class="sh list">' +
      ['Cross-contamination', 'Cleaning', 'Chilling', 'Cooking', 'Management', '4-weekly review'].map(function (n, k) { return row(.3 + k * .3, n, '', 1); }).join('') +
      '</span></span>'],
    'features:/incidents.html': [3.6,
      '<span class="sh full"><span class="hd"><span><b class="h"><i class="dot rd"></i>Customer allergy query</b><span class="mut">Table 12, logged by Ola</span></span></span>' +
      '<span class="track"><span class="ln"><i style="--d:.6s"></i></span>' + ['Logged', 'Assigned', 'Resolved'].map(function (s, k) {
        return '<span class="st">' + tk(.3 + k * .9, 'big') + a(.3 + k * .9, s, 'sl') + '</span>';
      }).join('') + '</span>' + a(2.4, '<span class="n">Resolved by Jordan</span><span class="v">2 h</span>', 'r') + '</span>'],

    'tools:/free-haccp-template.html': [2.6,
      '<span class="a4"><span class="sheet s2"></span>' + a(.1, '<i class="band"></i><b class="h">HACCP pack</b><i class="ln" style="width:80%"></i><i class="ln" style="width:65%"></i><i class="ln" style="width:72%"></i><i class="ln" style="width:50%"></i><i class="ln" style="width:68%"></i><i class="grid"></i><i class="ln" style="width:58%"></i>', 'sheet') +
      a(.8, '<svg viewBox="0 0 16 16"><path d="M8 2v8M4.5 7L8 10.5 11.5 7M3 13h10"/></svg>PDF', 'dl') + '</span>'],
    'tools:/natashas-law-label-maker.html': [3,
      '<span class="sh full lbl"><span class="hd"><b class="h">' + ty(.2, 21, 'Ham &amp; cheese sandwich') + '</b></span>' +
      a(.9, '<span class="n">Sourdough bread (<b>wheat</b>, <b>rye</b>)</span>', 'r') + a(1.15, '<span class="n">Mature cheddar (<b>milk</b>)</span>', 'r') +
      a(1.4, '<span class="n">Butter (<b>milk</b>)</span>', 'r') + a(1.65, '<span class="n">Wholegrain <b>mustard</b></span>', 'r') +
      '<span class="foot">' + pill(2.2, 'Print 1 sheet', 'g') + '</span></span>'],
    'tools:/audit/': [3.4,
      '<span class="sh full"><span class="hd"><b class="h">Self-audit</b></span>' +
      row(.2, 'Fridges at 5°C or below', '', 0, pill(.5, 'Yes', 'g')) + row(.6, 'Allergen info in writing', '', 0, pill(.9, 'Yes', 'g')) +
      row(1, 'Cleaning schedule signed', '', 0, pill(1.3, 'No', 'am')) +
      a(1.9, '<span class="n">Likely rating</span><b class="score t" style="--d:2.1s">4</b>', 'r res') + '</span>'],
    'tools:/check-food-hygiene-rating.html': [3.4,
      '<span class="cr"><span class="search"><svg viewBox="0 0 16 16"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg>' + ty(.3, 13, 'The Mall Café') + '</span>' +
      a(1.5, '<span><b class="h">The Mall Café</b><span class="mut">London SW1</span><span class="mut">Inspected September 2026</span></span><span class="rate"><b>5</b><em>Very good</em></span>', 'sh res') + '</span>'],
    'tools:https://chatgpt.com/g/g-6a0c75c897108191956d8c9f3223abb4-blueroll-uk-food-safety-coach': [3.6,
      '<span class="chat">' + a(.2, 'Can I reheat rice twice?', 'q') + a(.9, '<i></i><i></i><i></i>', 'dots') +
      a(1.9, 'No. Reheat rice only once, and until it is steaming hot all the way through.', 'ans') + '</span>'],
    'tools:/london-food-hygiene-map.html': [3,
      '<span class="map"><i class="river"></i><i class="st s1"></i><i class="st s2"></i><i class="st s3"></i><i class="st s4"></i>' +
      [[22, 30, 5, 'g'], [58, 22, 5, 'g'], [40, 55, 3, 'am'], [74, 48, 4, 'g'], [16, 70, 1, 'rd'], [66, 76, 5, 'g'], [86, 26, 2, 'am']].map(function (p, k) {
        return '<b class="pin t ' + p[3] + '" style="--d:' + (.2 + k * .22).toFixed(2) + 's;left:' + p[0] + '%;top:' + p[1] + '%"><span>' + p[2] + '</span></b>';
      }).join('') + '</span>']
  };

  document.querySelectorAll('#br-site-header.br-v3 .dd').forEach(function (dd) {
    var card = dd.querySelector('.dd-card');
    var panel = dd.classList.contains('dd-who') ? 'who' : dd.classList.contains('dd-features') ? 'features' : dd.classList.contains('dd-tools') ? 'tools' : '';
    if (!card || !panel) return;
    var items = [].slice.call(dd.querySelectorAll('.dd-item')).filter(function (x) { return S[panel + ':' + x.getAttribute('href')]; });
    if (!items.length) return;
    var stage = document.createElement('span'); stage.className = 'ps';
    var inner = document.createElement('span'); inner.className = 'ps-in'; stage.appendChild(inner);
    card.classList.add('ps-card'); card.textContent = ''; card.appendChild(stage);
    card.setAttribute('tabindex', '-1'); card.setAttribute('aria-hidden', 'true');
    var cur = null, timer = null, open = false;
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
    function enter() { if (open) return; open = true; if (!cur) show(items[0]); else play(); }
    function leave() { open = false; clearTimeout(timer); }
    dd.addEventListener('mouseenter', enter); dd.addEventListener('focusin', enter);
    dd.addEventListener('mouseleave', leave); dd.addEventListener('focusout', function (e) { if (!dd.contains(e.relatedTarget)) leave(); });
  });
})();
