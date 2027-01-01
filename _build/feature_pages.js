/* The two moving first screens. LANG: checklists in eight languages. CHAT: one check filled in on WhatsApp. */
(function () {
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var q = function (s, r) { return (r || document).querySelector(s); }, qa = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  function seen(el, on) {
    if (!('IntersectionObserver' in window)) { on(true); return; }
    new IntersectionObserver(function (es) { on(es[es.length - 1].isIntersecting); }, { threshold: .25 }).observe(el);
  }

  /* ---------- languages ---------- */
  var langs = q('.f-langs');
  if (langs) (function () {
    var data = JSON.parse(q('#f-lang').textContent), btns = qa('button', langs), imgs = qa('.f-shots img'), scr = q('.f-app');
    var rows = qa('.f-row', scr), title = q('.f-top b', scr), bar = q('.f-prog i i', scr), num = q('.f-prog span', scr), foot = q('.f-foot', scr), left = q('.f-foot span:last-child', scr);
    var cur = btns[0].dataset.l, auto = !still, on = false, timer = 0;
    function count() {
      var n = rows.filter(function (r) { return r.classList.contains('is-done'); }).length, t = rows.length;
      num.textContent = n + '/' + t; bar.style.width = 100 * n / t + '%';
      foot.classList.toggle('is-ready', n === t);
      left.textContent = n === t ? 'Complete check' : (t - n) + (t - n === 1 ? ' item left' : ' items left');
      return n;
    }
    function tick(r, v) { r.classList.toggle('is-done', v); r.setAttribute('aria-pressed', r.classList.contains('is-done')); }
    function show(l) {
      cur = l;
      btns.forEach(function (b) { var me = b.dataset.l === l; b.setAttribute('aria-pressed', me); if (me && langs.scrollWidth > langs.clientWidth) langs.scrollTo({ left: b.offsetLeft - langs.clientWidth / 2 + b.offsetWidth / 2, behavior: still ? 'auto' : 'smooth' }); });
      imgs.forEach(function (i) { if (i.dataset.l === l && i.dataset.src) { i.src = i.dataset.src; delete i.dataset.src; } i.classList.toggle('is-on', i.dataset.l === l); });
      title.textContent = data[l].t; title.lang = l;
      rows.forEach(function (r, k) { var s = q('span:last-child', r); s.textContent = data[l].i[k]; tick(r, still ? k < 3 : false); });
      count();
    }
    function next() {
      clearTimeout(timer); if (!auto || !on) return;
      var r = rows.filter(function (x) { return !x.classList.contains('is-done'); })[0];
      timer = setTimeout(function () {
        if (r) { tick(r, true); count(); next(); return; }
        var k = btns.findIndex(function (b) { return b.dataset.l === cur; });
        show(btns[(k + 1) % btns.length].dataset.l); next();
      }, r ? (r === rows[0] ? 900 : 480) : 1500);
    }
    btns.forEach(function (b) { b.addEventListener('click', function () { auto = false; clearTimeout(timer); show(b.dataset.l); }); });
    rows.forEach(function (r) { r.addEventListener('click', function () { auto = false; clearTimeout(timer); tick(r, !r.classList.contains('is-done')); count(); }); });
    show(cur);
    seen(q('.f-stage'), function (v) { on = v; if (v) next(); else clearTimeout(timer); });
    addEventListener('load', function () { setTimeout(function () { imgs.forEach(function (i) { if (i.dataset.src) { i.src = i.dataset.src; delete i.dataset.src; } }); }, 600); });
  })();

  /* ---------- type your own check ---------- */
  var tr = q('.f-try');
  if (tr) (function () {
    var own = q('#f-own'), en = q('#f-en'), row = q('.f-try-out .f-row', tr), out = q('span:last-child', row);
    function put() { out.textContent = [own.value.trim(), en.value.trim()].filter(Boolean).join(' ') || 'Your check'; }
    own.addEventListener('input', put); en.addEventListener('input', put);
    row.addEventListener('click', function () { row.classList.toggle('is-done'); row.setAttribute('aria-pressed', row.classList.contains('is-done')); });
  })();

  /* ---------- one check on WhatsApp ---------- */
  var wa = q('.f-wa');
  if (wa) (function () {
    var log = q('.f-log', wa), form = q('.f-form', wa), imgs = qa('.f-shots img'), again = q('.f-again');
    var first = log.innerHTML, auto = !still, on = false, run = 0, wait = null, step = 0, keys = false, reply = 0;
    function el(html) { var d = document.createElement('div'); d.innerHTML = html; return d.firstElementChild; }
    function say(html, me) { var m = el('<div class="f-msg is-in' + (me ? ' is-me' : '') + '">' + html + '</div>'); log.append(m); log.scrollTo({ top: log.scrollHeight, behavior: still ? 'auto' : 'smooth' }); return m; }
    function clock(t) { return '<time>' + t + '</time>'; }
    function later(ms, f) { var me = run; setTimeout(function () { if (me === run) f(); }, still ? 0 : ms); }
    /* the one thing to press next: pressed by the visitor, or by itself while the page is only being watched */
    function press(b, ms, f) {
      b.classList.add('is-hint'); if (keys) b.focus({ preventScroll: true });
      wait = { b: b, ms: ms, f: function (e) {
        if (e) { keys = e.detail === 0; auto = false; label(); }
        wait = null; b.classList.remove('is-hint'); f();
      } };
      b.onclick = function (e) { if (wait && wait.b === b) wait.f(e); }; arm();
    }
    function arm() { clearTimeout(reply); if (auto && on && wait) reply = setTimeout(function () { if (auto && on && wait) wait.f(); }, wait.ms); }
    function off(b) { b.disabled = true; }
    function sheet(head, body, btn) {
      form.innerHTML = '<div class="f-form-h">' + head + '</div><div class="f-form-b">' + body + '</div><div class="f-hold"><button type="button" class="f-send">' + btn + '</button></div>';
      wa.classList.add('is-open'); return q('.f-send', form);
    }
    function shut() { wa.classList.remove('is-open'); }
    function shot(n) { imgs.forEach(function (i, k) { i.classList.toggle('is-on', k === n); }); }
    function label() { again.textContent = step === 9 ? 'Play it again' : auto ? 'Stop, I’ll tap it myself' : 'Start from the beginning'; }

    function start() {
      run++; clearTimeout(reply); wait = null; step = 0; shut(); shot(0); log.innerHTML = first; label();
      var b = q('button', log); b.disabled = false;
      press(b, 2600, function () {
        off(b); say('Show checks' + clock('10:12'), 1);
        later(700, list);
      });
    }
    function list() {
      var m = say('<p><b>📋 Kitchen · Harbour Kitchen, 1 of 5 done</b></p><p>🟠 Fridge &amp; freezer temperatures, due 10:30</p><p>⚪ Hot holding, due 14:00</p><p>⚪ Cooling record, due 16:00</p><p>⚪ Closing checks, due 22:00</p><p>✅ Opening checks, 09:12 Leo Hart</p><p class="f-ft">Forms open on your phone</p>' + clock('10:12') + '<button type="button">Choose a check</button>'), b = q('button', m);
      press(b, 2600, function () {
        var send = sheet('Choose a check', '<button type="button" class="f-pick"><span>Fridge &amp; freezer temperatures<small>🟠 Due 10:30, due soon</small></span><i></i></button>' +
          [['Hot holding', 'Due 14:00'], ['Cooling record', 'Due 16:00'], ['Closing checks', 'Due 22:00']].map(function (r) { return '<div class="f-pick"><span>' + r[0] + '<small>⚪ ' + r[1] + '</small></span><i></i></div>'; }).join(''), 'Send');
        var pick = q('.f-pick', form); send.disabled = true; send.style.opacity = .45;
        press(pick, 1300, function () {
          pick.classList.add('is-on'); send.disabled = false; send.style.opacity = '';
          press(send, 900, function () { off(b); shut(); say('Fridge &amp; freezer temperatures' + clock('10:13'), 1); later(800, fill); });
        });
      });
    }
    function fill() {
      var m = say('<p>Fridge &amp; freezer temperatures</p>' + clock('10:13') + '<button type="button">Fill in</button>'), b = q('button', m);
      press(b, 1700, function () {
        var f = [['Fridge 1', '0–5 °C', '9'], ['Fridge 2', '0–5 °C', '3.5'], ['Freezer 1', '-25 to -18 °C', '-20'], ['Walk-in chiller', '0–5 °C', '2']];
        var send = sheet('Fridge &amp; freezer temperatures', f.map(function (x) { return '<div class="f-fld"><small>' + x[0] + ' (' + x[1] + ')</small><span></span></div>'; }).join(''), 'Submit');
        send.disabled = true; send.style.opacity = .45;
        var put = qa('.f-fld span', form);
        f.forEach(function (x, k) { later(650 + k * 480, function () { put[k].textContent = x[2]; }); });
        later(650 + 4 * 480, function () {
          send.disabled = false; send.style.opacity = '';
          press(send, 900, function () { off(b); shut(); say('Response sent' + clock('10:14'), 1); shot(1); later(1500, fix); });
        });
      });
    }
    function fix() {
      var m = say('<p>Fridge 1 is out of range. Tell us what you did.</p>' + clock('10:14') + '<button type="button">Add action</button>'), b = q('button', m);
      press(b, 2200, function () {
        var send = sheet('Corrective action', '<div><b>Fridge 1</b><br>9 °C (limit 0–5 °C)</div><div>What did you do?</div>' +
          ['Moved food to another fridge', 'Adjusted thermostat, recheck', 'Discarded food', 'Called engineer', 'Other'].map(function (t) { return '<button type="button" class="f-pick"><span>' + t + '</span><i></i></button>'; }).join(''), 'Submit');
        var picks = qa('.f-pick', form); send.disabled = true; send.style.opacity = .45;
        function chosen(p) { picks.forEach(function (x) { x.classList.toggle('is-on', x === p); }); }
        press(picks[0], 1500, function () { chosen(picks[0]); ready(); });
        picks.slice(1).forEach(function (p) { p.onclick = function (e) { chosen(p); if (wait && wait.b === picks[0]) { picks[0].classList.remove('is-hint'); wait = null; keys = e.detail === 0; auto = false; label(); ready(); } }; });
        function ready() {
          picks[0].onclick = function () { chosen(picks[0]); };
          send.disabled = false; send.style.opacity = '';
          press(send, 900, function () {
            off(b); shut(); say('Response sent' + clock('10:15'), 1);
            later(800, function () { say('Thanks, your manager has been told.' + clock('10:15')); step = 9; label(); if (auto) { later(6000, function () { if (auto) start(); }); } });
          });
        }
      });
    }
    again.addEventListener('click', function () { if (step === 9) { auto = !still; } else if (auto) auto = false; start(); });
    again.hidden = false; start();
    seen(q('.f-stage'), function (v) { on = v; if (v) arm(); else clearTimeout(reply); });
  })();
})();
