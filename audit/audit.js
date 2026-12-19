/* Blueroll free self-audits: one engine for every audit page.
   Pages are thin: they load audit-data.js (the question banks), audit-pdf.js (the PDF writer) and this file, and
   carry <div id="br-audit" data-mode="section" data-section="cooking"> (or data-mode="mock" on the hub).

   Results are free on the page. Downloading the PDF asks for an email first, and the result is emailed too; see submitLead() below.
   Analytics follow the site convention: gtag events, which cookies.js lets through or blocks. */
(function (root) {
  'use strict';

  var DATA = root.BR_AUDIT_DATA || (typeof require === 'function' ? require('./audit-data.js') : null);
  var PDF = root.BRAuditPDF || (typeof require === 'function' ? require('./audit-pdf.js') : null);

  var POINTS = { yes: 2, partly: 1, no: 0 };
  var ANSWERS = [['yes', 'Yes'], ['partly', 'Partly'], ['no', 'No']];
  var ANSWER_LABEL = { yes: 'Yes', partly: 'Partly', no: 'No' };
  var STORE = 'br-audit-v2:';
  var NATION_KEY = 'br-audit-nation';

  /* ------------------------------------------------------------------ pure helpers (tested in scripts/audit.test.mjs) */

  function nationOf(id) { return DATA.nations[id === 'sc' ? 'sc' : 'ew']; }

  function fill(text, nation) {
    var tokens = nationOf(nation).tokens;
    return String(text || '').replace(/\{(\w+)\}/g, function (m, key) { return Object.prototype.hasOwnProperty.call(tokens, key) ? tokens[key] : m; });
  }

  function basisLabel(basis, nation) {
    if (basis === 'law') return 'Legal requirement';
    if (basis === 'good') return 'Good practice';
    return nation === 'sc' ? 'Official guidance (FSS)' : 'Official guidance (FSA)';
  }

  /* One question, in the words for this nation. */
  function resolve(q, nation) {
    nation = nation === 'sc' ? 'sc' : 'ew';
    var o = (nation === 'sc' && q.sc) || {};
    var pick = function (key) { return o[key] !== undefined ? o[key] : q[key]; };
    var basis = pick('basis');
    var refs = (q.src && q.src[nation]) || [];
    return {
      id: q.id, topic: q.topic, severity: q.severity, element: q.element, section: q.section || null, sectionTitle: q.sectionTitle || null,
      q: fill(pick('q'), nation), why: fill(pick('why'), nation), fix: fill(pick('fix'), nation),
      basis: basis, basisLabel: basisLabel(basis, nation), severityLabel: DATA.severity[q.severity],
      sources: refs.map(function (r) { var s = DATA.sources[r[0]]; return { key: r[0], label: s.label, url: s.url, ref: r[1] }; })
    };
  }

  function section(id) {
    for (var i = 0; i < DATA.sections.length; i++) if (DATA.sections[i].id === id) return DATA.sections[i];
    return null;
  }

  function questionsFor(id) {
    if (id === 'mock') return mockQuestions();
    var s = section(id);
    return s ? s.questions.map(function (q) { return withSection(q, s); }) : [];
  }

  function withSection(q, s) {
    var c = {}; for (var k in q) c[k] = q[k];
    c.section = s.id; c.sectionTitle = s.title;
    return c;
  }

  /* The full mock inspection: the questions marked "mock" in every section, in section order. */
  function mockQuestions() {
    var out = [];
    DATA.sections.forEach(function (s) { s.questions.forEach(function (q) { if (q.mock) out.push(withSection(q, s)); }); });
    return out;
  }

  function score(questions, answers) {
    var r = { points: 0, max: questions.length * 2, answered: 0, total: questions.length, counts: { yes: 0, partly: 0, no: 0 } };
    questions.forEach(function (q) {
      var a = answers[q.id];
      if (!Object.prototype.hasOwnProperty.call(POINTS, a)) return;
      r.answered += 1; r.counts[a] += 1; r.points += POINTS[a];
    });
    r.pct = r.max ? Math.round(r.points / r.max * 100) : 0;
    return r;
  }

  function band(pct) {
    if (pct >= 85) return { id: 'good', label: 'In good shape', summary: 'Most of what an officer looks for in this area appears to be in place. Tighten the points below and keep the records going.' };
    if (pct >= 60) return { id: 'gaps', label: 'Some gaps to close', summary: 'The basics are there, with gaps an officer could pick up. Start with anything marked "Fix first".' };
    return { id: 'attention', label: 'Needs attention', summary: 'Several important controls are missing or only partly in place. Start with the first fix on the list today.' };
  }

  /* Which FHRS element loses the most points from these answers. */
  function elementImpact(questions, answers) {
    var lost = {};
    questions.forEach(function (q) {
      var a = answers[q.id]; if (!Object.prototype.hasOwnProperty.call(POINTS, a)) return;
      var gap = 2 - POINTS[a]; if (!gap) return;
      lost[q.element] = (lost[q.element] || 0) + gap * (4 - q.severity);
    });
    var best = null;
    Object.keys(lost).forEach(function (k) { if (!best || lost[k] > lost[best]) best = k; });
    if (!best) return null;
    return { id: best, label: DATA.elements[best].label, detail: DATA.elements[best].detail };
  }

  /* Fixes in priority order: direct food safety risks first, then "No" before "Partly", then question order. */
  function priorities(questions, answers) {
    return questions.map(function (q, i) { return { q: q, a: answers[q.id], i: i }; })
      .filter(function (x) { return x.a === 'no' || x.a === 'partly'; })
      .sort(function (x, y) { return (x.q.severity - y.q.severity) || ((x.a === 'no' ? 0 : 1) - (y.a === 'no' ? 0 : 1)) || (x.i - y.i); });
  }

  function sectionBreakdown(questions, answers) {
    var order = [], groups = {};
    questions.forEach(function (q) {
      if (!groups[q.section]) { groups[q.section] = []; order.push(q.section); }
      groups[q.section].push(q);
    });
    return order.map(function (id) { var s = section(id); return { id: id, title: s.title, file: s.file, score: score(groups[id], answers) }; });
  }

  function ratingNote(nation) {
    if (nation === 'sc') return 'This is an estimate based on your own answers. It is not an official inspection and it cannot predict your FHIS result (Pass or Improvement Required). Only a food safety officer from your local authority can decide that, based on what they find on the day.';
    return 'This is an estimate based on your own answers. It is not an official inspection and it cannot predict your food hygiene rating. Only a food safety officer from your local council can give a rating, based on what they find on the day.';
  }

  function displayNote(nation) {
    if (nation === 'sc') return 'In Scotland, inspections lead to a Food Hygiene Information Scheme result: Pass or Improvement Required.';
    return 'Ratings run from 0 to 5. In Wales and Northern Ireland you must display your rating sticker; in England display is voluntary but encouraged.';
  }

  function auditTitle(id) { return id === 'mock' ? 'Full mock inspection' : section(id).title; }

  /* Everything the results screen and the PDF show. */
  function reportModel(id, nation, answers, now) {
    nation = nation === 'sc' ? 'sc' : 'ew';
    var qs = questionsFor(id), n = nationOf(nation), sc = score(qs, answers);
    var impact = elementImpact(qs, answers);
    var used = {};
    var fixes = priorities(qs, answers).map(function (x) { var r = resolve(x.q, nation); r.answer = x.a; r.answerLabel = ANSWER_LABEL[x.a]; return r; });
    var all = qs.map(function (q) { var r = resolve(q, nation); r.answer = answers[q.id] || null; r.answerLabel = answers[q.id] ? ANSWER_LABEL[answers[q.id]] : 'Not answered'; r.sources.forEach(function (s) { used[s.key] = s; }); return r; });
    used[n.ratingSource] = { key: n.ratingSource, label: DATA.sources[n.ratingSource].label, url: DATA.sources[n.ratingSource].url };
    return {
      id: id, title: auditTitle(id), nation: nation, nationLabel: n.label, system: n.system, scheme: n.scheme,
      date: (now || new Date()).toISOString().slice(0, 10), score: sc, band: band(sc.pct), impact: impact,
      fixes: fixes, answers: all, breakdown: id === 'mock' ? sectionBreakdown(qs, answers) : null,
      sources: Object.keys(used).map(function (k) { return { label: used[k].label, url: used[k].url }; }),
      note: ratingNote(nation), displayNote: displayNote(nation)
    };
  }

  /* ------------------------------------------------------------------ email capture for the PDF download
     The email gate POSTs the request to our email function (LEAD.fn). It records the download and emails the
     result and action plan once: it rebuilds them from audit-data.json and the answer codes sent here, and does
     not store the answers. People who tick the marketing box also get two short follow-ups; everyone else gets
     only the result email.
     If the function cannot be reached, the page falls back to the direct insert with the public anon key
     (insert-only policy), which records the download without an email. A FormSubmit copy (email, section,
     country, score; never the answers) goes to hello@blueroll.app as before.
     The email links back here with the answers in the URL fragment (#result=ew.<key>.ypn-...), which browsers
     never send to a server; mount() rebuilds the result from it. */
  var LEAD = {
    fn: 'https://rszrggreuarvodcqeqrj.supabase.co/functions/v1/drip?a=audit',
    supabase: 'https://rszrggreuarvodcqeqrj.supabase.co/rest/v1/template_leads',
    anon: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InJzenJnZ3JldWFydm9kY3FlcXJqIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NzM1NzY2NzYsImV4cCI6MjA4OTE1MjY3Nn0.dwD1MJcMOc9w1IP4T15ep1mYHVARW6eJPNArn4oGmH0',
    notify: 'https://formsubmit.co/ajax/hello@blueroll.app'
  };
  var CODE = { yes: 'y', partly: 'p', no: 'n' };
  var FROM_CODE = { y: 'yes', p: 'partly', n: 'no' };

  /* One code per answered question id: what the function needs to rebuild the plan, nothing more. */
  function answerCodes(questions, answers) {
    var out = {};
    questions.forEach(function (q) { if (CODE[answers[q.id]]) out[q.id] = CODE[answers[q.id]]; });
    return out;
  }

  /* A short fingerprint of the question list (ids in page order, FNV-1a 32-bit, base 36). A link written for an
     older question list (reordered, replaced or added questions) no longer matches and is ignored. The email
     function computes the same key; scripts/audit.test.mjs pins the values. */
  function questionsKey(questions) {
    var s = questions.map(function (q) { return q.id; }).join(','), h = 0x811c9dc5;
    for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193); }
    return (h >>> 0).toString(36);
  }

  /* The fragment the result email links to: nation, the question key, then one character per question in page order. */
  function encodeResult(questions, answers, nation) {
    return 'result=' + (nation === 'sc' ? 'sc' : 'ew') + '.' + questionsKey(questions) + '.' + questions.map(function (q) { return CODE[answers[q.id]] || '-'; }).join('');
  }

  /* Back from the fragment; null unless it was written for these exact questions and has at least one answer. */
  function decodeResult(hash, questions) {
    var m = /^#?result=(ew|sc)\.([0-9a-z]{1,7})\.([ypn-]+)$/.exec(String(hash || ''));
    if (!m || m[2] !== questionsKey(questions) || m[3].length !== questions.length || !/[ypn]/.test(m[3])) return null;
    var answers = {};
    questions.forEach(function (q, i) { var c = m[3].charAt(i); if (FROM_CODE[c]) answers[q.id] = FROM_CODE[c]; });
    return { nation: m[1], answers: answers };
  }

  function auditRequest(p) {
    return {
      email: String(p.email).trim(),
      section: p.section,
      nation: p.nation === 'sc' ? 'sc' : 'ew',
      marketing: !!p.marketing,
      answers: p.answers || {},
      page: p.page || '',
      user_agent: String(p.userAgent || '').slice(0, 250)
    };
  }

  function validEmail(email) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(email || '').trim()) && String(email).length < 255; }

  function leadPayload(p) {
    return {
      email: String(p.email).trim(),
      source: 'self-audit:' + p.section,
      page: p.page || '',
      user_agent: String(p.userAgent || '').slice(0, 250),
      note: 'marketing=' + (p.marketing ? 'yes' : 'no') + '; nation=' + (p.nation === 'sc' ? 'scotland' : 'england-wales-ni') + '; score=' + p.pct + '%'
    };
  }

  /* Resolves to true when the function says it emailed the result, false otherwise (limits, fallback, errors).
     The function answers 500 only when it could not record the download, so the direct insert never doubles a row. */
  function submitLead(p, fetchImpl) {
    var f = fetchImpl || (typeof fetch === 'function' ? fetch : null);
    if (!f) return Promise.resolve(false);
    var row = leadPayload(p);
    var direct = function () {
      return Promise.resolve(f(LEAD.supabase, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', apikey: LEAD.anon, Authorization: 'Bearer ' + LEAD.anon, Prefer: 'return=minimal' },
        body: JSON.stringify(row)
      })).then(function () { return false; }, function () { return false; });
    };
    var first;
    try { first = Promise.resolve(f(LEAD.fn, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(auditRequest(p)) })); }
    catch (e) { first = Promise.reject(e); }
    var a = first.then(function (res) {
      if (res && res.ok) return Promise.resolve(res.json ? res.json() : null).then(function (j) { return !!(j && j.emailed === true); }, function () { return false; });
      if (res && res.status === 400) return false; /* the function saw it and refused it: a direct insert would not help */
      return direct();
    }, direct);
    var b = f(LEAD.notify, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ email: row.email, _subject: 'New self-audit download: ' + row.source, source: row.source, note: row.note, page: row.page })
    });
    return Promise.all([a, Promise.resolve(b).catch(function () { return null; })]).then(function (r) { return r[0]; });
  }

  /* ------------------------------------------------------------------ the page */

  function track(name, params) {
    try { if (typeof root.gtag === 'function') root.gtag('event', name, params || {}); } catch (e) { /* never in the way */ }
  }

  function storage() {
    try { var s = root.localStorage; s.setItem('br-audit-probe', '1'); s.removeItem('br-audit-probe'); return s; } catch (e) { return null; }
  }

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function sourcesHtml(sources) {
    return sources.map(function (s) { return '<a href="' + esc(s.url) + '" rel="noopener">' + esc(s.label) + '</a>' + (s.ref ? ', ' + esc(s.ref) : ''); }).join('; ');
  }

  function bindMenu(doc) {
    var btn = doc.getElementById('nav-burger'), menu = doc.getElementById('mobile-menu');
    if (!btn || !menu || btn.getAttribute('data-bound')) return;
    btn.setAttribute('data-bound', '1');
    var set = function (open) {
      menu.classList.toggle('open', open);
      doc.body.classList.toggle('mm-lock', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    };
    btn.addEventListener('click', function () { set(!menu.classList.contains('open')); });
    [].forEach.call(menu.querySelectorAll('a'), function (a) { a.addEventListener('click', function () { set(false); }); });
  }

  function mount(el, env) {
    env = env || {};
    var doc = el.ownerDocument, win = doc.defaultView || root;
    var id = el.getAttribute('data-mode') === 'mock' ? 'mock' : el.getAttribute('data-section');
    var qs = questionsFor(id);
    if (!qs.length) return null;
    var store = storage();
    var key = STORE + id;
    var state = { i: 0, answers: {}, done: false, started: false };
    try { var saved = store && JSON.parse(store.getItem(key) || 'null'); if (saved && saved.answers) state = { i: Math.min(saved.i || 0, qs.length - 1), answers: saved.answers, done: !!saved.done, started: true }; } catch (e) { /* fresh start */ }
    var nation = 'ew';
    try { var qn = /[?&]nation=(scotland|sc)\b/i.test(win.location.search); var sn = store && store.getItem(NATION_KEY); nation = qn ? 'sc' : sn === 'sc' ? 'sc' : 'ew'; } catch (e) { /* default */ }
    var gate = { open: false, sent: false, error: '' };
    /* Opened from the result email: rebuild the result from the fragment, then take the answers out of the address bar. */
    var fromEmail = false;
    try {
      var back = decodeResult(win.location.hash, qs);
      if (back) {
        state = { i: qs.length - 1, answers: back.answers, done: true, started: true };
        nation = back.nation; fromEmail = true;
        try { if (store) store.setItem(NATION_KEY, nation); } catch (e) { /* this page only */ }
        try { win.history.replaceState(null, '', win.location.pathname + win.location.search); } catch (e) { /* keep the fragment */ }
        track('audit_result_reopened', { section: id, nation: nation });
      }
    } catch (e) { /* no fragment */ }

    if (fromEmail) save();
    function save() { try { if (store) store.setItem(key, JSON.stringify({ i: state.i, answers: state.answers, done: state.done })); } catch (e) { /* nothing to remember */ } }
    function setNation(n) {
      nation = n === 'sc' ? 'sc' : 'ew';
      try { if (store) store.setItem(NATION_KEY, nation); } catch (e) { /* this page only */ }
      [].forEach.call(doc.querySelectorAll('[data-nation-text]'), function (node) { node.hidden = node.getAttribute('data-nation-text') !== nation; });
      render(false);
    }

    function nationSwitch() {
      var name = 'nation-' + id;
      return '<fieldset class="aq-nation"><legend>Where is your business?</legend>' +
        [['ew', 'England, Wales, Northern Ireland'], ['sc', 'Scotland']].map(function (o) {
          return '<label><input type="radio" name="' + name + '" value="' + o[0] + '"' + (nation === o[0] ? ' checked' : '') + '> <span>' + o[1] + '</span></label>';
        }).join('') +
        '<p class="aq-nation-note">' + (nation === 'sc' ? 'Questions follow Food Standards Scotland\'s CookSafe manual.' : 'Questions follow the FSA\'s Safer Food, Better Business for caterers.') + '</p></fieldset>';
    }

    function startHtml() {
      var mins = Math.max(3, Math.round(qs.length / 3));
      return '<div class="aq-card aq-start">' + nationSwitch() +
        '<p class="aq-meta"><span><b>' + qs.length + '</b> questions</span><span>about <b>' + mins + '</b> minutes</span><span>Answers: Yes, Partly or No</span></p>' +
        '<button type="button" class="aq-btn" data-act="start">' + (id === 'mock' ? 'Start the mock inspection' : 'Start the audit') + '</button>' +
        '<p class="aq-small">Your answers stay in this browser. Your score and fix list are free on this page.</p></div>';
    }

    function questionHtml() {
      var q = resolve(qs[state.i], nation), a = state.answers[q.id];
      var label = 'Question ' + (state.i + 1) + ' of ' + qs.length + (id === 'mock' ? ' · ' + q.sectionTitle : '') + ' · ' + q.topic;
      return '<div class="aq-card aq-question">' +
        '<div class="aq-bar" role="progressbar" aria-label="Progress" aria-valuemin="0" aria-valuemax="' + qs.length + '" aria-valuenow="' + state.i + '"><span style="width:' + Math.round(state.i / qs.length * 100) + '%"></span></div>' +
        '<p class="aq-count">' + esc(label) + '</p>' +
        '<h2 class="aq-q" id="aq-q-' + id + '" tabindex="-1">' + esc(q.q) + '</h2>' +
        '<div class="aq-opts" role="group" aria-labelledby="aq-q-' + id + '">' +
        ANSWERS.map(function (o) { return '<button type="button" class="aq-opt" data-answer="' + o[0] + '" aria-pressed="' + (a === o[0]) + '">' + o[1] + '</button>'; }).join('') + '</div>' +
        '<details class="aq-why"><summary>Why the inspector cares</summary><p>' + esc(q.why) + '</p><p class="aq-basis">' + esc(q.basisLabel) + '. Source: ' + sourcesHtml(q.sources) + '</p></details>' +
        '<div class="aq-nav">' + (state.i > 0 ? '<button type="button" class="aq-link" data-act="back">Previous question</button>' : '<span></span>') +
        '<span class="aq-nationtag">' + esc(nationOf(nation).label) + ' <button type="button" class="aq-link" data-act="change-nation">Change</button></span></div></div>';
    }

    function fixHtml(f, n) {
      return '<li class="aq-fix sev-' + f.severity + '"><div class="aq-fix-head"><span class="aq-chip sev-' + f.severity + '">' + esc(f.severityLabel) + '</span>' +
        (f.sectionTitle && id === 'mock' ? '<span class="aq-chip aq-chip-plain">' + esc(f.sectionTitle) + '</span>' : '') +
        '<span class="aq-chip aq-chip-plain">You answered: ' + esc(f.answerLabel) + '</span></div>' +
        '<h4>' + n + '. ' + esc(f.topic) + '</h4>' +
        '<p><b>What to do:</b> ' + esc(f.fix) + '</p>' +
        '<p><b>Why the inspector cares:</b> ' + esc(f.why) + '</p>' +
        '<p class="aq-basis">' + esc(f.basisLabel) + '. Source: ' + sourcesHtml(f.sources) + '</p></li>';
    }

    function gateHtml() {
      if (gate.sent) return '<div class="aq-gate aq-gate-sent" role="status"><p><b>Your PDF is downloading.</b> ' + (gate.emailed ? 'We are also emailing your result and action plan to you. ' : '') + 'If the download does not start, <button type="button" class="aq-link" data-act="pdf-again">download it again</button>.</p></div>';
      if (!gate.open) return '';
      var prev = ''; try { prev = (store && store.getItem('br-audit-email')) || ''; } catch (e) { /* none */ }
      return '<form class="aq-gate" novalidate data-act="gate">' +
        '<h3>Download your results and action plan</h3>' +
        '<p>Enter your email and the PDF downloads straight away: your answers, score, fix list and sources. We also email you your result and action plan, with a link back to this page.</p>' +
        '<label class="aq-label" for="aq-email-' + id + '">Email address</label>' +
        '<input class="aq-input" id="aq-email-' + id + '" name="email" type="email" inputmode="email" autocomplete="email" spellcheck="false" autocapitalize="none" required value="' + esc(prev) + '" aria-describedby="aq-email-err-' + id + ' aq-email-note-' + id + '" aria-invalid="' + (gate.error ? 'true' : 'false') + '">' +
        '<p class="aq-err" id="aq-email-err-' + id + '" role="alert"' + (gate.error ? '' : ' hidden') + '>' + esc(gate.error) + '</p>' +
        '<label class="aq-check"><input type="checkbox" name="marketing" value="yes"> <span>Send me occasional emails about food safety and Blueroll. You can unsubscribe at any time.</span></label>' +
        '<p class="aq-small" id="aq-email-note-' + id + '">We use your email to send you your result and keep a record of which audit you took. Your answers are used to write that email and are not stored. We only send other emails if you tick the box. See our <a href="/privacy.html">privacy policy</a>.</p>' +
        '<button type="submit" class="aq-btn">Download the PDF</button></form>';
    }

    function resultsHtml() {
      var m = reportModel(id, nation, state.answers);
      var s = m.score, b = m.band;
      var h = '<div class="aq-card aq-results">' +
        '<h2 class="aq-results-h" tabindex="-1">Your ' + (id === 'mock' ? 'mock inspection' : esc(m.title.toLowerCase()) + ' audit') + ' result</h2>' +
        '<div class="aq-score"><div class="aq-ring band-' + b.id + '" style="--p:' + s.pct + '"><span><b>' + s.pct + '%</b><small>' + s.points + ' of ' + s.max + ' points</small></span></div>' +
        '<div><p class="aq-band band-' + b.id + '">' + esc(b.label) + '</p><p>' + esc(b.summary) + '</p>' +
        '<p class="aq-small">' + s.counts.yes + ' Yes, ' + s.counts.partly + ' Partly, ' + s.counts.no + ' No. Yes scores 2, Partly 1, No 0.</p>' +
        (m.impact ? '<p class="aq-impact"><b>Area of the inspection this affects most:</b> ' + esc(m.impact.label) + ' (' + esc(m.impact.detail) + ').</p>' : '') +
        '</div></div>' +
        '<p class="aq-note" role="note">' + esc(m.note) + ' ' + esc(m.displayNote) + '</p>' +
        '<div class="aq-actions"><button type="button" class="aq-btn" data-act="pdf">Download results and action plan (PDF)</button>' +
        '<button type="button" class="aq-btn aq-btn-ghost" data-act="restart">Start again</button></div>' + gateHtml() + '</div>';
      if (m.breakdown) {
        h += '<div class="aq-card"><h3>Score by section</h3><ul class="aq-breakdown">' + m.breakdown.map(function (x) {
          return '<li><span class="aq-bd-name">' + esc(x.title) + '</span><span class="aq-bd-bar"><span style="width:' + x.score.pct + '%"></span></span><span class="aq-bd-pct">' + x.score.pct + '%</span><a href="/audit/' + x.file + '">Full ' + esc(x.title.toLowerCase()) + ' audit</a></li>';
        }).join('') + '</ul></div>';
      }
      h += '<div class="aq-card"><h3>Your action plan</h3>' + (m.fixes.length
        ? '<p class="aq-small">In priority order: direct food safety risks first, then answers of No before Partly.</p><ol class="aq-fixes">' + m.fixes.map(function (f, i) { return fixHtml(f, i + 1); }).join('') + '</ol>'
        : '<p>You answered Yes to every question. Keep your checks and records going, and run the audit again after any change to your menu, team or premises.</p>') + '</div>';
      h += '<details class="aq-card aq-all"><summary>All your answers</summary><ol>' + m.answers.map(function (a) {
        return '<li><span>' + esc(a.q) + '</span> <b>' + esc(a.answerLabel) + '</b></li>';
      }).join('') + '</ol></details>';
      return h;
    }

    function render(focus) {
      [].forEach.call(doc.querySelectorAll('[data-nation-text]'), function (node) { node.hidden = node.getAttribute('data-nation-text') !== nation; });
      if (state.done) el.innerHTML = resultsHtml();
      else if (!state.started) el.innerHTML = startHtml();
      else el.innerHTML = questionHtml();
      if (focus) {
        var t = el.querySelector(state.done ? '.aq-results-h' : '.aq-q');
        if (t && t.focus) t.focus();
      }
    }

    function finish() {
      state.done = true; save();
      var sc = score(qs, state.answers);
      track('audit_complete', { section: id, nation: nation, score_pct: sc.pct });
      render(true);
      if (el.scrollIntoView) try { el.scrollIntoView({ block: 'start' }); } catch (e) { /* old browsers */ }
    }

    function downloadPdf() {
      var m = reportModel(id, nation, state.answers);
      var bytes = PDF.build(m);
      var name = 'blueroll-self-audit-' + id + '-' + m.date + '.pdf';
      if (env.download) return env.download(bytes, name);
      var blob = new win.Blob([bytes], { type: 'application/pdf' });
      var url = win.URL.createObjectURL(blob);
      var a = doc.createElement('a'); a.href = url; a.download = name;
      doc.body.appendChild(a); a.click(); a.remove();
      win.setTimeout(function () { win.URL.revokeObjectURL(url); }, 4000);
    }

    el.addEventListener('click', function (e) {
      var t = e.target.closest ? e.target.closest('[data-answer],[data-act]') : null;
      if (!t || !el.contains(t)) return;
      var act = t.getAttribute('data-act');
      if (t.hasAttribute('data-answer')) {
        state.answers[qs[state.i].id] = t.getAttribute('data-answer');
        if (state.i >= qs.length - 1) return finish();
        state.i += 1; save(); render(true); return;
      }
      if (act === 'start') { state.started = true; state.i = 0; save(); track('audit_start', { section: id, nation: nation }); render(true); }
      else if (act === 'back') { state.i = Math.max(0, state.i - 1); save(); render(true); }
      else if (act === 'restart') { state = { i: 0, answers: {}, done: false, started: false }; gate = { open: false, sent: false, error: '' }; fromEmail = false; save(); try { if (store) store.removeItem(key); } catch (x) { /* fine */ } render(true); }
      else if (act === 'change-nation') { setNation(nation === 'sc' ? 'ew' : 'sc'); var q = el.querySelector('.aq-q'); if (q && q.focus) q.focus(); }
      else if (act === 'pdf' && fromEmail) downloadPdf();
      else if (act === 'pdf') { gate.open = true; render(false); var inp = el.querySelector('.aq-input'); if (inp && inp.focus) inp.focus(); }
      else if (act === 'pdf-again') downloadPdf();
    });

    el.addEventListener('change', function (e) {
      if (e.target && e.target.name === 'nation-' + id) setNation(e.target.value);
    });

    el.addEventListener('submit', function (e) {
      var form = e.target; if (!form || form.getAttribute('data-act') !== 'gate') return;
      e.preventDefault();
      var email = (form.elements.email.value || '').trim();
      var marketing = !!form.elements.marketing.checked;
      if (!validEmail(email)) {
        gate.error = 'Enter a valid email address to download your PDF.';
        render(false);
        var inp = el.querySelector('.aq-input'); if (inp) { inp.value = email; if (inp.focus) inp.focus(); }
        var box = el.querySelector('input[name="marketing"]'); if (box) box.checked = marketing;
        return;
      }
      gate.error = ''; gate.sent = true;
      try { if (store) store.setItem('br-audit-email', email); } catch (x) { /* fine */ }
      var sc = score(qs, state.answers);
      track('audit_download_request', { section: id, nation: nation, marketing_opt_in: marketing });
      gate.emailed = false;
      var pending = submitLead({ email: email, marketing: marketing, section: id, nation: nation, pct: sc.pct, answers: answerCodes(qs, state.answers), page: win.location.pathname, userAgent: (win.navigator && win.navigator.userAgent) || '' }, env.fetch);
      Promise.resolve(pending).then(function (emailed) { if (emailed && gate.sent) { gate.emailed = true; render(false); } }, function () { /* the PDF is enough */ });
      downloadPdf();
      render(false);
    });

    render(false);
    return { setNation: setNation, state: function () { return state; } };
  }

  var API = {
    data: DATA, resolve: resolve, fill: fill, questionsFor: questionsFor, mockQuestions: mockQuestions, score: score, band: band,
    elementImpact: elementImpact, priorities: priorities, sectionBreakdown: sectionBreakdown, ratingNote: ratingNote, displayNote: displayNote,
    reportModel: reportModel, validEmail: validEmail, leadPayload: leadPayload, auditRequest: auditRequest, answerCodes: answerCodes,
    questionsKey: questionsKey, encodeResult: encodeResult, decodeResult: decodeResult, submitLead: submitLead, mount: mount, bindMenu: bindMenu
  };
  if (typeof module === 'object' && module.exports) module.exports = API;
  else root.BRAudit = API;

  if (typeof document !== 'undefined' && root.document === document && !root.BR_AUDIT_MANUAL) {
    var start = function () {
      /* The mobile menu is bound by the shared footer script, as on every other page. */
      var el = document.getElementById('br-audit');
      if (el) mount(el);
    };
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
  }
})(typeof self !== 'undefined' ? self : this);
