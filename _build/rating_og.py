#!/usr/bin/env python3
"""Share image 1200x630 for r.html (the page our letters link to): uploads/rating/og.png.
The offer on the left, the reports screen (uploads/rating/reports.webp) running off the right edge."""
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
U = ROOT / "uploads" / "rating"
html = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@500;700;800&display=swap" rel="stylesheet">
<style>
html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#f6f5f0;font-family:Geist,sans-serif;color:#16181d}}
.t{{position:absolute;left:72px;top:96px;width:500px}}
h1{{font-size:68px;line-height:1;letter-spacing:-.045em;font-weight:800;margin:0}}
p{{font-size:27px;line-height:1.35;color:#41464d;margin:28px 0 0}}
.b{{position:absolute;left:72px;bottom:64px;font-size:30px;font-weight:800;color:#1f7a52;letter-spacing:-.02em}}
img{{position:absolute;left:620px;top:92px;width:860px;border-radius:12px;border:1px solid #dfe3e6;
     box-shadow:0 1px 2px rgba(16,24,40,.08),0 34px 60px -28px rgba(16,24,40,.45)}}
</style></head><body>
<div class="t"><h1>Free setup of your daily food safety checks</h1>
<p>Your team ticks them off on their phones. Every record saved for the inspector.</p></div>
<div class="b">blueroll</div>
<img src="{(U/'reports.webp').as_uri()}">
</body></html>"""
with tempfile.TemporaryDirectory() as d:
    page = Path(d) / "og.html"
    page.write_text(html, encoding="utf-8")
    png = U / "og.png"
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                    "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=8000",
                    f"--user-data-dir={d}/chrome", "--window-size=1200,630", f"--screenshot={png}", page.as_uri()],
                   check=True, capture_output=True)
print(png, png.stat().st_size)
