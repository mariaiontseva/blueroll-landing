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
  var CSS = '#br-ck{position:fixed;z-index:70;left:24px;bottom:0;width:304px;max-width:calc(100vw - 24px);box-sizing:border-box;padding:19px 20px 24px;background:#fff;color:#15171b;font-family:Geist,Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased;text-align:left;box-shadow:0 0 0 .5px rgba(21,23,27,.14),0 -14px 40px -14px rgba(20,28,38,.26);transform:translateY(105%);transition:transform .55s cubic-bezier(.2,.8,.25,1)}' +
    '#br-ck.in{transform:none}#br-ck *{box-sizing:border-box}#br-ck::before{content:"";position:absolute;left:0;right:0;top:-2px;height:4px;background:radial-gradient(circle at 6px 2px,transparent 0 1.6px,#fff 1.7px) 0 0/12px 4px}#br-ck::after{content:"";position:absolute;left:0;bottom:11px;width:13px;height:6px;background:#15171b}' +
    '#br-ck p{margin:0;font-size:14.5px;line-height:1.42;color:#434952;letter-spacing:-.005em}#br-ck h2{margin:0 0 12px;padding:0;font-size:19px;font-weight:800;letter-spacing:-.035em;line-height:1.15;color:#15171b}' +
    '#br-ck .lk{padding:0;border:0;background:none;color:#434952;font:inherit;text-decoration:underline;text-underline-offset:2px;cursor:pointer}#br-ck .lk:hover{color:#15171b}' +
    '#br-ck .bt{display:block;width:100%;min-height:44px;margin-top:13px;border:0;border-radius:11px;background:#fff;box-shadow:inset 0 0 0 1.5px #15171b;color:#15171b;font:600 15px/1 Geist,Inter,-apple-system,sans-serif;letter-spacing:-.01em;cursor:pointer}#br-ck .bt:hover{background:#f1f3f5}' +
    '#br-ck label{display:grid;grid-template-columns:1fr 44px;gap:14px;align-items:center;padding:11px 0;border-top:1px solid #e9ecef;cursor:pointer}#br-ck label b{display:block;font-size:15px;font-weight:700;letter-spacing:-.015em;color:#15171b}#br-ck label span{display:block;font-size:13.5px;line-height:1.36;color:#5c626b;margin-top:1px}' +
    '#br-ck input{appearance:none;-webkit-appearance:none;width:44px;height:26px;margin:0;border-radius:13px;background:#c6ccd2;position:relative;cursor:pointer;transition:background-color .15s}#br-ck input::after{content:"";position:absolute;left:3px;top:3px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 2px rgba(0,0,0,.25);transition:transform .15s}#br-ck input:checked{background:#157f49}#br-ck input:checked::after{transform:translateX(18px)}' +
    '#br-ck button:focus-visible,#br-ck input:focus-visible{outline:3px solid #2b7cff;outline-offset:2px}#br-ck .pv{display:inline-block;margin-top:10px;font-size:13.5px;color:#5c626b;text-decoration:underline;text-underline-offset:2px}' +
    '@media(max-width:620px){#br-ck{left:12px;right:12px;width:auto;max-width:none;padding:15px 16px 18px}#br-ck .bt{margin-top:11px}}@media(prefers-reduced-motion:reduce){#br-ck{transition:none}}@media print{#br-ck{display:none}}';
  var el = null, timer = 0;
  function shell(html, label) {
    if (!document.getElementById('br-ck-css')) { var st = document.createElement('style'); st.id = 'br-ck-css'; st.textContent = CSS; document.head.appendChild(st); }
    if (!el) { el = document.createElement('section'); el.id = 'br-ck'; document.body.appendChild(el); void el.offsetWidth; }
    clearTimeout(timer); el.setAttribute('aria-label', label); el.innerHTML = html; requestAnimationFrame(function () { if (el) el.classList.add('in'); });
  }
  function close() { clearTimeout(timer); var e = el; el = null; if (!e) return; e.classList.remove('in'); setTimeout(function () { e.remove(); }, 600); }
  function notice() {
    shell('<p>We use cookies to see how this site is used and make it better. <button type="button" class="lk">Cookie settings</button></p><button type="button" class="bt">OK</button>', 'Cookies');
    el.querySelector('.lk').onclick = panel;
    el.querySelector('.bt').onclick = function () { state.ok = Date.now(); save(); close(); };
    timer = setTimeout(function () { try { sessionStorage.setItem(KEY, '1'); } catch (e) { /* shows again */ } close(); }, 25000);
  }
  function panel() {
    shell('<h2>Cookie settings</h2><label><span><b>Google Analytics</b><span>Which pages are visited and how people find us.</span></span><input type="checkbox" name="ga"></label>' +
      '<label><span><b>Hotjar</b><span>How pages are used, including recordings of clicks and scrolling. What you type is hidden.</span></span><input type="checkbox" name="hj"></label>' +
      '<button type="button" class="bt">Save</button><a class="pv" href="/privacy.html#cookies">Privacy policy</a>', 'Cookie settings');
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
