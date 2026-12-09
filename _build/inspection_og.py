#!/usr/bin/env python3
"""Share image 1200x630 for restaurant-health-inspection-checklist.html: uploads/inspection/og.png.
Run from the repo root after build_inspection_page.py (it needs uploads/inspection/page-0N.webp)."""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
U = ROOT / "uploads" / "inspection"
html = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@500;700;800&display=swap" rel="stylesheet">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#f6f5f0;font-family:Geist,sans-serif;color:#16181d}}
.t{{position:absolute;left:72px;top:92px;width:580px}}
.k{{font-size:24px;color:#1f7a52;font-weight:700}}
h1{{font-size:72px;line-height:.98;letter-spacing:-.045em;font-weight:800;margin:18px 0 0}}
p{{font-size:27px;line-height:1.35;color:#41464d;margin:26px 0 0}}
.b{{position:absolute;left:72px;bottom:64px;font-size:30px;font-weight:800;color:#1f7a52;letter-spacing:-.02em}}
img{{position:absolute;width:330px;border-radius:4px;box-shadow:0 1px 2px rgba(16,24,40,.08),0 34px 60px -28px rgba(16,24,40,.5);background:#fff}}
.a{{left:700px;top:78px;transform:rotate(-4deg);z-index:2}}
.c{{left:850px;top:40px;transform:rotate(3deg)}}
</style></head><body>
<div class="t"><div class="k">Free PDF, FDA Food Code 2026</div><h1>Restaurant health inspection checklist</h1>
<p>24 checks in the inspector&rsquo;s order, a filled-in example and a corrective action log.</p></div>
<div class="b">blueroll</div>
<img class="c" src="{(U/'page-03.webp').as_uri()}"><img class="a" src="{(U/'page-02.webp').as_uri()}">
</body></html>"""
with tempfile.TemporaryDirectory() as d:
    page = Path(d) / "og.html"
    page.write_text(html, encoding="utf-8")
    png = U / "og.png"
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                    "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=8000",
                    "--window-size=1200,630", f"--screenshot={png}", page.as_uri()], check=True, capture_output=True)
print(png, png.stat().st_size)
