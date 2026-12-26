#!/usr/bin/env python3
"""Numbers for food-recalls-YEAR.html, counted from the Food Standards Agency alerts feed.

  python3 _build/build_recalls_year.py 2026            # rewrite the counted parts of food-recalls-2026.html
  python3 _build/build_recalls_year.py 2026 --final    # same, worded as a finished year (run after 31 December)

Only the block between the recalls-data markers and the title/description lines change. Update notices
("-update-1") are not counted as new recalls. A safety recall that matches no reason stops the script,
so nothing is ever filed under the wrong one.
"""
import collections, datetime as dt, html, json, re, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
YEAR = int(sys.argv[1])
FINAL = "--final" in sys.argv
E = html.escape
START, END = "<!-- recalls-data -->", "<!-- /recalls-data -->"

REASONS = [  # first match wins
    ("contamination", r"salmonella|listeria|e\. ?coli|stec|cereulide|mouse|rodent|mould"),
    ("foreign", r"metal|plastic|glass|foil"),
    ("date", r"use[- ]by"),
    ("other", r"bottle caps|cans|packaging defect|zero|antibiotic|temperature control|cooking instructions|unable to demonstrate"),
]
GROUP = {**dict.fromkeys(["Wheat", "Barley", "Rye", "Oats", "Gluten"], "Gluten"),
         **dict.fromkeys(["Hazelnut", "Almond", "Cashew", "Pistachio nut", "Brazil nut", "Walnut", "Pecan nut", "Macadamia nut", "Nuts"], "Nuts")}

# The recalls worth telling a kitchen about: notice number, tag, heading, what happened.
HEADLINES = {2026: [
    ("FSA-PRIN-54-2026", "contamination", "Salmonella", "Hotel Chocolat chocolates", "Several products recalled because they may contain <strong>Salmonella</strong>."),
    ("FSA-PRIN-51-2026", "foreign", "Glass", "Arla Protein Pudding", "Various puddings recalled because they <strong>may contain glass</strong>."),
    ("FSA-PRIN-37-2026", "contamination", "Antibiotics", "Graham&rsquo;s Family Dairy semi-skimmed milk", "Recalled because of <strong>veterinary medicines, including penicillin</strong>, in the milk."),
    ("FSA-PRIN-30-2026", "foreign", "Metal", "Frozen Nutella Croissant", "Ferrero recalled it because it <strong>may contain pieces of metal</strong>."),
    ("FSA-PRIN-13-2026", "contamination", "Mice", "MOMA porridge pots and sachets", "Recalled because of <strong>possible mouse contamination</strong>."),
    ("FSA-PRIN-10-2026", "contamination", "Salmonella", "Tesco Grape &amp; Berry Medley", "Ready-to-eat fruit contaminated with <strong>Salmonella</strong>."),
    ("FSA-PRIN-03-2026", "contamination", "Toxin", "Aptamil First Infant Formula", "<strong>Cereulide, a toxin made by Bacillus cereus</strong>, was found in a batch. Danone issued two more recalls of Aptamil and Cow &amp; Gate formula in February."),
    ("FSA-PRIN-02-2026", "contamination", "Toxin", "Nestl&eacute; SMA infant formula", "Recalled because of the possible presence of <strong>cereulide</strong>. The notice was updated three times."),
]}


def fetch():
    url = f"https://data.food.gov.uk/food-alerts/id?since={YEAR}-01-01T00:00:00Z&_limit=500"
    with urllib.request.urlopen(url, timeout=60) as r:
        items = json.load(r)["items"]
    return sorted((x for x in items if x["created"].startswith(str(YEAR)) and "-update-" not in x["notation"].lower()),
                  key=lambda x: x["created"])


def problems(x):
    p = x.get("problem") or []
    return p if isinstance(p, list) else [p]


def reason(x):
    text = (x["title"] + " " + " ".join(q.get("riskStatement") or "" for q in problems(x))).lower()
    for name, pattern in REASONS:
        if re.search(pattern, text):
            return name
    sys.exit(f"no reason for {x['notation']}: {x['title']}")


def allergens(x):
    out = set()
    for q in problems(x):
        for a in q.get("allergen") or []:
            out.add(GROUP.get(a["label"], a["label"]))
    return out


def brand(x):
    name = (x.get("reportingBusiness") or {}).get("commonName") or x["title"]
    name = re.split(r" (?:recalls?|is recalling|are recalling) ", name)[0]
    return re.sub(r"( & Partners| GB| Northern Ireland| UK)$", "", name.strip())


def day(iso):
    d = dt.date.fromisoformat(iso[:10])
    return f"{d.day} {d:%B}"


def build():
    items = fetch()
    aa = [x for x in items if "-AA-" in x["notation"]]
    rest = collections.Counter(reason(x) for x in items if x not in aa)
    by = collections.Counter(a for x in aa for a in allergens(x))
    brands = collections.Counter(brand(x) for x in items).most_common(3)
    n, k, pct, last = len(items), len(aa), round(100 * len(aa) / len(items)), day(items[-1]["created"])
    assert k + sum(rest.values()) == n and 2 * k > n
    top = by.most_common(5)
    notes = {x["notation"]: x for x in items}
    # Notices before the FSA moved still carry www.food.gov.uk in the feed, which is now "archived"
    link = lambda x: E((x.get("alertURL") or f"https://alerts.food.gov.uk/news-alerts/alert/{x['notation'].lower()}").replace("//www.food.gov.uk/", "//alerts.food.gov.uk/"))

    def card(kind, tag, head, detail, x):
        return (f'    <div class="recall-card">\n      <span class="recall-tag tag-{kind}">{tag}</span>\n      <div class="recall-content">\n'
                f'        <div class="recall-brand">{head}</div>\n        <div class="recall-detail">{detail}</div>\n'
                f'        <div class="recall-date">{day(x["created"])} {YEAR} &middot; <a href="{link(x)}" style="color:inherit;">FSA notice</a></div>\n      </div>\n    </div>')

    heads = "\n".join(card(kind, tag, h, t, notes[i]) for i, kind, tag, h, t in HEADLINES[YEAR])

    def latest(x):
        m = re.match(r"(.+?) (?:recalls?|is recalling) (.+?)(?: because (.+))?$", re.sub(r"\s+", " ", x["title"]).strip())
        al = sorted(allergens(x), key=lambda a: -by[a])
        tag = "Several" if len(al) > 2 else " and ".join(al) if al else "Allergen"
        why = re.sub(r"^of ", "", m[3] or "undeclared allergens").strip()
        what = m[2][0].upper() + m[2][1:]
        return card("allergen", E(tag.replace("Sulphur dioxide and/or sulphites", "Sulphites")), E(m[1]), E(f"{what}: {why}."), x)

    recent = "\n".join(latest(x) for x in aa[::-1][:10])
    cells = "".join(f'<div class="brand-cell"><div class="brand-name">{E(b)}</div><div class="brand-count">{c}</div><div class="brand-sub">recalls in {YEAR}</div></div>' for b, c in brands)
    pie = "".join(f'<div class="pie-item"><div class="pie-num" style="color:var(--{c});">{v}</div><div class="pie-label">{l}</div></div>' for v, c, l in
                  ((k, "yellow", "Allergens"), (rest["contamination"], "red", "Bacteria, toxins and pests"), (rest["foreign"], "orange", "Metal, plastic or glass"),
                   (rest["date"], "muted", "Wrong use-by date"), (rest["other"], "muted", "Other")))
    al_text = ", ".join(f"{a.lower()} {c}" for a, c in top[1:])
    upto = f"in {YEAR}" if FINAL else f"from 1 January to {last} {YEAR}"
    title_end = "" if FINAL else "<br>in {0}. <em>So far.</em>".format(YEAR)
    h1 = f"Every UK food recall<br>in {YEAR}" if FINAL else "Every UK food recall" + title_end
    block = f"""{START}
<section class="hero">

  <div class="hero-label">Food Standards Agency data</div>
  <h1>{h1}</h1>
  <p class="hero-sub">{n} recalls {upto}. Infant formula with toxins. Mice in porridge. Glass in pudding. And one label mistake behind more than half of them.</p>
</section>

<div class="stat-row">
  <div class="stat-cell">
    <div class="stat-num red">{n}</div>
    <div class="stat-label">recalls and food alerts in {YEAR}</div>
  </div>
  <div class="stat-cell">
    <div class="stat-num yellow">{pct}%</div>
    <div class="stat-label">for undeclared or badly labelled allergens</div>
  </div>
  <div class="stat-cell">
    <div class="stat-num">{top[0][1]}</div>
    <div class="stat-label">of the {k} allergy alerts were about {top[0][0].lower()}</div>
  </div>
</div>

<!-- The big finding -->
<section class="section">
  <h2>{pct}% of all recalls are <em>allergen failures.</em></h2>
  <p><strong>More than half of the recalls {"in" if FINAL else "so far in"} {YEAR} happened because the label did not declare an allergen properly.</strong> It was missing, not emphasised or not in English.</p>
  <p>Milk in lamb burgers. Peanuts in chocolate raisins. Wheat in fried rice. Nuts in coffee syrup.</p>

  <div class="pie-row">
    {pie}
  </div>

  <div class="insight">
    <p><strong>A kitchen can prevent this kind.</strong> Check each ingredient label against your allergen matrix, and check again every time a recipe or a supplier changes.</p>
  </div>
</section>

<!-- Worst cases -->
<section class="section">
  <h2>The ones to <em>remember.</em></h2>

  <div class="recall-list">
{heads}
  </div>
</section>

<!-- Allergens -->
<section class="section">
  <h2>The {"last" if FINAL else "latest"} <em>allergy alerts.</em></h2>
  <p>{top[0][0]} is the allergen missed most often, in {top[0][1]} of {k} allergy alerts. Then {al_text}. One alert can name several. These are the ten most recent:</p>

  <div class="recall-list">
{recent}
  </div>
  <p>For alerts from the last 30 days, see our <a href="/recalls/" style="color:var(--green);">UK recalls page</a>, updated every day.</p>
</section>

<!-- Brands -->
<section class="section">
  <h2>Which brands keep <em>showing up?</em></h2>

  <div class="brand-grid">
    {cells}
  </div>

  <p>Supermarkets sell thousands of own-label products, so they appear more often than a small brand would.</p>
</section>
{END}"""
    path = ROOT / f"food-recalls-{YEAR}.html"
    page = path.read_text(encoding="utf8")
    if START in page:
        page = page[:page.index(START)] + block + page[page.index(END) + len(END):]
    else:  # first run: take over the hand-written sections
        a, b = page.index('<section class="hero">'), page.index("<!-- What this means for restaurants -->")
        page = page[:a] + block + "\n\n" + page[b:]
    name = f"Every UK Food Recall in {YEAR}" + ("" if FINAL else " So Far") + ": The Data"
    desc = f"{n} UK food recalls {upto}, counted from FSA alerts. {pct}% were allergen mistakes. See the reasons, brands and latest alerts."
    page = re.sub(r"<title>.*?</title>", f"<title>{name} | Blueroll</title>", page, count=1)
    page = re.sub(r'(<meta property="og:title" content=")[^"]*', rf"\g<1>{name}", page, count=1)
    page = re.sub(r'(<meta name="description" content=")[^"]*', rf"\g<1>{desc}", page, count=1)
    page = re.sub(r'(<meta property="og:description" content=")[^"]*', rf"\g<1>{desc}", page, count=1)
    page = re.sub(r"(Food Standards Agency Alerts API</a>\.).*?(Built by)", rf"\1 {n} recalls and alerts {upto}, update notices not counted twice. \2", page, count=1, flags=re.S)
    page, c = re.subn(r"getting allergen labelling wrong [^,]+,", f"getting allergen labelling wrong {k} times {'in a year' if FINAL else 'this year'},", page)
    assert c == 1
    path.write_text(page, encoding="utf8")
    print(n, "recalls,", k, "allergy,", pct, "%;", dict(rest), top, brands, "| description", len(desc))


build()
