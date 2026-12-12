#!/usr/bin/env node
/* Builds the free self-audit pages in /audit/ from audit/audit-data.js.
   The site header, mobile menu and footer are copied from sfbb-guide.html, so the audits match the rest of the site.

   node scripts/build-audit-pages.mjs          write the pages
   node scripts/build-audit-pages.mjs --check  exit 1 if any page is out of date

   It also writes audit/audit-data.json, the same question bank as JSON. Our email function fetches it from
   https://blueroll.app/audit/audit-data.json to write the result email, so question text and sources have one
   home: audit/audit-data.js. */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const require = createRequire(import.meta.url);
const DATA = require(join(ROOT, 'audit/audit-data.js'));
const ASSET_V = '20261206';
const SITE = 'https://blueroll.app';

/* ---------- shared chrome ---------- */
const SRC = readFileSync(join(ROOT, 'sfbb-guide.html'), 'utf8');
const NAV = SRC.slice(SRC.indexOf('<!-- ============ NAV ============ -->'), SRC.indexOf('<div id="br-crumbs"')).trimEnd();
const FOOTER = SRC.slice(SRC.lastIndexOf('<!-- ============ FOOTER ============ -->'), SRC.lastIndexOf('</body>')).trimEnd();
if (!NAV.includes('nav-burger') || !NAV.includes('mobile-menu')) throw new Error('nav extraction broke');
if (!FOOTER.includes('br-site-footer') || !FOOTER.includes("getElementById('nav-burger')")) throw new Error('footer extraction broke');

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fillEw = (s) => String(s).replace(/\{(\w+)\}/g, (m, k) => DATA.nations.ew.tokens[k] ?? m);
const mockCount = DATA.sections.reduce((n, s) => n + s.questions.filter((q) => q.mock).length, 0);

function crumbs(items) {
  const html = '<div id="br-crumbs" class="br-crumbs" role="navigation" aria-label="Breadcrumb"><ol>' +
    items.map((c, i) => (i === items.length - 1 ? `<li aria-current="page">${esc(c[0])}</li>` : `<li><a href="${c[1]}">${esc(c[0])}</a></li>`)).join('') + '</ol></div>';
  const ld = { '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: items.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c[0], item: SITE + c[1] })) };
  return { html, ld: JSON.stringify(ld) };
}

// The page's share card from _build/og_cards.py (uploads/og/<slug>.jpg), or the site-wide image if it has none.
function ogImage(canonical) {
  let p = canonical.replace(SITE + '/', '');
  if (p === '' || p.endsWith('/')) p += 'index';
  const slug = p.replace(/\.html$/, '').replace(/\//g, '-');
  return existsSync(join(ROOT, 'uploads', 'og', slug + '.jpg')) ? `${SITE}/uploads/og/${slug}.jpg` : `${SITE}/og-image.png`;
}

function head({ title, description, canonical, robots, ld, refresh, analytics }) {
  return `<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta name="br-hotjar" content="on">
<meta charset="UTF-8">
<meta name="robots" content="${robots}">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
${refresh ? `<meta http-equiv="refresh" content="0; url=${refresh}">\n` : ''}<script src="/cookies.js?v=4"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-ZFY0GPZYYQ');
</script>
${analytics ? '<script src="/geo-analytics.js" defer></script>\n' : ''}<link rel="canonical" href="${canonical}">
<title>${esc(title)}</title>
<meta name="description" content="${esc(description)}">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="${canonical}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(description)}">
<meta property="og:image" content="${ogImage(canonical)}">
<meta property="og:site_name" content="Blueroll">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="${esc(title)}">
<meta name="twitter:description" content="${esc(description)}">
<meta name="twitter:image" content="${ogImage(canonical)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/audit/audit.css?v=${ASSET_V}">
<link rel="stylesheet" href="/site-footer.css?v=20260813">
${ld.map((x) => `<script type="application/ld+json">${x}</script>`).join('\n')}
<link rel="stylesheet" href="/site-header-v3.css?v=20261130c">
<script src="/site-header-v3.js?v=20261130c" defer></script>
</head>
<body>
${NAV}
`;
}

function tail(withEngine) {
  const scripts = withEngine
    ? `<script src="/audit/audit-data.js?v=${ASSET_V}" defer></script>
<script src="/audit/audit-pdf.js?v=${ASSET_V}" defer></script>
<script src="/audit/audit.js?v=${ASSET_V}" defer></script>
`
    : '';
  return `${scripts}${FOOTER}
</body>
</html>
`;
}

/* ---------- shared blocks ---------- */
function nationLine(ew, sc) {
  return `<span data-nation-text="ew">${ew}</span><span data-nation-text="sc" hidden>${sc}</span>`;
}

function sourcesBlock(questions) {
  const list = (nation) => {
    const refs = new Map();
    for (const q of questions) for (const [key, ref] of q.src[nation]) {
      if (!refs.has(key)) refs.set(key, []);
      if (!refs.get(key).includes(ref)) refs.get(key).push(ref);
    }
    const rating = DATA.nations[nation].ratingSource;
    if (!refs.has(rating)) refs.set(rating, ['How inspections are scored']);
    return [...refs].map(([key, r]) => `<li><a href="${DATA.sources[key].url}" rel="noopener">${esc(DATA.sources[key].label)}</a>: ${esc(r.join('; '))}</li>`).join('\n      ');
  };
  return `<section class="aud-band alt aud-sources" aria-labelledby="aud-sources-h">
  <div class="inner">
    <h2 id="aud-sources-h">Sources</h2>
    <p>Every question is based on official guidance. Where the guidance says something is required by law, the audit says so; everything else is official guidance or good practice.</p>
    <h3 style="margin-top:18px">England, Wales and Northern Ireland</h3>
    <ul>
      ${list('ew')}
    </ul>
    <h3 style="margin-top:18px">Scotland</h3>
    <ul>
      ${list('sc')}
    </ul>
    <p>Last checked against these sources: December 2026.</p>
  </div>
</section>`;
}

function elementsBlock() {
  const e = DATA.elements;
  return `<section class="aud-band" aria-labelledby="aud-score-h">
  <div class="inner">
    <h2 id="aud-score-h">How the score works</h2>
    <p class="intro">Yes scores 2 points, Partly 1 and No 0. Your fixes are sorted with direct food safety risks first. Each gap is linked to the part of the inspection it affects most:</p>
    <div class="aud-elements">
      <div><b>${e.handling.label}</b>${esc(e.handling.detail)}.</div>
      <div><b>${e.structure.label}</b>${esc(e.structure.detail)}.</div>
      <div><b>${e.management.label}</b>${esc(e.management.detail)}.</div>
    </div>
    <p class="intro">${nationLine(
      'The score is an estimate from your own answers, not an official inspection, and it cannot predict your food hygiene rating. Ratings run from 0 to 5 and are given by a food safety officer from your local council. Display of the rating is required by law in Wales and Northern Ireland and voluntary in England.',
      'The score is an estimate from your own answers, not an official inspection, and it cannot predict your result. In Scotland, a food safety officer from your local authority gives a Food Hygiene Information Scheme result: Pass or Improvement Required.'
    )}</p>
  </div>
</section>`;
}

function ctaBlock() {
  return `<section class="aud-band" aria-labelledby="aud-cta-h">
  <div class="inner">
    <div class="aud-cta">
      <h2 id="aud-cta-h">Keep the checks going every day</h2>
      <p>A self-audit shows where you stand today. Blueroll puts your opening and closing checks, temperature logs, cleaning schedule and allergen matrix on your team's phones, so the records an officer asks for are filled in as you work.</p>
      <a href="https://app.blueroll.app/onboarding" class="aq-btn" data-cta-location="audit">Start for free</a>
    </div>
  </div>
</section>`;
}

function otherAudits(current) {
  const links = DATA.sections.filter((s) => s.id !== current).map((s) => `<a href="/audit/${s.file}">${esc(s.title)}</a>`);
  if (current) links.unshift(`<a href="/audit/">Full mock inspection (${mockCount} questions)</a>`);
  return `<section class="aud-band alt" aria-labelledby="aud-more-h">
  <div class="inner">
    <h2 id="aud-more-h">${current ? 'Other self-audits' : 'All self-audits'}</h2>
    <div class="aud-more">${links.join('')}</div>
  </div>
</section>`;
}

function noscript(hub) {
  return `<noscript><div class="aq-card"><p>The audit needs JavaScript to run. ${hub ? 'The section audits and sources are listed below.' : 'The questions and sources are listed below.'}</p></div></noscript>`;
}

/* ---------- pages ---------- */
function sectionPage(s) {
  const url = `${SITE}/audit/${s.file}`;
  const c = crumbs([['Blueroll', '/'], ['Free Tools', '/tools.html'], ['Self-Audit', '/audit/'], [s.title, `/audit/${s.file}`]]);
  const mins = Math.max(3, Math.round(s.questions.length / 3));
  // Titles stay within 60 characters (10.12.2026): the longer section names drop the word "Kitchen".
  let title = `${s.title} Self-Audit: Free SFBB Kitchen Check | Blueroll`;
  if (title.length > 60) title = `${s.title} Self-Audit: Free SFBB Check | Blueroll`;
  const description = `Free ${s.questions.length}-question ${s.title.toLowerCase()} self-audit for UK kitchens, based on SFBB and CookSafe. Your score, the fixes and a PDF action plan.`;
  const topics = s.questions.map((q) => `<li><b>${esc(q.topic)}.</b> ${esc(fillEw(q.q))}</li>`).join('\n      ');
  return head({ title, description, canonical: url, robots: 'index, follow', ld: [c.ld], analytics: true }) +
`${c.html}

<main class="aud" id="main">
<section class="aud-hero">
  <div class="inner">
    <p class="aud-eyebrow">Free self-audit · ${s.questions.length} questions · about ${mins} minutes</p>
    <h1>${esc(s.h1)}</h1>
    <p class="lede">${esc(s.intro)}</p>
    <p class="lede" style="font-size:15px">${nationLine(`Based on ${esc(s.sfbb)}, from the FSA's Safer Food, Better Business for caterers.`, `Based on ${esc(s.cooksafe)}, from Food Standards Scotland's CookSafe manual.`)}</p>
  </div>
</section>

<section class="aud-tool" aria-label="${esc(s.title)} audit">
  <div class="narrow">
    <div id="br-audit" data-mode="section" data-section="${s.id}">${noscript()}</div>
  </div>
</section>

<section class="aud-band alt" aria-labelledby="aud-topics-h">
  <div class="inner">
    <h2 id="aud-topics-h">What this audit covers</h2>
    <p class="intro">${esc(s.summary)}</p>
    <ol class="aud-topics">
      ${topics}
    </ol>
  </div>
</section>

${elementsBlock()}

${ctaBlock()}

${otherAudits(s.id)}

${sourcesBlock(s.questions)}
</main>

${tail(true)}`;
}

function hubPage() {
  const url = `${SITE}/audit/`;
  const c = crumbs([['Blueroll', '/'], ['Free Tools', '/tools.html'], ['Self-Audit', '/audit/']]);
  const title = 'Free Kitchen Self-Audits and Mock Inspection | Blueroll';
  const description = `Free food hygiene self-audits for UK kitchens, based on SFBB and CookSafe: seven sections and a ${mockCount}-question mock inspection, with a fix list.`;
  const cards = DATA.sections.map((s) => `<a class="aud-card" href="/audit/${s.file}">
        <h3>${esc(s.title)}</h3>
        <p>${esc(s.summary)}</p>
        <span class="meta">${s.questions.length} questions · ${esc(s.sfbb.replace(/^SFBB: /, 'SFBB '))}</span>
        <span class="go">Start the ${esc(s.title.toLowerCase())} audit</span>
      </a>`).join('\n      ');
  const all = DATA.sections.flatMap((s) => s.questions);
  return head({ title, description, canonical: url, robots: 'index, follow', ld: [c.ld], analytics: true }) +
`${c.html}

<main class="aud" id="main">
<section class="aud-hero">
  <div class="inner">
    <p class="aud-eyebrow">Free self-audits · no sign-up to see your results</p>
    <h1>Check your kitchen the way a food safety officer would</h1>
    <p class="lede">Seven short self-audits, organised by the FSA's Safer Food, Better Business (SFBB) for caterers, or Food Standards Scotland's CookSafe if you are in Scotland. Answer Yes, Partly or No, and get a score, the part of the inspection your gaps affect most, and a fix list in priority order.</p>
  </div>
</section>

<section class="aud-tool" aria-labelledby="aud-mock-h">
  <div class="narrow">
    <h2 id="aud-mock-h">Full mock inspection</h2>
    <p class="aud-band-intro" style="color:#5c626b;margin:8px 0 0">${mockCount} questions drawn from all seven sections, about ${Math.round(mockCount / 3)} minutes. You get a score for each section and one action plan.</p>
    <div id="br-audit" data-mode="mock">${noscript(true)}</div>
  </div>
</section>

<section class="aud-band alt" aria-labelledby="aud-sections-h">
  <div class="inner">
    <h2 id="aud-sections-h">Or audit one section at a time</h2>
    <p class="intro">Each section has 11 or 12 questions and takes about four minutes. Every question explains why the inspector cares, what to do if the answer is No, and where the guidance comes from.</p>
    <div class="aud-grid">
      ${cards}
    </div>
  </div>
</section>

<section class="aud-band" aria-labelledby="aud-how-h">
  <div class="inner">
    <h2 id="aud-how-h">How it works</h2>
    <ol class="aud-steps">
      <li><h3>Choose where you are</h3><p>England, Wales and Northern Ireland use SFBB. Scotland uses CookSafe, with some different temperatures and a different scheme.</p></li>
      <li><h3>Answer honestly</h3><p>Yes, Partly or No. Each question shows why it matters if you are not sure.</p></li>
      <li><h3>See your fixes free</h3><p>Your score, the area most affected and every fix are shown on the page.</p></li>
      <li><h3>Download the plan</h3><p>Enter your email to download a PDF of your answers, score, action plan and sources.</p></li>
    </ol>
  </div>
</section>

${elementsBlock()}

${ctaBlock()}

${sourcesBlock(all)}
</main>

${tail(true)}`;
}

function redirectPage(from, to, label) {
  const target = `/audit/${to.file}`;
  const c = crumbs([['Blueroll', '/'], ['Free Tools', '/tools.html'], ['Self-Audit', '/audit/'], [label, `/audit/${from}`]]);
  return head({ title: `${label} self-audit has moved | Blueroll`, description: `The ${label.toLowerCase()} self-audit is now part of the ${to.title.toLowerCase()} audit.`, canonical: SITE + target, robots: 'noindex, follow', ld: [c.ld], refresh: target, analytics: false }) +
`${c.html}

<main class="aud" id="main">
<section class="aud-redirect">
  <div class="narrow">
    <h1>This audit has moved</h1>
    <p class="lede" style="margin-left:auto;margin-right:auto">The ${esc(label.toLowerCase())} questions are now part of the <a href="${target}">${esc(to.title.toLowerCase())} self-audit</a>.</p>
    <p style="margin-top:24px"><a class="aq-btn" href="${target}">Go to the ${esc(to.title.toLowerCase())} audit</a></p>
    <p class="aq-small"><a href="/audit/">See all self-audits</a></p>
  </div>
</section>
</main>

${tail(false)}`;
}

export function buildAll() {
  const byId = Object.fromEntries(DATA.sections.map((s) => [s.id, s]));
  const out = { 'audit/index.html': hubPage() };
  for (const s of DATA.sections) out[`audit/${s.file}`] = sectionPage(s);
  out['audit/cleanliness.html'] = redirectPage('cleanliness.html', byId.cleaning, 'Cleanliness');
  out['audit/staff-training.html'] = redirectPage('staff-training.html', byId.management, 'Staff training');
  return out;
}

/* The question bank for the result email (see the note at the top). */
export function buildData() {
  return JSON.stringify(DATA, null, 1) + '\n';
}

export const REDIRECTS = { 'audit/cleanliness.html': 'audit/cleaning.html', 'audit/staff-training.html': 'audit/management.html' };

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  const check = process.argv.includes('--check');
  const stale = [];
  for (const [file, html] of Object.entries({ ...buildAll(), 'audit/audit-data.json': buildData() })) {
    const path = join(ROOT, file);
    const current = existsSync(path) ? readFileSync(path, 'utf8') : null;
    if (current === html) continue;
    if (check) stale.push(file); else { writeFileSync(path, html); console.log('wrote', file); }
  }
  if (check && stale.length) { console.error('Out of date, run node scripts/build-audit-pages.mjs:\n  ' + stale.join('\n  ')); process.exit(1); }
  if (check) console.log('audit pages up to date');
}
