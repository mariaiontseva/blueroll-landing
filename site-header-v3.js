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
