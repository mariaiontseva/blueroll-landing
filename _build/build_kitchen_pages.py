#!/usr/bin/env python3
"""Build the 'food safety app for <kind of kitchen>' pages and the kitchens.html hub.

Head scripts, header, mobile menu and footer come from multi-site-food-safety.html, so these pages always
carry the live site chrome. Content lives in kitchen_pages_config.py. Run from the repo root:

    python3 _build/build_kitchen_pages.py
"""
import html
import json
import re
from datetime import date
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kitchen_pages_config import ART, CHECKED, F, GROUPS, HERO, KINDS, R, RART, READ, WORDS  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SKELETON = (ROOT / "multi-site-food-safety.html").read_text(encoding="utf8")
BASE = "https://blueroll.app/"
SIGNUP = "https://app.blueroll.app/onboarding"
SOURCES = [
    ("Safer Food, Better Business", "https://www.gov.uk/government/publications/safer-food-better-business-for-caterers/safer-food-better-business-for-caterers"),
    ("the allergen guidance", "https://www.gov.uk/government/publications/food-allergen-labelling-and-information-requirements-technical-guidance/food-allergen-labelling-and-information-requirements-technical-guidance"),
    ("CookSafe", "https://www.foodstandards.gov.scot/business-guidance/running-a-food-business/publications/cooksafe-guide/cooksafe-guide-web-version/cooksafe-guide-web-version-section-3"),
]

esc = html.escape


# ---------------------------------------------------------------- screens
def chip(text, tone="ok"):
    return f'<span class="k-chip k-{tone}">{text}</span>'


def rows(items):
    """Checks: (name, sub, value, state, what was done)."""
    out = []
    for it in items:
        name, sub, val, state = it[:4]
        done = it[4] if len(it) > 4 else None
        out.append(f'<div class="k-row"><div><b>{name}</b><small>{sub}</small></div><span class="k-val k-{state}">{val}</span></div>')
        if done:
            out.append(f'<div class="k-act"><small>What did you do about it?</small><p>{done}</p></div>')
    return "".join(out)


def card(title, body, meta=""):
    m = f'<span class="k-meta">{meta}</span>' if meta else ""
    return f'<div class="k-card"><div class="k-head"><b>{title}</b>{m}</div>{body}</div>'


def dishes(items):
    out = []
    for name, tags, may in items:
        t = "".join(chip(x, "tag") for x in tags) or chip("None of the 14", "ok")
        m = f'<small>May contain {may}</small>' if may else ""
        out.append(f'<div class="k-dish"><b>{name}</b><div class="k-tags">{t}</div>{m}</div>')
    return "".join(out)


def label(name, ing, foot):
    return (f'<div class="k-label"><div class="k-lname">{name}</div><p><b>Ingredients:</b> {ing}</p>'
            f'<div class="k-lfoot">{foot}</div></div>')


def pins(people, note):
    p = "".join(f'<span class="k-person{" is-on" if on else ""}"><i>{n[0]}</i>{n}</span>' for n, on in people)
    dots = '<span class="k-dots"><i class="on"></i><i class="on"></i><i class="on"></i><i></i></span>'
    return f'<div class="k-people">{p}</div><div class="k-pin"><small>PIN for Leo</small>{dots}</div><div class="k-note">{note}</div>'


def steps(items):
    out = []
    for name, state, sub in items:
        mark = '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>' if state == "done" else ""
        out.append(f'<div class="k-step k-s-{state}"><span class="k-tick">{mark}</span><div><b>{name}</b><small>{sub}</small></div></div>')
    return "".join(out)


L = "<strong>{}</strong>"
MOCK = {
    "cook": card("Reheating", rows([
        ("Short rib", "Probe in the centre", "82 °C", "ok"),
        ("Chicken stock", "Probe in the centre", "68 °C", "bad", "Back on the boil, 84 °C at 17:42. Signed Jo."),
        ("Beef ragu", "Probe in the centre", "79 °C", "ok"),
    ]), "Dinner prep"),
    "allergen": card("Allergens", dishes([
        ("Pan-roast hake, romesco", ["Fish", "Nuts: almonds", "Sulphites"], "celery"),
        ("Roast squash, whipped feta", ["Milk"], ""),
        ("Beetroot tartare", ["Mustard"], "nuts"),
    ]), "Guest menu"),
    "pack": card("HACCP Pack", steps([
        ("Cross-contamination", "done", "Filled in from your answers"),
        ("Cleaning", "done", "Linked to your cleaning checks"),
        ("Chilling", "done", "Linked to your fridge rounds"),
        ("Cooking", "done", "Linked to your probe checks"),
        ("Management", "next", "Two questions left"),
    ]), "9 of 10 sections"),
    "label": card("Labels", label(
        "Ham and cheddar on malted bread",
        "Malted bread (" + L.format("wheat") + " flour, " + L.format("barley") + " malt flour, water, yeast, salt), ham (pork, salt), "
        "cheddar cheese (" + L.format("milk") + "), " + L.format("mustard") + " mayonnaise (rapeseed oil, " + L.format("egg") + ", vinegar, " + L.format("mustard") + ").",
        "Packed 21 Dec, use by 22 Dec"), "12 to print"),
    "label_cafe": card("Labels", label(
        "Egg and tomato salad box",
        "Lettuce, boiled " + L.format("egg") + ", tomato, cucumber, dressing (rapeseed oil, cider vinegar, water, " + L.format("mustard") + ", honey, salt).",
        "Packed 21 Dec, use by 22 Dec"), "8 to print"),
    "allergen_cafe": card("Drinks", dishes([
        ("Flat white", ["Milk"], ""),
        ("Flat white, oat", ["Gluten: oats"], ""),
        ("Flat white, almond", ["Nuts: almonds"], ""),
        ("Banana bread", ["Gluten: wheat", "Eggs", "Nuts: walnuts"], "milk"),
    ])),
    "pin": card("Who is doing this check?", pins(
        [("Mia", False), ("Leo", True), ("Amy", False), ("Sam", False)],
        "Opening checks, 14 of 14"), ""),
    "carvery": card("Carvery hot holding", rows([
        ("Topside of beef", "Hot cupboard", "65 °C", "ok"),
        ("Roast potatoes", "Hot plate", "68 °C", "ok"),
        ("Yorkshire puddings", "Hot plate", "58 °C", "bad", "New tray from the oven at 14:10. Old tray binned. Signed Amy."),
    ]), "Second check, 14:00"),
    "allergen_pub": card("Allergens", dishes([
        ("Beer-battered haddock", ["Fish", "Gluten: barley, wheat"], "eggs"),
        ("Steak and ale pie", ["Gluten: barley, wheat", "Celery", "Milk"], ""),
        ("Chips", [], "gluten: wheat"),
    ]), "Bar tablet"),
    "allergen_event": card("Allergen matrix", '<div class="k-sec">Wedding, 120 guests</div>' + dishes([
        ("Egg and tomato salad", ["Eggs", "Mustard"], ""),
        ("Smoked salmon blini", ["Fish", "Gluten: wheat", "Milk", "Eggs"], ""),
        ("Rice paper rolls", ["Soya"], "sesame"),
    ]), "PDF or CSV"),
    "allergen_buffet": card("Breakfast buffet", dishes([
        ("Scrambled eggs", ["Eggs", "Milk"], ""),
        ("Pork sausages", ["Gluten: wheat", "Sulphites"], ""),
        ("Porridge", ["Gluten: oats", "Milk"], "nuts"),
    ]), "Guest menu"),
    "allergen_truck": card("Allergens", dishes([
        ("Pulled chicken bun", ["Gluten: wheat", "Mustard", "Sesame"], ""),
        ("House slaw", ["Mustard"], ""),
        ("Fries", [], "gluten: wheat"),
    ]), "On the hatch"),
    "allergen_brands": card("Allergen matrix", '<div class="k-sec">Smash Yard</div>' + dishes([
        ("Cheeseburger", ["Gluten: wheat", "Milk", "Mustard", "Sesame"], ""),
    ]) + '<div class="k-sec">Katsu Corner</div>' + dishes([
        ("Chicken katsu", ["Gluten: wheat", "Eggs", "Soya", "Sesame"], ""),
        ("Edamame", ["Soya"], ""),
    ]), "PDF or CSV"),
    "brands": card("Recipe library", '<div class="k-lib">'
        + "".join(f'<div class="k-librow"><span>{n}</span>{chip(b, "brand")}</div>' for n, b in [
            ("Brioche bun", "Smash Yard"), ("Smash patty", "Smash Yard"), ("Katsu sauce", "Katsu Corner"),
            ("Buffalo wings", "Wing Lab"), ("Blue cheese dip", "Wing Lab")])
        + "</div>", "One kitchen, one set of checks"),
    "hothold": card("Bain-marie check", rows([
        ("Katsu curry sauce", "Pan 1", "71 °C", "ok"),
        ("Rice", "Pan 2", "60 °C", "bad", "Reheated to 78 °C, back on at 21:12. Signed Kai."),
        ("Chicken gravy", "Pan 3", "69 °C", "ok"),
    ]), "21:00 round"),
    "dispatch": card("Dispatch and arrival", '<div class="k-pair"><span></span><small>Out 13:45</small><small>In 14:50</small></div>'
        + "".join(f'<div class="k-pair"><b>{n}</b><span class="k-val k-{a}">{x}</span><span class="k-val k-{b}">{y}</span></div>'
                  for n, x, a, y, b in [("Chicken, cold", "4 °C", "ok", "5 °C", "ok"), ("Potato salad", "3 °C", "ok", "4 °C", "ok"),
                                        ("Lamb, hot", "74 °C", "ok", "61 °C", "bad")])
        + '<div class="k-act"><small>What did you do about it?</small><p>Lamb reheated at the venue to 80 °C before service. Signed Leo.</p></div>'),
    "buffet": card("Breakfast buffet", rows([
        ("Sausages", "Hot display, out at 06:30", "67 °C", "ok"),
        ("Scrambled eggs", "Hot display, out at 06:30", "59 °C", "bad", "Fresh tray from the kitchen at 08:35. Signed Amy."),
        ("Yoghurt", "Chilled display", "5 °C", "ok"),
    ]), "Second check, 08:30"),
    "sites": card("All sites", "".join(
        f'<div class="k-row"><div><b>{n}</b><small>{s}</small></div>{chip(c, t)}</div>' for n, s, c, t in [
            ("The Harbour Hotel", "Checks 96% today", "On track", "ok"),
            ("The Mill, breakfast", "1 out of range", "Needs a look", "bad"),
            ("The Mill, restaurant", "Checks 88% today", "On track", "ok"),
            ("The Old Station", "2 overdue tasks", "Attention", "warn"),
        ]), "4 sites"),
    "truck": card("Opening checks", steps([
        ("Van fridge", "done", "4 °C at 10:12"),
        ("Hand wash station and sanitiser", "done", "Ready"),
        ("Gas checked", "done", "Ready"),
        ("Cook the first batch", "next", "Probe before you serve"),
        ("Hot box", "todo", "From 12:00"),
    ]), "South Bank market"),
    "docs": card("Documents", "".join(
        f'<div class="k-row"><div><b>{n}</b><small>{s}</small></div>{chip(c, t)}</div>' for n, s, c, t in [
            ("HACCP Plan", "PDF, updated today", "Ready", "ok"),
            ("Public liability insurance", "Runs out 14 Mar 2027", "Valid", "ok"),
            ("Gas safety certificate", "Runs out 9 Jan 2027", "19 days", "warn"),
            ("Risk assessment", "PDF", "Ready", "ok"),
        ])),
    "label_bakery": card("Labels", label(
        "Seeded rye loaf",
        L.format("Rye") + " flour, " + L.format("wheat") + " flour, water, sourdough starter (" + L.format("rye") + " flour, water), "
        "sunflower seeds, " + L.format("sesame") + " seeds, sea salt.",
        "Packed 21 Dec, best before 24 Dec"), "18 to print"),
    "allergen_bakery": card("Cinnamon bun", dishes([
        ("From the recipe", ["Gluten: wheat", "Milk", "Eggs"], "nuts"),
        ("After the new topping", ["Gluten: wheat", "Milk", "Eggs", "Sesame"], "nuts"),
    ]), "Recipe changed today"),
    "floors": card("Fridge round", rows([
        ("Main kitchen, walk-in", "Limit 5 °C", "3 °C", "ok"),
        ("First floor, mini-kitchen", "Limit 5 °C", "4 °C", "ok"),
        ("Garden lounge", "Limit 5 °C", "8 °C", "bad", "Door shut, open yoghurts thrown away. 4 °C at 16:10. Signed Dawn."),
    ]), "Afternoon round"),
    "gift": card("Food from a visitor", steps([
        ("Resident's name on the lid", "done", "Photo saved"),
        ("Date and time written on it", "done", "Wed 14:10"),
        ("In the gift food fridge", "done", "4 °C"),
        ("Use-by checked", "next", "Thrown away if it has passed"),
    ]), "First floor"),
    "pin_care": card("Who is doing this check?", pins(
        [("Dawn", False), ("Leo", True), ("Grace", False), ("Sam", False)],
        "Mini-kitchen checks, 6 of 6"), ""),
    "freeze": card("Fish for raw service", rows([
        ("Mackerel", "Cold right through from Thu 09:50 to Fri 10:05", "−21 °C", "ok"),
        ("Tuna loin", "Frozen by the supplier, papers on file", "On file", "ok"),
        ("Squid", "18 hours, not cold enough", "−16 °C", "bad", "Freezer turned down. The 24 hours start again. Signed Ken."),
    ]), "Freezer 2"),
    "rice": card("Sushi rice, batch 1", steps([
        ("Rice cooked", "done", "10:50"),
        ("Vinegar weighed and mixed in", "done", "From the recipe"),
        ("Test strip within the limit", "done", "Photo saved, 11:20"),
        ("Batch finished or thrown away", "next", "At the time in your plan"),
    ]), "Friday"),
    "allergen_sushi": card("Allergens", dishes([
        ("California roll", ["Gluten: wheat", "Fish", "Eggs", "Soya", "Sesame"], "crustaceans"),
        ("Prawn tempura roll", ["Crustaceans", "Gluten: wheat", "Sesame"], ""),
        ("Salmon nigiri, wasabi", ["Fish", "Mustard"], ""),
    ]), "Guest menu"),
    "fridge": card("Fridge round", rows([
        ("Cream fridge", "Cream cakes, custard", "3 °C", "ok"),
        ("Display fridge", "Tarts, cheesecakes", "9 °C", "bad", "Door left open. Tarts moved to the cream fridge. Signed Mia."),
        ("Walk-in", "Butter, eggs", "4 °C", "ok"),
    ]), "Morning round"),
}


def art(name, alt="", cls="", eager=False, small=False):
    name += "-s" if small else ""
    w, h = Image.open(ROOT / f"assets/kitchens/{name}.webp").size
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img class="{cls}" src="/assets/kitchens/{name}.webp" width="{w}" height="{h}" alt="{esc(alt)}" {load}>'


# ---------------------------------------------------------------- page parts
def cta():
    return f'<a href="{SIGNUP}" class="btn-green k-cta">Start for free</a>'


def hero(k):
    name, alt, (x, y), num, what, who = HERO[k["slug"]]
    if num:
        n, unit = num.split(" ")
        read = (f'<div class="k-read"><div class="k-num"><span data-to="{n.replace("−", "-")}">{n}</span><i>{unit}</i></div>'
                f'<div class="k-what">{what}</div><div class="k-who">Saved by {who}</div></div>')
    else:
        t, ing, foot = WORDS[k["slug"]]
        read = f'<div class="k-read k-words"><div class="k-lname">{t}</div><p>{ing}</p><div class="k-who">{foot}</div></div>'
    return f'''<section class="k-hero k-h-{k["slug"]}"><div class="k-wrap k-hero-grid">
<div class="k-hero-text"><h1>{k["h1"].replace("Food safety", "Food&nbsp;safety")}</h1><p>{k["sub"]}</p>
<div class="k-ctas">{cta()}<span>14 days free, no card</span></div></div>
<div class="k-hero-art">{art(name, alt, "k-hero-img", True)}{read}</div></div></section>'''


def day(k):
    li = []
    for t, h, p in k["day"]:
        num, st = READ[k["slug"]].get(t, ("", ""))
        n = f'<span class="k-dnum k-{st}">{num}</span>' if num else '<span class="k-dnum"></span>'
        li.append(f'<li class="{"is-bad" if st == "bad" else ""}"><time>{t}</time><div><b>{h}</b><p>{p}</p></div>{n}</li>')
    return f'''<section class="k-day"><div class="k-wrap"><h2>{k["day_title"]}</h2><ol class="k-line">{"".join(li)}</ol>
<p class="k-after">At close, the whole day is one report with every name and time. The people and readings here are made up.</p></div></section>'''


def features(k):
    out = []
    for i, f in enumerate(k["features"]):
        side = " is-flip" if i % 2 else ""
        out.append(f'<div class="k-feature{side}"><div class="k-ftext"><h2>{f["h2"]}</h2><p>{f["p"]}</p></div>'
                   f'<div class="k-stage" aria-hidden="true">{art(ART[k["slug"]][i], "", "k-art")}{MOCK[f["mock"]]}</div></div>')
    return f'<section class="k-wrap k-features">{"".join(out)}</section>'


def records(k):
    li = []
    for key in k["records"]:
        name, why, feat = R[key]
        label_, href = F[feat]
        li.append(f'<tr><td class="k-ric">{art(RART[key], small=True)}</td><th scope="row">{name}</th><td>{why}</td><td class="k-rl"><a href="{href}">{label_}</a></td></tr>')
    src = [f'<a href="{u}">{n}</a>' for n, u in SOURCES + k.get("sources", [])]
    lead = k.get("records_lead", "Written safe methods based on HACCP, usually a Safer Food, Better Business pack, and records that show your team follows them.")
    return f'''<section class="k-wrap k-records" id="records"><h2>What records does a {k["noun"]} need to keep?</h2>
<p class="k-lead">{lead}</p>
<table><thead class="k-sr"><tr><th></th><th scope="col">Record</th><th scope="col">What it shows</th><th scope="col">In Blueroll</th></tr></thead><tbody>{"".join(li)}</tbody></table>
<p class="k-src">Checked on {CHECKED} against {", ".join(src[:-1])} and {src[-1]}.</p></section>'''


def price(k):
    items = ["Checks, temperatures and deliveries", "Allergen matrix and a guest menu by QR code", "Natasha's Law labels from your recipes",
             "Safer Food, Better Business pack and HACCP Plan", "Training, incidents and documents", "Every site you run on one screen"]
    lis = "".join(f"<li>{x}</li>" for x in items)
    return f'''<section class="k-wrap k-price"><div class="k-pl"><div class="k-pnum">£24.99</div><p>a site a month, for the whole team. No contract. Send us your menu and your current sheets and we set the kitchen up for you, free.</p>{cta()}</div><ul>{lis}</ul></section>'''


def faq(k):
    ds = "".join(f'<details class="ms-faq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in k["faq"])
    return f'''<section class="k-wrap k-faq" id="faq"><h2>Questions {k["name"].lower()} ask</h2><div>{ds}</div></section>'''


SHORT = {"cafes": "Cafés", "takeaways": "Takeaways", "food-trucks": "Food trucks"}


def others(k):
    free = "".join(f'<li><a href="{u}">{n}</a></li>' for n, u in k["related"])
    kinds = "".join(f'<a href="/{o["file"]}">{art(HERO[o["slug"]][0], small=True)}<span>{SHORT.get(o["slug"], o["name"])}</span></a>' for o in KINDS if o is not k)
    return f'''<section class="k-wrap k-free"><h2>Free for your {k["noun"]}</h2><ul>{free}</ul></section>
<section class="k-wrap k-others"><h2>Other kitchens</h2><div class="k-kinds">{kinds}</div></section>'''


CSS = (Path(__file__).parent / "kitchen_pages.css").read_text(encoding="utf8")


# The reading on the first screen climbs to its number once, like a probe settling. Off with reduced motion.
SCRIPT = """
<script>
(function(){var e=document.querySelector('.k-num span');if(!e||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
var to=+e.dataset.to,from=to<0?3:to>20?21:18,t0=null;function f(t){t0=t0||t;var p=Math.min(1,(t-t0)/1600);p=1-Math.pow(1-p,4);
e.textContent=String(Math.round(from+(to-from)*p)).replace('-','\u2212');if(p<1)requestAnimationFrame(f)}requestAnimationFrame(f)})();
</script>"""


# ---------------------------------------------------------------- shell
def shell(file, title, desc, crumb, main, ld):
    s = SKELETON
    url = BASE + file
    old_title = re.search(r"<title>(.*?)</title>", s).group(1)
    old_desc = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    s = s.replace(old_title, esc(title, quote=False)).replace(old_desc, esc(desc))
    s = s.replace("https://blueroll.app/multi-site-food-safety.html", url)
    s = s.replace('content="Blueroll multi-site food safety dashboard"', f'content="{esc(title)}"')
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", s, count=1, flags=re.S)
    s = s.replace("</head>", f'<style id="kitchen-pages">\n{CSS}\n</style>\n</head>', 1)
    c0 = s.index('<div id="br-crumbs"')
    c1 = s.index("</div>", c0) + len("</div>")
    f0 = s.index("<!-- ============ FOOTER ============ -->")
    crumbs = "".join(f"<li><a href=\"{h}\">{n}</a></li>" for n, h in crumb[:-1]) + f'<li aria-current="page">{crumb[-1]}</li>'
    strip = f'<div id="br-crumbs" class="br-crumbs" role="navigation" aria-label="Breadcrumb"><ol>{crumbs}</ol></div>'
    s = s[:c0] + strip + f'\n<main class="k-page">\n{main}\n</main>\n' + s[f0:]
    assert "Trail" not in s[:s.index("<body")], file
    return s


def ld_for(k, url):
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": k["title"], "description": k["desc"], "inLanguage": "en-GB", "dateModified": "2026-12-21",
         "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "Blueroll", "item": BASE},
             {"@type": "ListItem", "position": 2, "name": "Kitchens", "item": BASE + "kitchens.html"},
             {"@type": "ListItem", "position": 3, "name": k["h1"], "item": url}]}},
        {"@type": "SoftwareApplication", "name": "Blueroll", "applicationCategory": "BusinessApplication", "operatingSystem": "Web, iOS, Android",
         "description": k["desc"], "audience": {"@type": "Audience", "audienceType": k["name"]},
         "offers": {"@type": "Offer", "price": "24.99", "priceCurrency": "GBP", "url": SIGNUP}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in k["faq"]]},
    ]}


def build_kind(k):
    main = "\n".join([hero(k), day(k), features(k), records(k), price(k), faq(k), others(k)]) + SCRIPT
    crumb = [("Blueroll", "/"), ("Kitchens", "/kitchens.html"), (k["name"],)]
    crumb = [(c[0], c[1] if len(c) > 1 else "") for c in crumb]
    names = [(n, h) for n, h in crumb[:-1]] + [k["name"]]
    return shell(k["file"], k["title"], k["desc"], names, main, ld_for(k, BASE + k["file"]))


def build_hub():
    title = "Food Safety App for UK Kitchens: Pick Your Kind of Kitchen"
    desc = "Restaurants, cafés, pubs, takeaways, caterers, hotels, food trucks, bakeries, care homes and sushi bars: what each one has to record, on your team's phones."
    tiles = "".join(f'<a class="k-tile" href="/{k["file"]}">{art(HERO[k["slug"]][0], "", "", i < 5)}<b>{k["name"]}</b><span>{k["card"]}</span></a>'
                    for i, k in enumerate(KINDS))
    groups = "".join(f'<a href="{u}"><b>{n}</b><span>{p}</span></a>' for n, u, p in GROUPS)
    main = f'''<section class="k-wrap k-hub"><h1>Food safety for your kind of kitchen</h1>
<p>A café labels sandwiches before eight. A care home checks a fridge on every floor. A sushi bar proves its fish was frozen. Pick yours.</p>
<div class="k-tiles">{tiles}</div></section>
<section class="k-wrap k-groups"><h2>One site or many</h2><div>{groups}</div></section>'''
    url = BASE + "kitchens.html"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": "en-GB",
         "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
             {"@type": "ListItem", "position": 1, "name": "Blueroll", "item": BASE},
             {"@type": "ListItem", "position": 2, "name": "Kitchens", "item": url}]}},
        {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": k["h1"], "url": BASE + k["file"]} for i, k in enumerate(KINDS)]},
    ]}
    return shell("kitchens.html", title, desc, [("Blueroll", "/"), "Kitchens"], main, ld)


TEMPLATES = {"haccp-template-cafe.html": "cafes", "haccp-template-bakery.html": "bakeries", "haccp-template-takeaway.html": "takeaways",
             "haccp-template-food-truck.html": "food-trucks", "haccp-template-catering.html": "caterers"}


def link_from_templates():
    """one link from each free template to the page for that kind of kitchen, inside the sentence about the app"""
    for file, slug in TEMPLATES.items():
        s = (ROOT / file).read_text(encoding="utf8")
        url = f"/food-safety-app-for-{slug}.html"
        name = next(k["name"] for k in KINDS if k["slug"] == slug).lower()
        text = f'See <a href="{url}">Blueroll for {name}</a>.'
        if f'href="{url}">Blueroll for' in s:
            continue
        for old in ("&pound;24.99 a month.</p>", 'See <a href="haccp-checklists.html">how the checklists work</a>.</p>'):
            if s.count(old) == 1:
                s = s.replace(old, old[:-4] + " " + text.replace('<a ', '<a style="color: inherit; text-decoration: underline; text-underline-offset: 3px;" ' if "pound" in old else "<a ") + "</p>")
                break
        else:
            raise SystemExit(f"no sentence about the app in {file}")
        (ROOT / file).write_text(s, encoding="utf8")


def sitemap():
    """the pages in the sitemap, after the franchise page"""
    f = ROOT / "sitemap.xml"
    s = f.read_text(encoding="utf8")
    for file in ["kitchens.html"] + [k["file"] for k in KINDS]:
        if f"{BASE}{file}<" not in s:
            line = f"  <url><loc>{BASE}{file}</loc><lastmod>{date.today()}</lastmod><priority>0.9</priority></url>\n"
            s = re.sub(r"(  <url><loc>[^<]*independent-restaurant-food-safety\.html.*\n)", lambda m: line + m[1], s, count=1)
    f.write_text(s, encoding="utf8")


def main():
    out = {k["file"]: build_kind(k) for k in KINDS}
    out["kitchens.html"] = build_hub()
    for file, s in out.items():
        head, rest = s.split("<main", 1)
        s = head + "<main" + rest.replace(" °C", "\u00a0°C")
        assert "—" not in s.split("<main", 1)[1].split("</main>", 1)[0], file
        (ROOT / file).write_text(s, encoding="utf8")
        title = re.search(r"<title>(.*?)</title>", s).group(1)
        d = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
        print(f"{file}: title {len(html.unescape(title))}, desc {len(d)}")
    link_from_templates()
    sitemap()


if __name__ == "__main__":
    main()
