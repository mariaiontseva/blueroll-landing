/* Analytics and the cookie notice. Google Analytics and Hotjar (Contentsquare) load for everyone who has not turned them off;
   a service that is off is never requested and its cookies are removed. The page keeps its own gtag() calls: they only queue. */
(function () {
  'use strict';
  var GA = 'G-ZFY0GPZYYQ', HOTJAR = 'https://t.contentsquare.net/uxa/f84aff336d942.js', KEY = 'br_cookies';
  var state = { ok: 0, ga: 1, hj: 1 };
  try { var saved = JSON.parse(localStorage.getItem(KEY) || 'null'); if (saved) { state.ok = saved.ok || 0; state.ga = saved.ga === 0 ? 0 : 1; state.hj = saved.hj === 0 ? 0 : 1; } } catch (e) { /* storage blocked: defaults */ }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* nothing to remember */ } }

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
  if (!state.ga) forget(/^_ga/); else if (!(me && me.hasAttribute('data-no-ga'))) add('https://www.googletagmanager.com/gtag/js?id=' + GA);
  if (!state.hj) forget(/^_cs_/);
  /* pages that record with Hotjar say so with <meta name="br-hotjar">; the tag waits for the page, as the old deferred one did */
  function hotjar() { if (!state.hj || !document.querySelector('meta[name="br-hotjar"]')) return; add(HOTJAR); }
  function mask() { document.querySelectorAll('input, textarea, select').forEach(function (e) { e.setAttribute('data-cs-mask', ''); }); }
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
      '<div class="ft"><a class="pv" href="/privacy.html#cookies">Privacy policy</a><button type="button" class="bt">Save</button></div>', 'Cookie settings');
    var ga = el.querySelector('[name=ga]'), hj = el.querySelector('[name=hj]'); ga.checked = !!state.ga; hj.checked = !!state.hj;
    el.querySelector('.bt').onclick = function () {
      var was = state.ga + '' + state.hj; state.ga = ga.checked ? 1 : 0; state.hj = hj.checked ? 1 : 0; state.ok = Date.now(); save();
      if (!state.ga) { window['ga-disable-' + GA] = true; forget(/^_ga/); } if (!state.hj) forget(/^_cs_/);
      close(); if (was !== state.ga + '' + state.hj) location.reload();   /* a running script stops only with the page */
    };
    ga.focus({ preventScroll: true });
  }
  function ready() {
    if (state.hj) mask();
    hotjar();
    document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('[data-cookies]'); if (a) { e.preventDefault(); panel(); } });
    if (location.hash === '#cookie-settings') { panel(); return; }
    var inside = /^\/(?:ny-)?(?:db|email|email-tracker|letter-tool|letter-tracker|fsa|pitch)\.html$/.test(location.pathname), seen = 0;
    try { seen = sessionStorage.getItem(KEY); } catch (e) { /* not stored */ }
    if (!state.ok && !seen && !inside) setTimeout(notice, 1800);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready); else ready();
})();
