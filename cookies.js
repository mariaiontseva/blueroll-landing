/* Analytics and the cookie notice. Google Analytics, Hotjar (Contentsquare) and Mixpanel work for everyone who has not turned them off;
   a service that is off is never requested and its cookies are removed. The page keeps its own gtag() calls: they only queue. */
(function () {
  'use strict';
  /* Our own links that carry no UTM tags get them here, before Google Analytics and Mixpanel read the address,
     so these visits stop counting as Direct. Pins link with ?sheet= (the Pinterest app often sends no referrer);
     cold letters link to a page with ?src=email (the campaign is the letter's ?t=, else the page: partners, fire-partners...). */
  try {
    var u = new URL(location.href), p = u.searchParams, tag = null;
    if (!p.has('utm_source')) {
      if (p.has('sheet')) tag = ['pinterest', 'social', 'pins'];
      else if (p.get('src') === 'email') {
        var pg = u.pathname.replace(/^\/|\.html$/g, '').replace(/\//g, '_') || 'home';
        tag = ['outreach', 'email', (p.get('t') || (pg === 'r' ? 'rating_page' : pg)).replace(/[^a-z0-9_-]/gi, '').slice(0, 40)];
      }
    }
    if (tag) {
      p.set('utm_source', tag[0]); p.set('utm_medium', tag[1]); p.set('utm_campaign', tag[2]);
      history.replaceState(history.state, '', u.toString());
    }
  } catch (e) { /* old browser: the visit stays untagged */ }
  var GA = 'G-ZFY0GPZYYQ', HOTJAR = 'https://t.contentsquare.net/uxa/f84aff336d942.js', KEY = 'br_cookies';
  var state = { ok: 0, ga: 1, hj: 1, mp: 1 };
  var DOMAIN = /(^|\.)blueroll\.app$/.test(location.hostname) ? '; domain=.blueroll.app; secure' : '';
  function setCookie(n, v, days) { document.cookie = n + '=' + v + '; path=/; samesite=lax; max-age=' + Math.round(days * 86400) + DOMAIN; }
  function getCookie(n) { var m = document.cookie.match('(?:^|; )' + n + '=([^;]*)'); return m ? m[1] : ''; }
  /* The choice holds for blueroll.app and help.blueroll.app together: a cookie carries it between them, the later choice wins. */
  function read(o) { if (!o || (o.ok || 0) < state.ok) return; state.ok = o.ok || 0; state.ga = o.ga === 0 ? 0 : 1; state.hj = o.hj === 0 ? 0 : 1; state.mp = o.mp === 0 ? 0 : 1; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* nothing to remember */ } setCookie(KEY, [state.ok, state.ga, state.hj, state.mp].join('.'), 365); }
  try { read(JSON.parse(localStorage.getItem(KEY) || 'null')); } catch (e) { /* storage blocked: defaults */ }
  var both = getCookie(KEY).split('.').map(Number); if (both.length === 4 && both[0]) read({ ok: both[0], ga: both[1], hj: both[2], mp: both[3] });
  if (state.ok) save();

  function add(src) { var s = document.createElement('script'); s.src = src; s.async = true; (document.head || document.documentElement).appendChild(s); }
  function forget(match) {
    var host = location.hostname, domains = ['', host, '.' + host, '.' + host.split('.').slice(-2).join('.')];
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim(); if (!match.test(n)) return;
      domains.forEach(function (d) { document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + (d ? '; domain=' + d : ''); });
    });
  }
  window['ga-disable-' + GA] = !state.ga;
  var me = document.currentScript;   /* pages that never had Google Analytics load this file with data-no-ga */
  /* copies of the site opened on a computer (localhost) count nothing: only blueroll.app sends visits */
  if (!state.ga) forget(/^_ga/); else if (DOMAIN && !(me && me.hasAttribute('data-no-ga'))) add('https://www.googletagmanager.com/gtag/js?id=' + GA);
  if (!state.hj) forget(/^_cs_/);
  /* pages that record with Hotjar say so with <meta name="br-hotjar">; the tag waits for the page, as the old deferred one did */
  function hotjar() { if (!state.hj || !document.querySelector('meta[name="br-hotjar"]')) return; add(HOTJAR); }
  function mask() { document.querySelectorAll('input, textarea, select').forEach(function (e) { e.setAttribute('data-cs-mask', ''); }); }

  /* ---------------------------------------------------------------- Mixpanel: the path from a visit to a trial.
     A few named events sent straight to its EU address, no library. The id lives in a cookie on .blueroll.app so that sign-up on
     app.blueroll.app continues the same path (src/lib/funnel.ts there); br_mp_off tells the app that this person turned it off. */
  var MP = 'cfdf173f8ff2dd4e11cb846b67d04b6b', mp = null;
  function uid() { return window.crypto && crypto.randomUUID ? crypto.randomUUID() : 'x' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12); }
  function host(u) { try { return u ? new URL(u).hostname.replace(/^www\./, '') : ''; } catch (e) { return ''; } }
  function mixpanel() {
    if (!state.mp || !DOMAIN && !window.__MP_TEST__ || navigator.webdriver && !window.__MP_TEST__) return;
    var q = new URLSearchParams(location.search), from = host(document.referrer), own = /(^|\.)blueroll\.app$/.test(from);
    var utm = {}; ['utm_source', 'utm_medium', 'utm_campaign'].forEach(function (k) { var v = q.get(k); if (v) utm[k] = v.slice(0, 80); });
    var page = location.pathname.replace(/index\.html$/, ''), saved = null;
    try { saved = JSON.parse(decodeURIComponent(getCookie('br_mp'))); } catch (e) { /* none yet */ }
    if (!saved || !saved.id) saved = { id: uid(), p: page.slice(0, 80), r: own ? '' : from.slice(0, 60), s: utm.utm_source || '', c: utm.utm_campaign || '', t: Math.round(Date.now() / 1000) };
    setCookie('br_mp', encodeURIComponent(JSON.stringify(saved)), 365);
    mp = function (event, props) {
      var d = { token: MP, time: Math.round(Date.now() / 1000), $insert_id: uid(), $device_id: saved.id, distinct_id: '$device:' + saved.id,
        page: page, came_from: own ? '(our site)' : from || '(direct)', first_page: saved.p, first_came_from: saved.r || '(direct)', first_source: saved.s, first_campaign: saved.c,
        device: matchMedia('(max-width: 760px)').matches ? 'phone' : 'computer', language: navigator.language || '' };
      for (var k in utm) d[k] = utm[k]; for (k in props || {}) d[k] = props[k];
      try { fetch('https://api-eu.mixpanel.com/track?ip=1', { method: 'POST', keepalive: true, body: new URLSearchParams({ data: JSON.stringify([{ event: event, properties: d }]) }) }).catch(function () { /* never in the way */ }); } catch (e) { /* never in the way */ }
    };
    var ss = { get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) { /* counts this page only */ } } };
    if (!ss.get('br_mp_visit')) { ss.set('br_mp_visit', '1'); mp('Site visit'); }
    mp('Page view');
    /* seconds on the site in this visit, only while the page is in front of the person */
    var sec = +ss.get('br_mp_sec') || 0, tick = setInterval(function () {
      if (document.visibilityState !== 'visible') return; ss.set('br_mp_sec', String(++sec));
      if (sec === 10) mp('Stayed 10 seconds'); if (sec === 30) mp('Stayed 30 seconds'); if (sec >= 30) clearInterval(tick);
    }, 1000);
    if (sec >= 30) clearInterval(tick);
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[href]'); if (!a || !/^https:\/\/app\.blueroll\.app(\/|$)/i.test(a.href)) return;
      if (new URL(a.href).pathname === '/login' || /^\s*sign in\s*$/i.test(a.textContent || '')) return;
      var b = a.closest('[data-cta-location],[data-cta]');
      mp('Start free clicked', { button: (b && (b.getAttribute('data-cta-location') || b.getAttribute('data-cta'))) || (a.closest('header') ? 'header' : a.closest('footer') ? 'footer' : 'page') });
    }, true);
  }
  if (!state.mp) { forget(/^br_mp$/); setCookie('br_mp_off', '1', 365); }
  window.brCookies = { hotjar: !!state.hj, open: function () { panel(); } };

  /* ---------------------------------------------------------------- the notice */
  var F = 'Geist,Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif';
  var CSS = '#br-ck{position:fixed;z-index:70;left:20px;bottom:20px;box-sizing:border-box;max-width:calc(100vw - 24px);color:#15171b;font-family:' + F + ';-webkit-font-smoothing:antialiased;text-align:left;background:#fff;border:1px solid rgba(21,23,27,.07);box-shadow:0 1px 2px rgba(20,28,38,.05),0 12px 32px -8px rgba(20,28,38,.20);opacity:0;transform:translateY(10px);transition:opacity .28s ease,transform .38s cubic-bezier(.2,.8,.25,1)}' +
    '#br-ck.in{opacity:1;transform:none}#br-ck *{box-sizing:border-box}#br-ck p,#br-ck h2{margin:0;padding:0;border:0}' +
    /* the notice: one quiet line */
    '#br-ck.n{display:flex;align-items:center;gap:14px;padding:6px 6px 6px 18px;border-radius:999px}#br-ck.n p{font-size:14px;line-height:1.35;color:#3d434b;letter-spacing:-.008em}' +
    '#br-ck .lk{display:inline;padding:0;border:0;background:none;color:#15171b;font:500 14px/1.35 ' + F + ';letter-spacing:-.008em;text-decoration:underline;text-decoration-color:rgba(21,23,27,.3);text-decoration-thickness:1px;text-underline-offset:3px;cursor:pointer;white-space:nowrap}#br-ck .lk:hover{text-decoration-color:#15171b}' +
    '#br-ck .bt{flex:none;height:38px;padding:0 18px;border:0;border-radius:999px;background:#15171b;color:#fff;font:600 14px/1 ' + F + ';letter-spacing:-.01em;cursor:pointer;transition:background-color .15s}#br-ck .bt:hover{background:#2c3038}' +
    /* settings */
    '#br-ck.p{width:336px;padding:20px 20px 18px;border-radius:20px;background:#fff}#br-ck h2{font:700 17px/1.2 ' + F + ';letter-spacing:-.025em;color:#15171b;margin:0 0 8px}' +
    '#br-ck label{display:grid;grid-template-columns:1fr 40px;gap:16px;align-items:center;margin:0;padding:12px 0;cursor:pointer}#br-ck label+label{border-top:1px solid #eef0f2}#br-ck label b{display:block;font:600 15px/1.25 ' + F + ';letter-spacing:-.015em;color:#15171b}#br-ck label span span{display:block;font-size:13.5px;line-height:1.38;color:#676d76;margin-top:2px}' +
    '#br-ck input{appearance:none;-webkit-appearance:none;width:40px;height:24px;margin:0;padding:0;border:0;border-radius:12px;background:#cdd2d8;position:relative;cursor:pointer;transition:background-color .18s}#br-ck input::after{content:"";position:absolute;left:2px;top:2px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.2);transition:transform .18s}#br-ck input:checked{background:#1f9d63}#br-ck input:checked::after{transform:translateX(16px)}' +
    '#br-ck .ft{display:flex;align-items:center;justify-content:space-between;margin-top:10px}#br-ck .pv{font-size:13.5px;color:#676d76;text-decoration:underline;text-decoration-color:rgba(21,23,27,.22);text-underline-offset:3px}' +
    '#br-ck button:focus-visible,#br-ck input:focus-visible,#br-ck a:focus-visible{outline:3px solid #2b7cff;outline-offset:2px}' +
    '@media(max-width:620px){#br-ck{left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));max-width:none}#br-ck.n{border-radius:20px;justify-content:space-between;padding:8px 8px 8px 16px}#br-ck .bt{height:44px}#br-ck.p{width:auto}}' +
    '@media(prefers-reduced-motion:reduce){#br-ck{transition:none}}@media print{#br-ck{display:none}}';
  var el = null, timer = 0;
  function shell(kind, html, label) {
    if (!document.getElementById('br-ck-css')) { var st = document.createElement('style'); st.id = 'br-ck-css'; st.textContent = CSS; document.head.appendChild(st); }
    if (!el) { el = document.createElement('section'); el.id = 'br-ck'; document.body.appendChild(el); void el.offsetWidth; }
    clearTimeout(timer); el.className = kind; el.setAttribute('aria-label', label); el.innerHTML = html; requestAnimationFrame(function () { requestAnimationFrame(function () { if (el) el.classList.add('in'); }); });
  }
  function close() { clearTimeout(timer); var e = el; el = null; if (!e) return; e.classList.remove('in'); setTimeout(function () { e.remove(); }, 600); }
  function notice() {
    if (el || state.ok) return;   /* the settings are already open, or were just saved */
    shell('n', '<p>We use cookies to make this site better. <button type="button" class="lk">Cookie settings</button></p><button type="button" class="bt">OK</button>', 'Cookies');
    el.querySelector('.lk').onclick = panel;
    el.querySelector('.bt').onclick = function () { state.ok = Date.now(); save(); close(); };
    timer = setTimeout(function () { try { sessionStorage.setItem(KEY, '1'); } catch (e) { /* shows again */ } close(); }, 25000);
  }
  function panel() {
    shell('p', '<h2>Cookie settings</h2><label><span><b>Google Analytics</b><span>Which pages are visited and how people find us.</span></span><input type="checkbox" name="ga"></label>' +
      '<label><span><b>Hotjar</b><span>How pages are used, including recordings of clicks and scrolling. What you type is hidden.</span></span><input type="checkbox" name="hj"></label>' +
      '<label><span><b>Mixpanel</b><span>The steps people take from a visit to a trial.</span></span><input type="checkbox" name="mp"></label>' +
      '<div class="ft"><a class="pv" href="https://blueroll.app/privacy.html#cookies">Privacy policy</a><button type="button" class="bt">Save</button></div>', 'Cookie settings');
    var ga = el.querySelector('[name=ga]'), hj = el.querySelector('[name=hj]'), mx = el.querySelector('[name=mp]'); ga.checked = !!state.ga; hj.checked = !!state.hj; mx.checked = !!state.mp;
    el.querySelector('.bt').onclick = function () {
      var key = function () { return '' + state.ga + state.hj + state.mp; }, was = key(); state.ga = ga.checked ? 1 : 0; state.hj = hj.checked ? 1 : 0; state.mp = mx.checked ? 1 : 0; state.ok = Date.now(); save();
      if (!state.ga) { window['ga-disable-' + GA] = true; forget(/^_ga/); } if (!state.hj) forget(/^_cs_/);
      if (!state.mp) { forget(/^br_mp$/); setCookie('br_mp_off', '1', 365); } else forget(/^br_mp_off$/);
      close(); if (was !== key()) location.reload();   /* a running script stops only with the page */
    };
    ga.focus({ preventScroll: true });
  }
  function ready() {
    if (state.hj) mask();
    hotjar();
    var inside = /^\/(?:ny-)?(?:db|email|email-tracker|letter-tool|letter-tracker|fsa|pitch)\.html$/.test(location.pathname), seen = 0;
    if (!inside) mixpanel();
    document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('[data-cookies]'); if (a) { e.preventDefault(); panel(); } });
    if (location.hash === '#cookie-settings') { panel(); return; }
    try { seen = sessionStorage.getItem(KEY); } catch (e) { /* not stored */ }
    if (!state.ok && !seen && !inside) setTimeout(notice, 1800);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();
})();
