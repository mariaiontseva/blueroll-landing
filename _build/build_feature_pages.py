#!/usr/bin/env python3
"""Two feature pages: checklists in any language, and checklists on WhatsApp.

    python3 _build/build_feature_pages.py && python3 _build/site_menu.py

Header and footer come from haccp-checklists.html, the look from feature_pages.css, the moving parts from feature_pages.js.
The messages on the WhatsApp page are the bot's own words (blueroll-web, supabase/functions/_shared/channels).
"""
import html
import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = "https://blueroll.app/"
SIGNUP = "https://app.blueroll.app/onboarding"
SKELETON = (ROOT / "haccp-checklists.html").read_text(encoding="utf8")
CSS = (HERE / "feature_pages.css").read_text(encoding="utf8")
JS = (HERE / "feature_pages.js").read_text(encoding="utf8")
LANG = json.loads((HERE / "feature_languages.json").read_text(encoding="utf8"))
esc = html.escape

TICK = '<span class="f-tick"><svg viewBox="0 0 12 12" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.6 6.3l2.2 2.2 4.6-4.9"/></svg></span>'
STATUS = '<div class="f-status" aria-hidden="true"><span>{}</span><svg viewBox="0 0 42 11" fill="currentColor"><rect x="0" y="6" width="2.4" height="5" rx=".8"/><rect x="3.6" y="4" width="2.4" height="7" rx=".8"/><rect x="7.2" y="2" width="2.4" height="9" rx=".8"/><rect x="10.8" y="0" width="2.4" height="11" rx=".8"/><rect x="21" y=".6" width="17.5" height="9.8" rx="3" fill="none" stroke="currentColor" stroke-opacity=".45"/><rect x="22.6" y="2.2" width="14.3" height="6.6" rx="1.6"/><path d="M40 4v3a1.8 1.8 0 0 0 0-3z" fill-opacity=".5"/></svg></div>'
WINBAR = '<div class="f-bar" aria-hidden="true"><i></i><i></i><i></i><span>app.blueroll.app</span></div>'
SIGN = '<a class="f-btn" href="' + SIGNUP + '" data-cta-location="{}">Start for free</a>'


def hero(h1, lead):
    return (f'<h1>{h1}</h1>\n    <p class="f-lead">{lead}</p>\n    <div class="f-cta">{SIGN.format("hero")}</div>\n'
            '    <p class="f-note">14 days free. No card needed. We set it up for you, free.</p>')


def faq(rows):
    return ('<section class="f-sec f-wrap" id="faq">\n    <h2 class="f-head">Questions</h2>\n    <div class="f-faq">\n'
            + "".join(f"      <details><summary>{q}</summary><p>{a}</p></details>\n" for q, a in rows) + "    </div>\n  </section>")


def end(h2, p):
    return f'<section class="f-end f-wrap"><div>\n    <h2>{h2}</h2>\n    <p>{p}</p>\n    {SIGN.format("final")}\n  </div></section>'


# ---------------------------------------------------------------- languages
def languages():
    first = LANG["order"][0][0]
    d = LANG["data"]
    names = "".join(f'<button type="button" data-l="{k}" lang="{k}" aria-pressed="{str(k == first).lower()}" aria-label="{en}">{own}</button>' for k, own, en in LANG["order"])
    shots = "".join(f'<img {"src" if k == first else "data-src"}="/assets/features/checks-{k}.webp"{" class=is-on" if k == first else ""} data-l="{k}" width="1980" height="1142" alt="Today’s checklists in Blueroll, each with its name in {en} and in English">' for k, own, en in LANG["order"])
    rows = "".join(f'<button type="button" class="f-row" aria-pressed="false">{TICK}<span lang="{first}">{esc(x)}</span></button>' for x in d[first]["i"])
    n = len(d[first]["i"])
    phone = f"""<div class="f-phone"><div class="f-body"><div class="f-scr f-app" role="group" aria-label="Opening checks on a phone, an example you can tick">
          {STATUS.format("09:41")}
          <div class="f-top"><span class="f-round" aria-hidden="true"><svg viewBox="0 0 14 14" fill="none" stroke="#16181d" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 7H2.5M6.5 3L2.5 7l4 4"/></svg></span><b lang="{first}">{d[first]["t"]}</b><span class="f-round" aria-hidden="true"><svg viewBox="0 0 14 14" fill="#858b95"><circle cx="2.6" cy="7" r="1.3"/><circle cx="7" cy="7" r="1.3"/><circle cx="11.4" cy="7" r="1.3"/></svg></span></div>
          <div class="f-prog"><i><i style="width:0"></i></i><span>0/{n}</span></div>
          <div class="f-rows">{rows}</div>
          <div class="f-foot" aria-hidden="true"><span>Finish later</span><span>{n} items left</span></div>
        </div></div></div>"""
    qa = [
        ("Which languages can I use?", "Any language your keyboard can type. The names, questions, hints and answers in your checklists are your own text, so nothing is limited to a list of languages."),
        ("Is the app itself translated?", "No. The buttons, menus and reminders in Blueroll are in English. Everything you write in your checklists stays in the languages you choose."),
        ("Who does the translating?", "You can type your own wording, or send us the sheets your team uses now and we set them up in both languages, free. Ask somebody on your team to read them before the first shift, because every kitchen has its own words."),
        ("Can an inspector read records in Chinese or Polish?", "Keep the English beside every check, the way Yim Wah Express does. The officer reads the English, your team reads its own language, and it is the same record."),
        ("Do other languages show in the reports?", "Yes. Open Reports on a computer and export the PDF: the checks are printed exactly as you wrote them."),
        ("Is there a Safer food, better business pack for Chinese cuisine?", 'Yes, the Food Standards Agency has one, and it is in English: <a class="f-link" href="https://www.gov.uk/government/publications/safer-food-better-business-for-chinese-cuisine">Safer food, better business for Chinese cuisine</a>. You can put its opening and closing checks into Blueroll with your own language beside them.'),
    ]
    main = f"""  <section class="f-hero f-wrap">
    {hero("Checklists in the language your kitchen speaks", "Write every check in Chinese, Polish, Bengali or any other language, with the English beside it. Your team reads its own words, and an inspector can still read the record.")}
    <div class="f-langs" role="group" aria-label="Show the checklists in">{names}</div>
    <div class="f-stage">
      <div class="f-win">{WINBAR}<div class="f-shots">{shots}</div></div>
      {phone}
    </div>
  </section>

  <section class="f-sec f-wrap f-two">
    <div>
      <h2>Type it the way your team says it</h2>
      <p class="f-lead">Checklist names, questions, hints and answers are your own text, so any language your keyboard can type will work. Put the English next to it and both are on every record.</p>
      <p class="f-lead">The app’s own buttons and menus are in English.</p>
    </div>
    <div class="f-panel f-try">
      <label>A check in your language<input id="f-own" type="text" value="门封条干净完好" maxlength="80" autocomplete="off"></label>
      <label>The same check in English<input id="f-en" type="text" value="Door seals clean and intact" maxlength="80" autocomplete="off"></label>
      <div class="f-try-out"><button type="button" class="f-row" aria-pressed="false">{TICK}<span aria-live="polite">门封条干净完好 Door seals clean and intact</span></button></div>
    </div>
  </section>

  <section class="f-sec f-wrap">
    <div class="f-panel f-case">
      <div>
        <h2>Five checklists in Chinese and English, ready in 46 minutes</h2>
        <p class="f-lead">Yim Wah Express already had its checks in Chinese, in the PDF report and screenshots of its old system. We read them and built the same checks in Blueroll that morning.</p>
        <ol class="f-times">
          <li><time>10:07</time><span>The PDF and the screenshots arrive.</span></li>
          <li><time>10:17</time><span>We have read all the Chinese text in them.</span></li>
          <li><time>10:53</time><span>Opening, deliveries, cooking, cleaning and closing checks are ready, each in both languages.</span></li>
        </ol>
      </div>
      <div class="f-sheet">
        <div class="f-sheet-t"><span lang="zh">烹饪温度</span> Cooking Temperatures</div>
        <div class="f-q"><b><span lang="zh">菜品名称</span> Name of dish</b><div class="f-opts"><span>Duck</span><span>Chicken</span><span>Crispy Pork</span><span class="is-on">Char Siu</span><span>Pork Fillet</span><span>Rice</span></div></div>
        <div class="f-q"><b><span lang="zh">中心烹饪温度</span> Core Cooking Temperature</b><div class="f-read">82 °C<em>Saved</em></div></div>
        <div class="f-q"><b><span lang="zh">收尾检查</span> Closing Checks</b><small>17 checks, then <span lang="zh">签名</span> Signature</small></div>
      </div>
    </div>
  </section>

  <section class="f-sec f-wrap">
    <h2 class="f-head">Send us the sheets you have</h2>
    <div class="f-day f-plain">
      <div><h3>You send what you use now</h3><p>Paper sheets, an Excel file, a PDF or photos from the kitchen wall, in any language.</p></div>
      <div><h3>We build your checklists</h3><p>Every check goes in with both languages side by side, and every fridge gets its own line and range. It is free.</p></div>
      <div><h3>Your team starts</h3><p>They open the checks on a phone or a shared tablet, or <a class="f-link" href="/whatsapp-checklists.html">fill them in on WhatsApp</a>.</p></div>
    </div>
  </section>

  {faq(qa)}

  {end("Put your checks in words your team uses", "Send us your sheets in any language. We set them up with the English beside them, and you try it free for 14 days.")}"""
    ld = f'<script type="application/json" id="f-lang">{json.dumps(d, ensure_ascii=False)}</script>'
    return dict(file="multilingual-checklists.html", title="Food Safety Checklists in Any Language | Blueroll", crumb="Checklists in any language",
                desc="Write your kitchen checks in Chinese, Polish, Bengali or any language, with the English beside each one. Send us your sheets and we set it up free.", main=main, faq=qa, extra=ld)


# ---------------------------------------------------------------- WhatsApp
def whatsapp():
    morning = ('<p>5 checks are due soon at Kitchen (Harbour Kitchen): Opening checks (10:00), Fridge &amp; freezer temperatures (10:30), Hot holding (14:00), '
               'Cooling record (16:00), Closing checks (22:00).</p><time>09:00</time>')
    phone = f"""<div class="f-phone"><div class="f-body"><div class="f-scr f-wa" role="group" aria-label="A WhatsApp chat with Blueroll, an example you can tap through">
          {STATUS.format("10:12")}
          <div class="f-wh"><svg viewBox="0 0 10 17" fill="none" stroke="#111b21" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8.5 1.5l-7 7 7 7"/></svg><span class="f-ava" aria-hidden="true">b</span>Blueroll</div>
          <div class="f-log"><div class="f-msg">{morning}<button type="button">Show checks</button></div></div>
          <div class="f-shade"></div><div class="f-form"></div>
        </div></div></div>"""
    qa = [
        ("Does my team need to install Blueroll?", "No. People in a WhatsApp team fill in their checks inside WhatsApp. They do not need the app, an email address or a password. Anyone who prefers the app can use the app, and it is the same list."),
        ("Do I need a WhatsApp Business account?", "No. The messages come from Blueroll’s own WhatsApp number. You add your team by phone number, each person taps Join, and nothing else is sent before they do."),
        ("What if two people fill in the same check?", "The first one to send it closes the check for everybody. The other person sees who has already done it, and when."),
        ("What happens when a fridge is too warm?", "The reading is saved, and the person is asked straight away what they did about it. Managers who use WhatsApp are told. If there is no answer after 30 minutes the person gets a reminder, and after an hour the managers are alerted."),
        ("Is there anything that has to be done in the app?", "Yes. WhatsApp does not ask for photos or initials, and a checklist with a required photo or more than 40 items is done in the app. The messages are in English, and your checklists appear in the words you wrote."),
        ("Can we use Telegram instead?", "Yes. Link your staff group and the list of checks lives in the group, with each check done by anyone in it."),
        ("How does somebody leave?", "They send the word STOP and get no more messages. You can also remove a person from the team in Settings."),
    ]
    main = f"""  <section class="f-hero f-wrap">
    {hero("Kitchen checklists, filled in on WhatsApp", "Your team already has WhatsApp open. Blueroll sends the day’s checks there, they fill them in and send, and the record is in Blueroll with a name and a time.")}
    <div class="f-stage">
      <div class="f-win">{WINBAR}<div class="f-shots"><img class="is-on" src="/assets/features/whatsapp-today.webp" width="1980" height="1142" alt="Today’s checklists in Blueroll: 1 of 5 complete, fridge and freezer temperatures still to do"><img src="/assets/features/whatsapp-done.webp" width="1980" height="1142" alt="Today’s checklists in Blueroll: 2 of 5 complete, fridge and freezer temperatures done"></div></div>
      {phone}
    </div>
    <button type="button" class="f-again" hidden>Stop, I’ll tap it myself</button>
  </section>

  <section class="f-sec f-wrap">
    <h2 class="f-head">One list in the morning, and a nudge only when it is needed</h2>
    <div class="f-day">
      <div><div class="f-chat"><div class="f-msg"><p>5 checks are due soon at Kitchen (Harbour Kitchen): Opening checks (10:00), Hot holding (14:00)…</p><time>09:00</time><span class="f-as">Show checks</span></div></div>
        <h3>In the morning</h3><p>One message an hour before the first deadline, with everything due that day. On days you are closed, nothing is sent.</p></div>
      <div><div class="f-chat"><div class="f-msg"><p>Hot holding is due at 14:00 at Kitchen (Harbour Kitchen).</p><time>14:10</time><span class="f-as">Fill in</span></div></div>
        <h3>If a check is late</h3><p>The team gets one reminder after the deadline. As soon as anybody sends the check, it is done for everybody.</p></div>
      <div><div class="f-chat"><div class="f-msg"><p>Kitchen at Harbour Kitchen today: 4 of 5 done. Missed: Cooling record.</p><time>23:00</time></div></div>
        <h3>At the end of the day</h3><p>If something was missed, the team, the owner and the managers on WhatsApp see what it was.</p></div>
    </div>
  </section>

  <section class="f-sec f-wrap">
    <div class="f-head">
      <h2>The same record as if they had used the app</h2>
      <p class="f-lead">Leo sent this check from WhatsApp at 10:14. Fridge 1 was at 9 °C, so what he did about it is saved right under the reading, in your history, your <a class="f-link" href="/compliance-reports.html">reports</a> and your <a class="f-link" href="/haccp-pack.html">HACCP Pack</a>.</p>
    </div>
    <div class="f-panel f-shot f-wide"><picture><source media="(max-width: 760px)" srcset="/assets/features/whatsapp-record-phone.webp" width="844" height="712"><img src="/assets/features/whatsapp-record.webp" width="2095" height="845" loading="lazy" alt="Fridge and freezer temperatures in Blueroll, done by Leo Hart via WhatsApp: Fridge 1 at 9 °C, action moved food to another fridge"></picture></div>
  </section>

  <section class="f-sec f-wrap f-two is-flip">
    <div>
      <h2>Set it up once, on the computer</h2>
      <ol class="f-steps">
        <li><span><b>Switch on WhatsApp checks</b> in Settings, under Messaging.</span></li>
        <li><span><b>Make a team</b> for a site and tick the checks it does.</span></li>
        <li><span><b>Add people by phone number.</b> Each one gets an invitation and taps Join.</span></li>
      </ol>
    </div>
    <div class="f-panel f-shot"><img src="/assets/features/whatsapp-team.webp" width="760" height="840" loading="lazy" alt="WhatsApp team settings in Blueroll: the switch, the checks this team does and the people in it"></div>
  </section>

  <section class="f-sec f-wrap">
    <div class="f-panel f-case">
      <div>
        <h2>How Bobo &amp; Wild does it in Clapham</h2>
        <p class="f-lead">The Clapham café keeps its daily checks in Blueroll and fills them in both ways, in the app and on WhatsApp. The closing checks for the floor and the coffee bar, the manager’s closing list and the kitchen fridge and freezer temperatures have all been sent from a WhatsApp chat.</p>
        <p class="f-lead">At Yim Wah Express, the reminder for the closing checks arrives on WhatsApp at 10 pm, the time the owner asked for. Its checks are <a class="f-link" href="/multilingual-checklists.html">in Chinese and English</a>.</p>
      </div>
      <div class="f-photo"><img src="/assets/bobo-wild.webp" width="960" height="618" loading="lazy" alt="Brunch plates and coffee on a table at Bobo &amp; Wild"></div>
    </div>
  </section>

  {faq(qa)}

  {end("Send tomorrow’s checks to WhatsApp", "Tell us which checks your team does. We set them up free, you add your team’s numbers, and the first list goes out in the morning.")}"""
    return dict(file="whatsapp-checklists.html", title="WhatsApp Checklists for Restaurant Kitchens | Blueroll", crumb="WhatsApp checklists",
                desc="Your team gets the day’s kitchen checks on WhatsApp, fills them in there and sends. Every record is in Blueroll with a name and a time. 14 days free.", main=main, faq=qa, extra="")


# ---------------------------------------------------------------- the page around them
def shell(p):
    url = BASE + p["file"]
    a, b = SKELETON.index("<!-- BEGIN SHARED SITE HEADER -->"), SKELETON.index("<!-- END SHARED SITE HEADER -->")
    head_html = SKELETON[a:b]
    c0 = head_html.index('<div id="br-crumbs"')
    c1 = head_html.index("</div>", c0) + 6
    crumbs = f'<div id="br-crumbs" class="br-crumbs" role="navigation" aria-label="Breadcrumb"><ol><li><a href="/">Blueroll</a></li><li><a href="/#features">Features</a></li><li aria-current="page">{p["crumb"]}</li></ol></div>'
    head_html = head_html[:c0] + crumbs + head_html[c1:]
    foot = SKELETON[SKELETON.index("<!-- BEGIN SHARED SITE FOOTER -->"):SKELETON.index("<!-- END SHARED SITE FOOTER -->") + len("<!-- END SHARED SITE FOOTER -->")]
    chrome = "\n".join(re.findall(r'<(?:link rel="stylesheet" href|script src)="/site-(?:chrome|header-v3)[^>]*>(?:</script>)?', SKELETON))
    plain = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t))
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": p["title"], "description": p["desc"], "inLanguage": "en-GB", "dateModified": str(date.today()),
         "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Blueroll", "item": BASE},
                        {"@type": "ListItem", "position": 2, "name": "Features", "item": BASE + "#features"}, {"@type": "ListItem", "position": 3, "name": p["crumb"], "item": url}]}},
        {"@type": "SoftwareApplication", "name": "Blueroll", "applicationCategory": "BusinessApplication", "operatingSystem": "Web, iOS, Android", "description": p["desc"],
         "offers": {"@type": "Offer", "price": "24.99", "priceCurrency": "GBP", "url": SIGNUP}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(t)}} for q, t in p["faq"]]}]}
    og = BASE + "assets/features/og-" + p["file"].replace(".html", ".jpg")
    title, desc = esc(p["title"]), esc(p["desc"])
    main = p["main"].replace(" °C", "\u00a0°C")
    out = f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta name="br-hotjar" content="on">
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script src="/cookies.js?v=4"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-ZFY0GPZYYQ');
</script>
<script src="/geo-analytics.js" defer></script>
<link rel="canonical" href="{url}">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" type="image/x-icon" href="/favicon.ico">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="2400">
<meta property="og:image:height" content="1260">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&family=Geist+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{chrome}
<style>
{CSS}</style>
</head>
<body>
{head_html}<!-- END SHARED SITE HEADER -->
<main class="f-page">
{main}
</main>
{p["extra"]}
<script>
{JS}</script>
{foot}
</body>
</html>
"""
    assert "—" not in main, p["file"]
    return out


def main():
    for p in (languages(), whatsapp()):
        (ROOT / p["file"]).write_text(shell(p), encoding="utf8")
        print(p["file"], "title", len(p["title"]), "desc", len(p["desc"]))


if __name__ == "__main__":
    main()
