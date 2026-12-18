"""Build the owner pages (how to get a 5, re-rating) from _build/owner_pages/.

Site chrome (nav + footer) is lifted from a live article page at build time, the same way
build_borough_pages.py does it, so these pages never drift from the rest of the site.
Usage: python3 _build/build_owner_pages.py [page.html ...]   (writes the pages into the repo root;
       with no arguments builds every page in PAGES)
"""
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from crumbs import unify  # shared breadcrumb component
from og_cards import card_or  # the page's share card from _build/og_cards.py, or og-image.png

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "_build" / "owner_pages"
PAGES = ["how-to-get-a-5-food-hygiene-rating.html", "food-hygiene-re-rating.html", "food-hygiene-inspection-frequency.html"]

m = re.search(r"var ANON = '(eyJ[^']+)'", (ROOT / "free-haccp-template.html").read_text())
assert m, "anon key not found on the template page"
ANON = m.group(1)

_SRC = (ROOT / "food-hygiene-ratings-explained.html").read_text()
_NAV_END = _SRC.index('<div id="br-crumbs"')
CHROME_NAV = _SRC[_SRC.index("<!-- ============ NAV ============ -->"):_NAV_END].rstrip()
CHROME_FOOTER = _SRC[_SRC.rindex("<!-- ============ FOOTER ============ -->"):_SRC.rindex("</body>")].rstrip()
assert "nav-burger" in CHROME_NAV and "mobile-menu" in CHROME_NAV, "nav extraction broke"
assert "br-site-footer" in CHROME_FOOTER and "getElementById('nav-burger')" in CHROME_FOOTER, "footer extraction broke"

CSS = (SRC_DIR / "owner.css").read_text().rstrip()
UPDATED = date.today().strftime("%B %Y")
MODIFIED = datetime.now(timezone.utc).replace(microsecond=0).isoformat()

# Free HACCP pack capture: same pipeline as the template and borough pages
# (template_leads -> drip letters), source haccp-template:owner:<page>-inline.
PACK_JS = """
(function () {
  var SB = 'https://rszrggreuarvodcqeqrj.supabase.co', ANON = '__ANON__', PLACE = '__PLACE__';
  var g = document.querySelector('[data-gate="inline"]'); if (!g) return;
  var form = g.querySelector('.g-form'), sent = g.querySelector('.g-sent'), input = g.querySelector('.g-email'), send = g.querySelector('.g-send');
  function track(n, p) { if (window.gtag) gtag('event', n, p || {}); }
  function submit() {
    var email = (input.value || '').trim();
    if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(email)) { input.style.boxShadow = 'inset 0 0 0 2px #d64545'; input.focus(); return; }
    form.hidden = true; sent.hidden = false;
    try { localStorage.setItem('br-tpl-downloaded', '1'); } catch (e) {}
    fetch(SB + '/rest/v1/template_leads', { method: 'POST',
      headers: { 'Content-Type': 'application/json', 'apikey': ANON, 'Authorization': 'Bearer ' + ANON, 'Prefer': 'return=minimal' },
      body: JSON.stringify({ email: email, source: 'haccp-template:owner:' + PLACE + '-inline', page: location.pathname, user_agent: navigator.userAgent.slice(0, 250) })
    }).catch(function () {});
    track('haccp_template_download', { placement: 'owner:' + PLACE, email_domain: email.split('@')[1] });
    var a = document.createElement('a'); a.href = '/blueroll-haccp-template.pdf'; a.download = 'blueroll-haccp-template.pdf';
    document.body.appendChild(a); a.click(); a.remove();
  }
  send.addEventListener('click', submit);
  input.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); submit(); } });
  input.addEventListener('input', function () { input.style.boxShadow = ''; });
  document.querySelectorAll('[data-cta]').forEach(function (a) { a.addEventListener('click', function () { track('trial_start_click', { placement: a.getAttribute('data-cta') }); }); });
})();
"""


SITE = "https://blueroll.app"
META = {
    "how-to-get-a-5-food-hygiene-rating.html": {
        "title": "Get a 5 Star Food Hygiene Rating (Calculator) | Blueroll",
        "desc": "A 5 star food hygiene rating needs every inspection score at 0 or 5. Enter your scores to see your rating, why a 4 isn't a 5, and what a re-rating costs.",
        "og_title": "How to get a 5 star food hygiene rating",
        "og_desc": "Enter the inspector's three scores, see your rating, what caps it and what to fix first.",
        "crumb": "How to get a 5", "published": "2026-11-10T08:00:00+00:00",
        "howto": "How to prepare for a 5 food hygiene rating",
    },
    "food-hygiene-re-rating.html": {
        "title": "Food Hygiene Re-rating: Fees, Timing & Free Letter",
        "desc": "Got a 1, 2 or 3? Ask your council for a re-rating visit. Fees in England, Wales and NI, how long it takes, and a free request letter.",
        "og_title": "Got a 1, 2 or 3? How to get re-rated",
        "og_desc": "Re-rating fees by council and nation, timing, and a free request letter you can send today.",
        "crumb": "Re-rating", "published": "2026-11-10T08:00:00+00:00",
        "howto": "How to get a food hygiene re-rating",
    },
    "food-hygiene-inspection-frequency.html": {
        "title": "How Often Do EHOs Visit? Food Hygiene Inspection Frequency",
        "desc": "How often do EHOs inspect? Every 6 months to 3 years, set by your risk score. Find your business to see when your next food hygiene inspection is due.",
        "og_title": "When will the food hygiene inspector come back?",
        "og_desc": "Find your business and see when your next food hygiene inspection is due, worked out from the FSA's own rules.",
        "crumb": "Next inspection", "published": "2026-12-18T08:00:00+00:00",
        "howto": "How to be ready for a food hygiene inspection",
    },
}


# ---------------------------------------------------------------- next inspection checker (18.12.2026)
# Every number below is from the Food Law Code of Practice (England), issued 23 October 2025, Annex 1 A1.1 and Part 4,
# the Wales and Northern Ireland Codes of October 2025, and the FSA board paper of September 2026 (Table 1, April 2026).
# The page text and the calculator are both built from this dict, so they cannot disagree.
NV = {
    "bands": {
        "uk": [{"c": "A", "min": 92, "months": 6}, {"c": "B", "min": 72, "months": 12}, {"c": "C", "min": 52, "months": 18},
               {"c": "D", "min": 31, "months": 24}, {"c": "E", "min": 0, "months": 36}],
        "wales": [{"c": "A", "min": 92, "months": 6}, {"c": "B", "min": 72, "months": 12}, {"c": "C", "min": 42, "months": 18},
                  {"c": "D", "min": 31, "months": 24}, {"c": "E", "min": 0, "months": 36}],
    },
    "food": {"open": 30, "small": 10, "packed": 10},   # Part 1(a) type of food and method of handling
    "processing": 20, "consumers": 5, "vulnerable": 22,   # Part 1(b), 1(c) local customers, 1(d)
    "graceDays": 28,
    "foodChoices": [{"k": "open", "label": "Cooks or prepares food, 20 or more meals a day", "say": "cooks or prepares food, 20 or more meals a day"},
                    {"k": "small", "label": "Fewer than 20 meals a day", "say": "serves fewer than 20 meals a day"},
                    {"k": "packed", "label": "Pre-packed food only", "say": "sells only pre-packed food"}],
    "labels": {
        "special": "Sous vide, vacuum packing, cook-chill, sushi or rare burgers",
        "vulnerable": "Cooks for 20 or more people in a care home, hospital or nursery",
    },
    "byType": {
        "Restaurant/Cafe/Canteen": {"food": "open"}, "Takeaway/sandwich shop": {"food": "open"}, "Pub/bar/nightclub": {"food": "open"},
        "Hotel/bed & breakfast/guest house": {"food": "open"}, "Mobile caterer": {"food": "open"}, "Other catering premises": {"food": "open"},
        "School/college/university": {"food": "open"}, "Retailers - supermarkets/hypermarkets": {"food": "open"},
        "Hospitals/Childcare/Caring Premises": {"food": "open", "vulnerable": True},
        "Retailers - other": {"food": "packed"}, "_other": {"food": "open"},
    },
    "wales": list(range(550, 572)), "ni": [801, 802, 803, 804, 805, 807, 809, 811, 813, 814, 816],
    "backlog": {
        "england": "In April 2026 councils in England were behind on 31% of due inspections, so it can be any day now.",
        "wales": "In April 2026 councils in Wales were behind on 39% of due inspections, so it can be any day now.",
        "ni": "In April 2026 councils in Northern Ireland were behind on 21% of due inspections, so it can be any day now.",
    },
    "text": {
        "scotland": {"head": "Scotland works differently",
                     "sub": "Scottish councils use the Food Law Rating System. For a café or restaurant it means an inspection every 12, 18 or 24 months while the business is compliant, and every 3 months or more often if not. Your band isn't published, so we can't work out the date."},
        "new": {"head": "Within 28 days of registering",
                "sub": "A new business that cooks or prepares open food should get its first inspection within 28 days of registering, or of the council finding out it is open. Lower-risk businesses can wait up to 3 months."},
        "exempt": {"head": "No rating to work from",
                   "sub": "Exempt businesses are low risk and don't get a rating, so the FSA's data has no scores to work out a date from."},
        "pending": {"head": "You were inspected recently",
                    "sub": "A new rating is waiting to be published, so your last inspection was after {date}. Check again once the new rating appears."},
        "noscores": {"head": "Scores not published",
                     "sub": "The FSA's data shows an inspection on {date} but no scores, so we can't place your business in a category."},
        "nodate": {"head": "No inspection date",
                   "sub": "The FSA's data has no inspection date for this business, so we can't work out the next one."},
    },
}
NV_CATS = [("A", "6", "months", "92 points or more"), ("B", "1", "year", "72 to 91 points"), ("C", "18", "months", "52 to 71 points"),
           ("D", "2", "years", "31 to 51 points"), ("E", "3", "years", "30 points or fewer")]
NV_SOURCES = [
    ("Food Law Code of Practice (England), issued 23 October 2025, Annex 1: food hygiene scoring and intervention frequencies",
     "https://assets.publishing.service.gov.uk/media/6a3d4a1230b491f55b3c4a81/Food_Law_Code_of_Practice__England_.pdf"),
    ("Food Law Practice Guidance (England), October 2025, section 4.4 (official controls without prior notice)",
     "https://assets.publishing.service.gov.uk/media/69b29ce3efd187add14e0051/Food_Law_Practice_Guidance__England_.pdf"),
    ("Food Law Code of Practice (Wales), October 2025, Annex 1",
     "https://assets.publishing.service.gov.uk/media/69b29c8a97f6fef21f687ac0/Food_Law_Code_of_Practice__Wales__0.pdf"),
    ("Food Law Code of Practice (Northern Ireland), issued 23 October 2025, Annex 1",
     "https://assets.publishing.service.gov.uk/media/69b29c7597f6fef21f687abf/Food_Law_Code_of_Practice__Northern_Ireland__0.pdf"),
    ("Interventions Food Law Code of Practice (Scotland) 2019, the Food Law Rating System",
     "https://www.foodstandards.gov.scot/sites/default/files/migration/downloads/Interventions_Food_Law_Code_of_Practice_%2528Scotland%2529_2019_1.pdf"),
    ("FSA Board, Local authority performance update, September 2026, Table 1",
     "https://www.gov.uk/government/publications/food-standards-agency-september-2026-board-meeting/local-authority-performance-update-food-standards-agency-september-2026-board-meeting"),
    ("FSA food hygiene rating data (API), used for the search", "https://api.ratings.food.gov.uk/help"),
]
NV_FAQ = [
    ("How often do EHOs inspect cafés and restaurants?",
     "It depends on the business's risk category. A café, restaurant or takeaway that cooks food scores 35 points for what it does, so with good inspection scores it sits in category D (at least every 2 years) or C (at least every 18 months). Poor scores can move it to B (every year) or A (every 6 months)."),
    ("Do inspectors tell you before they come?",
     "Usually not. The rules say official controls are carried out without prior notice, unless notice is needed for the check to work, for example to see a process that only runs at certain times."),
    ("My inspection is overdue. What happens now?",
     "Nothing changes on your side: your rating stays until the next inspection. The Code gives councils 28 days after the due date, and many are behind beyond that, mostly with lower-risk businesses. If you have improved and want a new rating sooner, you can <a href=\"/food-hygiene-re-rating.html\">ask for a re-rating visit</a>."),
    ("When does a new food business get its first inspection?",
     "Within 28 days of registering, or of the council finding out it is open, if it cooks or prepares open food. Lower-risk businesses, such as shops selling only pre-packed food, can wait up to 3 months."),
    ("Is it the same in Wales, Northern Ireland and Scotland?",
     "Northern Ireland uses the same categories as England. Wales uses the same scores, but category C starts at 42 points instead of 52, so a café with 5, 5 and 5 on its letter is inspected every 18 months there, not every 2 years. Scotland has its own Food Law Rating System, with visits from every month to every 5 years."),
    ("How accurate is the date?",
     "Your last inspection date and the three scores on your letter come straight from the FSA's data. The points for what your business does aren't published, so we start from your business type and you can adjust it under the answer. Inspectors can also add 20 points for a significant risk, and a complaint or a change of owner can bring a visit forward. At categories C, D and E the council may use a lighter check every other time, so the next full inspection can come one cycle later."),
]


def _nv_parts() -> dict:
    cards = "\n".join(
        f'        <div class="cat" data-c="{c}"><div class="k">Category {c}</div><div class="fig">{n}<span>{u}</span></div><p>{pts}</p></div>'
        for c, n, u, pts in NV_CATS)
    parts = """        <div class="part">
          <h3>What your business does</h3>
          <dl>
            <dt>Cooking or preparing open food, 20 or more meals a day</dt><dd>30</dd>
            <dt>Fewer than 20 meals a day, or pre-packed food only</dt><dd>10</dd>
            <dt>Sous vide, vacuum packing, cook-chill, sushi, rare burgers</dt><dd>+20</dd>
            <dt>Mostly local customers</dt><dd>5</dd>
            <dt>Many customers from outside the area</dt><dd>10</dd>
            <dt>Cooking for 20 or more people in care, hospital or a nursery</dt><dd>+22</dd>
          </dl>
        </div>
        <div class="part">
          <h3>How your last inspection went</h3>
          <dl>
            <dt>Food hygiene and safety</dt><dd>0 to 25</dd>
            <dt>Structure and cleaning</dt><dd>0 to 25</dd>
            <dt>Confidence in management</dt><dd>0 to 30</dd>
            <dt>A significant risk the inspector found</dt><dd>+20</dd>
          </dl>
        </div>"""
    faq = "\n".join(f"          <details><summary>{q}</summary><p>{a}</p></details>" for q, a in NV_FAQ)
    src = "\n".join(f'        <li><a href="{u}" rel="noopener">{t}</a></li>' for t, u in NV_SOURCES)
    js = (SRC_DIR / "next-inspection.js").read_text().replace("__RULES__", json.dumps(NV, separators=(",", ":")))
    return {
        "{{FREQ_MIN}}": "6 months", "{{FREQ_MAX}}": "3 years",
        "{{CAT_INTRO}}": "After each inspection the officer adds up a risk score. The total puts your business in one of five categories, and the Food Law Code of Practice sets the longest gap allowed between visits for each.",
        "{{CAT_CARDS}}": cards,
        "{{PARTS_INTRO}}": "The score adds up two things: what your business does, which rarely changes, and how your last inspection went, which you control. The second half is the three scores on your inspection letter.",
        "{{PARTS}}": parts,
        "{{PARTS_AFTER}}": ('<p class="after">A local café starts at 35 for what it does, then adds the three scores from its letter.</p>'
                            '<div class="eqs"><div class="eq">35 <i>+</i> 5 <i>+</i> 5 <i>+</i> 5 <i>=</i> 50<span>category D, every 2 years</span></div>'
                            '<div class="eq">35 <i>+</i> 10 <i>+</i> 10 <i>+</i> 10 <i>=</i> 65<span>category C, every 18 months</span></div></div>'
                            '<p class="after">Better scores give you a better sticker and push the next visit further out.</p>'),
        "{{FAQ}}": faq, "{{SOURCES}}": src, "{{NV_JS}}": js,
    }


def _text(fragment: str) -> str:
    t = re.sub(r"<[^>]+>", "", fragment)
    for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'"), ("&nbsp;", " ")):
        t = t.replace(a, b)
    return re.sub(r"\s+", " ", t).strip()


def head(name: str) -> str:
    m = META[name]
    url = f"{SITE}/{name}"
    assert len(m["title"]) <= 64, f"title too long: {len(m['title'])}"
    assert 110 <= len(m["desc"]) <= 158, f"description length {len(m['desc'])}"
    esc = lambda s: s.replace("&", "&amp;").replace('"', "&quot;")
    return f"""<title>{esc(m['title'])}</title>
<meta name="description" content="{esc(m['desc'])}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en-gb" href="{url}">
<link rel="alternate" hreflang="x-default" href="{url}">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Blueroll">
<meta property="og:locale" content="en_GB">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(m['og_title'])}">
<meta property="og:description" content="{esc(m['og_desc'])}">
<meta property="og:image" content="{card_or(url)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Blueroll">
<meta property="article:published_time" content="{m['published']}">
<meta property="article:modified_time" content="{MODIFIED}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(m['og_title'])}">
<meta name="twitter:description" content="{esc(m['og_desc'])}">
<meta name="twitter:image" content="{card_or(url)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>"""


def structured_data(name: str, html: str) -> str:
    """Article + breadcrumbs + FAQ + HowTo, all taken from what the page shows, so they never drift."""
    m = META[name]
    url = f"{SITE}/{name}"
    h1 = _text(re.search(r"<h1>(.*?)</h1>", html, re.S).group(1))
    faq = [{"@type": "Question", "name": _text(q), "acceptedAnswer": {"@type": "Answer", "text": _text(a)}}
           for q, a in re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", html, re.S)]
    steps_html = re.search(r'<ol class="steps">(.*?)</ol>', html, re.S).group(1)
    steps = [{"@type": "HowToStep", "position": i + 1, "name": _text(b), "text": _text(sp)}
             for i, (b, sp) in enumerate(re.findall(r"<b>(.*?)</b><span>(.*?)</span>", steps_html, re.S))]
    assert faq and steps, f"no FAQ or steps parsed in {name}"
    org = {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "Blueroll", "url": f"{SITE}/",
           "logo": {"@type": "ImageObject", "url": f"{SITE}/app_icon.png"}}
    graph = [
        org,
        {"@type": "Article", "headline": h1, "description": m["desc"], "image": card_or(url),
         "datePublished": m["published"], "dateModified": MODIFIED, "inLanguage": "en-GB",
         "author": {"@id": f"{SITE}/#organization"}, "publisher": {"@id": f"{SITE}/#organization"},
         "mainEntityOfPage": {"@type": "WebPage", "@id": url}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Blueroll", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Food hygiene ratings", "item": f"{SITE}/food-hygiene-ratings/"},
            {"@type": "ListItem", "position": 3, "name": m["crumb"], "item": url}]},
        {"@type": "FAQPage", "mainEntity": faq},
        {"@type": "HowTo", "name": m["howto"], "step": steps},
    ]
    return ('<script type="application/ld+json">\n'
            + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
            + "\n</script>")


def build(name: str) -> None:
    html = (SRC_DIR / name).read_text()
    place = name.replace(".html", "")
    if name == "food-hygiene-inspection-frequency.html":
        for k, v in _nv_parts().items():
            html = html.replace(k, v)
    out = (html.replace("{{HEAD}}", head(name)).replace("{{LD}}", structured_data(name, html))
               .replace("{{CSS}}", CSS).replace("{{CHROME_NAV}}", CHROME_NAV).replace("{{CHROME_FOOTER}}", CHROME_FOOTER)
               .replace("{{UPDATED}}", UPDATED)
               .replace("{{PACK_JS}}", PACK_JS.replace("__ANON__", ANON).replace("__PLACE__", place)))
    assert "{{" not in out, f"unfilled placeholder in {name}"
    (ROOT / name).write_text(unify(out))
    print("built", name, len(out))


if __name__ == "__main__":
    wanted = sys.argv[1:] or PAGES
    assert all(p in PAGES for p in wanted), f"unknown page in {wanted}"
    for p in wanted:
        build(p)
