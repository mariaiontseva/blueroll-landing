import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import test from 'node:test';
import { buildAll, buildData, REDIRECTS } from './build-audit-pages.mjs';

const require = createRequire(import.meta.url);
const { JSDOM } = require('jsdom');
const root = new URL('../', import.meta.url);
const read = (f) => readFileSync(new URL(f, root), 'utf8');
const DATA = require('../audit/audit-data.js');
const A = require('../audit/audit.js');
const PDF = require('../audit/audit-pdf.js');

const AUDIT_FILES = ['audit/audit-data.js', 'audit/audit.js', 'audit/audit-pdf.js', 'audit/audit.css', ...Object.keys(buildAll())];
const OLD_URLS = ['audit/index.html', 'audit/documents.html', 'audit/allergens.html', 'audit/cross-contamination.html', 'audit/staff-training.html', 'audit/cleanliness.html'];
const answerAll = (qs, pick) => Object.fromEntries(qs.map((q, i) => [q.id, typeof pick === 'function' ? pick(q, i) : pick]));

test('seven SFBB sections with 10 to 12 complete questions each', () => {
  assert.deepEqual(DATA.sections.map((s) => s.id), ['cross-contamination', 'cleaning', 'chilling', 'cooking', 'management', 'allergens', 'documents']);
  const ids = new Set();
  for (const s of DATA.sections) {
    assert.ok(s.questions.length >= 10 && s.questions.length <= 12, s.id + ' has ' + s.questions.length);
    for (const q of s.questions) {
      assert.ok(!ids.has(q.id), 'duplicate id ' + q.id); ids.add(q.id);
      for (const k of ['q', 'why', 'fix', 'topic']) assert.ok(q[k] && q[k].length > (k === 'topic' ? 3 : 20), q.id + ' missing ' + k);
      assert.ok([1, 2, 3].includes(q.severity), q.id + ' severity');
      assert.ok(DATA.elements[q.element], q.id + ' element');
      assert.ok(['law', 'guidance', 'good'].includes(q.basis), q.id + ' basis');
      for (const nation of ['ew', 'sc']) {
        assert.ok(q.src[nation] && q.src[nation].length, q.id + ' needs a ' + nation + ' source');
        for (const [key, ref] of q.src[nation]) { assert.ok(DATA.sources[key], q.id + ' unknown source ' + key); assert.ok(ref.length > 3, q.id + ' empty reference'); }
      }
      if (q.sc) for (const k of Object.keys(q.sc)) assert.ok(['q', 'why', 'fix', 'basis'].includes(k), q.id + ' unknown Scotland override ' + k);
    }
  }
  for (const s of Object.values(DATA.sources)) assert.match(s.url, /^https:\/\/(www\.gov\.uk|www\.foodstandards\.gov\.scot)\//);
});

test('no long dashes, no unsourced claims and no prices in any audit file', () => {
  for (const f of AUDIT_FILES) {
    const text = read(f);
    assert.doesNotMatch(text, /[\u2013\u2014]/, f + ' has a long dash');
    assert.doesNotMatch(text, /90[ -]days?|90-day|2025 guidance|March 2025/i, f + ' has an unsourced claim');
    assert.doesNotMatch(text, /£\s?\d/, f + ' mentions a price');
  }
  for (const s of DATA.sections) for (const q of s.questions) for (const n of ['ew', 'sc']) {
    const r = A.resolve(q, n);
    for (const k of ['q', 'why', 'fix']) assert.doesNotMatch(r[k], /\{\w+\}/, q.id + ' unresolved token in ' + k);
  }
});

test('scoring, bands and priorities', () => {
  const qs = A.questionsFor('cooking');
  assert.equal(A.score(qs, answerAll(qs, 'yes')).pct, 100);
  assert.equal(A.score(qs, answerAll(qs, 'no')).pct, 0);
  const half = A.score(qs, answerAll(qs, 'partly'));
  assert.equal(half.pct, 50); assert.equal(half.points, qs.length); assert.equal(half.max, qs.length * 2);
  assert.equal(A.score(qs, { [qs[0].id]: 'yes' }).answered, 1);
  assert.equal(A.band(85).id, 'good'); assert.equal(A.band(84).id, 'gaps'); assert.equal(A.band(60).id, 'gaps'); assert.equal(A.band(59).id, 'attention');

  const sev3 = qs.find((q) => q.severity === 3), sev1a = qs.filter((q) => q.severity === 1)[0], sev1b = qs.filter((q) => q.severity === 1)[1];
  const ans = answerAll(qs, 'yes');
  ans[sev3.id] = 'no'; ans[sev1a.id] = 'partly'; ans[sev1b.id] = 'no';
  const order = A.priorities(qs, ans).map((x) => x.q.id);
  assert.deepEqual(order, [sev1b.id, sev1a.id, sev3.id], 'critical first, No before Partly');
  assert.equal(A.priorities(qs, answerAll(qs, 'yes')).length, 0);
  assert.equal(A.elementImpact(qs, answerAll(qs, 'yes')), null);
  assert.equal(A.elementImpact(qs, ans).id, 'handling');
});

test('results never promise a rating and carry the estimate note', () => {
  for (const n of ['ew', 'sc']) {
    const m = A.reportModel('allergens', n, answerAll(A.questionsFor('allergens'), 'no'));
    assert.match(m.note, /estimate/); assert.match(m.note, /not an official inspection/);
    assert.doesNotMatch(JSON.stringify(m), /you will (get|achieve)|guarantee(d)? (a|your) (5|rating)/i);
  }
});

test('Scotland switch: CookSafe, 82°C reheating and FHIS', () => {
  const reheat = DATA.sections.find((s) => s.id === 'cooking').questions.find((q) => q.id === 'co-reheat');
  assert.match(A.resolve(reheat, 'sc').q, /82°C/);
  assert.doesNotMatch(A.resolve(reheat, 'ew').q, /82/);
  const all = DATA.sections.flatMap((s) => s.questions);
  for (const q of all) {
    assert.ok(A.resolve(q, 'sc').sources.some((s) => /foodstandards\.gov\.scot/.test(s.url)) || A.resolve(q, 'sc').sources.every((s) => /FSA guidance for England/.test(s.ref)), q.id + ' Scotland should cite FSS or flag FSA guidance');
    assert.doesNotMatch(A.resolve(q, 'sc').q + A.resolve(q, 'sc').fix, /SFBB diary|4-weekly review|food hygiene rating/, q.id + ' England wording in Scotland');
  }
  assert.ok(all.every((q) => !/82/.test(A.resolve(q, 'ew').q + A.resolve(q, 'ew').fix)));
  const sc = A.reportModel('cooking', 'sc', {});
  assert.match(sc.note + sc.displayNote, /FHIS|Food Hygiene Information Scheme/); assert.match(sc.displayNote, /Pass or Improvement Required/);
  assert.match(sc.system, /CookSafe/);
  const ew = A.reportModel('cooking', 'ew', {});
  assert.match(ew.displayNote, /0 to 5/); assert.match(ew.displayNote, /Wales and Northern Ireland/); assert.match(ew.system, /Safer Food, Better Business/);
  assert.match(A.resolve(DATA.sections[4].questions[0], 'sc').q, /CookSafe/);
  assert.match(A.resolve(DATA.sections[4].questions[0], 'ew').q, /SFBB/);
});

test('mock inspection has about 40 questions from every section', () => {
  const qs = A.mockQuestions();
  assert.ok(qs.length >= 38 && qs.length <= 42, 'mock has ' + qs.length);
  const sections = new Set(qs.map((q) => q.section));
  assert.equal(sections.size, DATA.sections.length);
  for (const s of DATA.sections) assert.ok(qs.filter((q) => q.section === s.id).length >= 5, s.id + ' needs at least 5 in the mock');
  const m = A.reportModel('mock', 'ew', answerAll(qs, 'partly'));
  assert.equal(m.breakdown.length, 7); assert.ok(m.breakdown.every((b) => b.score.pct === 50));
});

test('lead payload: source per section, marketing choice, no extra personal data', () => {
  assert.ok(A.validEmail('owner@cafe.co.uk')); assert.ok(!A.validEmail('owner@cafe')); assert.ok(!A.validEmail(''));
  const p = A.leadPayload({ email: ' a@b.co ', marketing: false, section: 'cooking', nation: 'sc', pct: 42, page: '/audit/cooking.html', userAgent: 'x' });
  assert.deepEqual(Object.keys(p).sort(), ['email', 'note', 'page', 'source', 'user_agent']);
  assert.equal(p.email, 'a@b.co'); assert.equal(p.source, 'self-audit:cooking'); assert.match(p.note, /marketing=no/); assert.match(p.note, /nation=scotland/); assert.match(p.note, /score=42%/);
  assert.match(A.leadPayload({ email: 'a@b.co', marketing: true, section: 'mock', nation: 'ew', pct: 1 }).note, /marketing=yes/);
});

test('result email request: answer codes per question id, no answer text, no score', () => {
  const qs = A.questionsFor('cooking');
  const answers = { [qs[0].id]: 'yes', [qs[1].id]: 'partly', [qs[2].id]: 'no', 'not-a-question': 'yes' };
  const codes = A.answerCodes(qs, answers);
  assert.deepEqual(codes, { [qs[0].id]: 'y', [qs[1].id]: 'p', [qs[2].id]: 'n' });
  const r = A.auditRequest({ email: ' a@b.co ', marketing: true, section: 'cooking', nation: 'sc', answers: codes, pct: 50, page: '/audit/cooking.html', userAgent: 'x' });
  assert.deepEqual(Object.keys(r).sort(), ['answers', 'email', 'marketing', 'nation', 'page', 'section', 'user_agent']);
  assert.equal(r.email, 'a@b.co'); assert.equal(r.nation, 'sc'); assert.equal(r.marketing, true);
  assert.equal(A.auditRequest({ email: 'a@b.co', section: 'mock', nation: 'xx' }).marketing, false);
});

test('result link fragment: round trip, and anything that does not fit is ignored', () => {
  const qs = A.questionsFor('chilling');
  const answers = answerAll(qs, (q, i) => ['yes', 'partly', 'no'][i % 3]);
  delete answers[qs[1].id];
  const frag = A.encodeResult(qs, answers, 'sc');
  const key = A.questionsKey(qs);
  assert.equal(frag, 'result=sc.' + key + '.' + frag.split('.')[2]);
  assert.match(frag.split('.')[2], /^y-n[ypn-]+$/);
  assert.equal(frag.split('.')[2].length, qs.length);
  assert.deepEqual(A.decodeResult('#' + frag, qs), { nation: 'sc', answers });
  const ys = 'y'.repeat(qs.length);
  for (const bad of ['', '#result=ew.' + key + '.' + 'y'.repeat(qs.length - 1), '#result=xx.' + key + '.' + ys, '#result=ew.' + key + '.' + '-'.repeat(qs.length), '#other',
    '#result=ew.' + ys, '#result=ew.zzz.' + ys]) assert.equal(A.decodeResult(bad, qs), null, bad);
  // A link written before a question was reordered or replaced no longer opens.
  const swapped = [qs[1], qs[0], ...qs.slice(2)];
  assert.equal(A.decodeResult('#' + A.encodeResult(swapped, answers, 'ew'), qs), null, 'reordered questions');
});

test('questionsKey: same values as the email function (drip/audit.ts questionsKey)', () => {
  assert.equal(A.questionsKey([]), 'ztntfp');
  assert.equal(A.questionsKey([{ id: 'ck-core' }, { id: 'ck-reheat' }]), '1u3sazf');
});

test('the question bank JSON for the result email is current and complete', () => {
  assert.equal(read('audit/audit-data.json'), buildData(), 'run node scripts/build-audit-pages.mjs');
  const j = JSON.parse(read('audit/audit-data.json'));
  assert.deepEqual(j, JSON.parse(JSON.stringify(DATA)));
  for (const k of ['sources', 'nations', 'elements', 'severity', 'sections']) assert.ok(j[k], k);
});

test('submitLead: function first; direct insert only if the function cannot be reached', async () => {
  const p = { email: 'o@c.co', marketing: false, section: 'cooking', nation: 'ew', pct: 10, answers: { 'ck-core': 'y' } };
  const run = async (fnResponse) => {
    const calls = [];
    const f = (url, opt) => { calls.push({ url, opt }); if (/functions\/v1\/drip/.test(url)) return typeof fnResponse === 'function' ? fnResponse() : Promise.resolve(fnResponse); return Promise.resolve({ ok: true }); };
    const emailed = await A.submitLead(p, f);
    return { emailed, urls: calls.map((c) => c.url), calls };
  };
  const json = (body) => ({ ok: true, status: 200, json: () => Promise.resolve(body) });
  let r = await run(json({ ok: true, emailed: true }));
  assert.equal(r.emailed, true);
  const fnCall = r.calls[0];
  assert.ok(fnCall.url.endsWith('/functions/v1/drip?a=audit'));
  assert.deepEqual(JSON.parse(fnCall.opt.body).answers, { 'ck-core': 'y' });
  assert.ok(!r.urls.some((u) => /template_leads$/.test(u)), 'no direct insert when the function took it');
  const notify = r.calls.find((c) => /formsubmit/.test(c.url));
  assert.ok(!('answers' in JSON.parse(notify.opt.body)), 'FormSubmit never gets the answers');
  r = await run(json({ ok: true, emailed: false }));
  assert.equal(r.emailed, false, 'recorded but not emailed (limit, double submit)');
  assert.ok(!r.urls.some((u) => /template_leads$/.test(u)), 'recorded by the function: no direct insert');
  r = await run({ ok: true, status: 200 });
  assert.equal(r.emailed, false, 'no body: do not claim an email');
  r = await run({ ok: false, status: 500 });
  assert.ok(r.urls.some((u) => /template_leads$/.test(u)), '500 means the row was not written: direct insert');
  r = await run({ ok: false, status: 404 });
  assert.equal(r.emailed, false); assert.ok(r.urls.some((u) => /template_leads$/.test(u)), 'not deployed yet: direct insert');
  r = await run(() => Promise.reject(new Error('offline')));
  assert.equal(r.emailed, false); assert.ok(r.urls.some((u) => /template_leads$/.test(u)), 'network error: direct insert');
  r = await run({ ok: false, status: 400 });
  assert.ok(!r.urls.some((u) => /template_leads$/.test(u)), 'refused by the function: no direct insert');
});

test('PDF is a valid file with the plan, sources, date and estimate note', () => {
  const qs = A.questionsFor('mock');
  const m = A.reportModel('mock', 'sc', answerAll(qs, (q, i) => ['yes', 'partly', 'no'][i % 3]), new Date('2026-12-06T10:00:00Z'));
  const bytes = PDF.build(m);
  const s = Buffer.from(bytes).toString('latin1');
  assert.ok(s.startsWith('%PDF-1.4')); assert.ok(s.trimEnd().endsWith('%%EOF'));
  const xref = Number(s.match(/startxref\n(\d+)/)[1]);
  assert.equal(s.slice(xref, xref + 4), 'xref');
  const rows = s.slice(xref).split('\n').slice(3).filter((l) => / 00000 n $/.test(l));
  rows.forEach((row, i) => assert.equal(s.slice(Number(row.slice(0, 10)), Number(row.slice(0, 10)) + String(i + 1).length + 6), (i + 1) + ' 0 obj'));
  for (const text of ['Action plan', 'Sources', '2026-12-06', 'not an official inspection', 'Score by section', 'foodstandards.gov.scot']) assert.ok(s.includes(text), 'PDF misses ' + text);
  assert.ok(s.includes('82\\260C'), 'degree sign encoded in WinAnsi');
  const lines = PDF.wrap('word '.repeat(200), false, 10, 200);
  assert.ok(lines.length > 5 && lines.every((l) => PDF.width(l, false, 10) <= 200));
});

test('pages are generated, current, and every old URL still resolves', () => {
  const built = buildAll();
  for (const [f, html] of Object.entries(built)) assert.equal(read(f), html, f + ' is out of date: run node scripts/build-audit-pages.mjs');
  for (const f of OLD_URLS) assert.ok(existsSync(new URL(f, root)), f + ' is missing');
  for (const [from, to] of Object.entries(REDIRECTS)) {
    const html = read(from);
    assert.ok(existsSync(new URL(to, root)), to + ' missing');
    assert.match(html, new RegExp('http-equiv="refresh" content="0; url=/' + to + '"'));
    assert.match(html, /noindex/); assert.match(html, new RegExp('canonical" href="https://blueroll.app/' + to));
    assert.match(html, new RegExp('<a [^>]*href="/' + to + '"'));
  }
  const sitemap = read('sitemap.xml'), llms = read('llms.txt');
  for (const s of DATA.sections) {
    assert.ok(sitemap.includes('https://blueroll.app/audit/' + s.file), 'sitemap misses ' + s.file);
    assert.ok(llms.includes('https://blueroll.app/audit/' + s.file), 'llms.txt misses ' + s.file);
  }
  for (const f of Object.keys(REDIRECTS)) assert.ok(!sitemap.includes('https://blueroll.app/' + f), 'redirect page in sitemap ' + f);
});

test('pages carry the site chrome, engine and valid structured data', () => {
  const ref = new JSDOM(read('sfbb-guide.html')).window.document;
  for (const [f] of Object.entries(buildAll())) {
    const doc = new JSDOM(read(f)).window.document;
    for (const sel of ['#br-site-header', '#mobile-menu', '#br-site-footer']) assert.equal(doc.querySelector(sel).outerHTML, ref.querySelector(sel).outerHTML, f + ' ' + sel);
    const ld = [...doc.querySelectorAll('script[type="application/ld+json"]')].map((x) => JSON.parse(x.textContent));
    assert.ok(ld.some((x) => x['@type'] === 'BreadcrumbList'), f + ' breadcrumb');
    assert.equal(doc.querySelectorAll('h1').length, 1, f + ' one h1');
    const redirect = f in REDIRECTS;
    assert.equal(!!doc.getElementById('br-audit'), !redirect, f + ' audit root');
    assert.equal(!!doc.querySelector('script[src^="/audit/audit.js"]'), !redirect, f + ' engine');
    assert.equal(!!doc.querySelector('script[src="/geo-analytics.js"]'), !redirect, f + ' geo analytics only on indexable pages');
    if (!redirect) assert.ok(doc.querySelector('.aud-sources a[href^="https://www.gov.uk/"]') && doc.querySelector('.aud-sources a[href^="https://www.foodstandards.gov.scot/"]'), f + ' sources block');
  }
});

function mountPage(file, { search = '', hash = '', fnBody = { ok: true, emailed: true } } = {}) {
  const dom = new JSDOM(read(file), { runScripts: 'outside-only', url: 'https://blueroll.app/' + file + search + hash, pretendToBeVisual: true });
  const w = dom.window, events = [], calls = [], downloads = [];
  w.gtag = (...a) => events.push(a);
  w.BR_AUDIT_MANUAL = true;
  for (const f of ['audit/audit-data.js', 'audit/audit-pdf.js', 'audit/audit.js']) w.eval(read(f));
  const el = w.document.getElementById('br-audit');
  const fetch = (url, opt) => { calls.push({ url, opt }); return Promise.resolve({ ok: true, json: () => Promise.resolve(fnBody) }); };
  const api = w.BRAudit.mount(el, { fetch, download: (bytes, name) => downloads.push({ bytes, name }) });
  return { w, el, doc: w.document, events, calls, downloads, api };
}

test('page flow: start, answer, results, email gate, PDF, events', async () => {
  const p = mountPage('audit/chilling.html');
  const click = (sel) => p.el.querySelector(sel).dispatchEvent(new p.w.MouseEvent('click', { bubbles: true }));
  assert.ok(p.el.querySelector('[data-act="start"]'));
  assert.ok(p.el.querySelector('input[name="nation-chilling"][value="ew"]').checked);
  click('[data-act="start"]');
  assert.deepEqual(p.events.at(-1).slice(0, 2), ['event', 'audit_start']); assert.equal(p.events.at(-1)[2].section, 'chilling');
  assert.match(p.el.querySelector('.aq-why').textContent, /Why the inspector cares/);
  const n = A.questionsFor('chilling').length;
  for (let i = 0; i < n; i++) click(i % 2 ? '[data-answer="no"]' : '[data-answer="yes"]');
  assert.ok(p.el.querySelector('.aq-results'));
  assert.equal(p.events.at(-1)[1], 'audit_complete');
  assert.match(p.el.textContent, /not an official inspection/);
  assert.match(p.el.textContent, /Area of the inspection this affects most/);
  assert.ok(p.el.querySelectorAll('.aq-fix').length > 0, 'fixes are free on the page');
  assert.match(p.el.querySelector('.aq-fix').textContent, /Source:/);
  assert.ok(p.doc.querySelector('a[href="https://app.blueroll.app/onboarding"][data-cta-location="audit"]'));

  click('[data-act="pdf"]');
  const box = p.el.querySelector('input[name="marketing"]');
  assert.equal(box.checked, false, 'marketing box unticked by default');
  assert.ok(p.el.querySelector('.aq-gate a[href="/privacy.html"]'));
  p.el.querySelector('.aq-input').value = 'not-an-email';
  p.el.querySelector('form.aq-gate').dispatchEvent(new p.w.Event('submit', { bubbles: true, cancelable: true }));
  assert.equal(p.calls.length, 0); assert.equal(p.downloads.length, 0);
  assert.ok(!p.el.querySelector('.aq-err').hidden); assert.equal(p.el.querySelector('.aq-input').getAttribute('aria-invalid'), 'true');

  p.el.querySelector('.aq-input').value = 'owner@cafe.co.uk';
  p.el.querySelector('form.aq-gate').dispatchEvent(new p.w.Event('submit', { bubbles: true, cancelable: true }));
  assert.equal(p.calls.length, 2);
  const req = JSON.parse(p.calls[0].opt.body);
  assert.match(p.calls[0].url, /\/functions\/v1\/drip\?a=audit$/);
  assert.equal(req.section, 'chilling'); assert.equal(req.marketing, false); assert.equal(req.email, 'owner@cafe.co.uk');
  assert.equal(Object.keys(req.answers).length, n);
  assert.ok(Object.values(req.answers).every((c) => c === 'y' || c === 'n'));
  assert.match(p.el.querySelector('.aq-gate-sent').textContent, /Your PDF is downloading/);
  assert.doesNotMatch(p.el.querySelector('.aq-gate-sent').textContent, /emailing/, 'no email promise before the function answers');
  await new Promise((r) => setTimeout(r, 0));
  assert.match(p.el.querySelector('.aq-gate-sent').textContent, /emailing your result/);
  assert.equal(p.downloads.length, 1); assert.match(p.downloads[0].name, /^blueroll-self-audit-chilling-\d{4}-\d{2}-\d{2}\.pdf$/);
  const dl = p.events.find((e) => e[1] === 'audit_download_request');
  assert.ok(dl); assert.equal(dl[2].section, 'chilling');
  assert.ok(!JSON.stringify(p.events).includes('owner@cafe'), 'no email in analytics');
});

test('page flow: Scotland from the switch and from ?nation=scotland', () => {
  const p = mountPage('audit/cooking.html');
  const radio = p.el.querySelector('input[value="sc"]');
  radio.checked = true; radio.dispatchEvent(new p.w.Event('change', { bubbles: true }));
  assert.match(p.el.textContent, /CookSafe/);
  assert.ok(!p.doc.querySelector('[data-nation-text="sc"]').hidden);
  assert.ok(p.doc.querySelector('[data-nation-text="ew"]').hidden);
  const q = mountPage('audit/cooking.html', { search: '?nation=scotland' });
  assert.ok(q.el.querySelector('input[value="sc"]').checked);
});

test('page flow: opened from the result email link', () => {
  const qs = A.questionsFor('cooking');
  const answers = answerAll(qs, (q, i) => (i % 2 ? 'no' : 'yes'));
  const p = mountPage('audit/cooking.html', { hash: '#' + A.encodeResult(qs, answers, 'sc') });
  assert.ok(p.el.querySelector('.aq-results'), 'result shown straight away');
  assert.equal(p.w.location.hash, '', 'answers taken out of the address bar');
  assert.match(p.el.textContent, /FHIS/);
  assert.equal(p.el.querySelectorAll('.aq-fix').length, A.reportModel('cooking', 'sc', answers).fixes.length);
  assert.ok(p.events.some((e) => e[1] === 'audit_result_reopened'));
  p.el.querySelector('[data-act="pdf"]').dispatchEvent(new p.w.MouseEvent('click', { bubbles: true }));
  assert.equal(p.downloads.length, 1, 'PDF without asking for the email again');
  assert.equal(p.calls.length, 0);
  const q = mountPage('audit/cooking.html', { hash: '#result=ew.yyy' });
  assert.ok(q.el.querySelector('[data-act="start"]'), 'a link that does not fit starts a fresh audit');
});

test('page flow: the function recorded the download but did not email: no email promise', async () => {
  const p = mountPage('audit/cooking.html', { fnBody: { ok: true, emailed: false } });
  const click = (sel) => p.el.querySelector(sel).dispatchEvent(new p.w.MouseEvent('click', { bubbles: true }));
  click('[data-act="start"]');
  for (let i = 0; i < A.questionsFor('cooking').length; i++) click('[data-answer="yes"]');
  click('[data-act="pdf"]');
  p.el.querySelector('.aq-input').value = 'owner@cafe.co.uk';
  p.el.querySelector('form.aq-gate').dispatchEvent(new p.w.Event('submit', { bubbles: true, cancelable: true }));
  await new Promise((r) => setTimeout(r, 0));
  assert.match(p.el.querySelector('.aq-gate-sent').textContent, /Your PDF is downloading/);
  assert.doesNotMatch(p.el.querySelector('.aq-gate-sent').textContent, /emailing/);
  assert.equal(p.downloads.length, 1);
});
