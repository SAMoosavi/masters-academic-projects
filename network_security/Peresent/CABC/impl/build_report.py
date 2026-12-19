#!/usr/bin/env python3
"""report.md -> report.html (RTL) -> CABC-implementation-report.pdf"""
import os
import subprocess

import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/home/sam/.config/opencode/skills/persian-writing/assets/fonts"

body = markdown.markdown(open(os.path.join(HERE, "report.md"), encoding="utf-8").read(),
                         extensions=["tables", "sane_lists", "fenced_code"])

tpl = """<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<title>CABC: پیاده‌سازی و شبیه‌سازی</title>
<style>
@font-face {{ font-family: Vazirmatn; src: url("file://{f}/Vazirmatn-Regular.ttf"); font-weight: 400; }}
@font-face {{ font-family: Vazirmatn; src: url("file://{f}/Vazirmatn-Bold.ttf"); font-weight: 700; }}
@font-face {{ font-family: Vazirmatn; src: url("file://{f}/Vazirmatn-Black.ttf"); font-weight: 900; }}
@font-face {{ font-family: Vazirmatn; src: url("file://{f}/Vazirmatn-Medium.ttf"); font-weight: 500; }}
:root {{ --ink:#1f2328; --muted:#6b7280; --line:#e4e7eb; --wash:#f6f7f5; --accent:#0E5C4A; }}
* {{ box-sizing: border-box; }}
body {{
  font-family: Vazirmatn, sans-serif; direction: rtl; text-align: right;
  color: var(--ink); background: #fff; margin: 0 auto; padding: 56px 64px 96px;
  max-width: 920px; font-size: 15px; line-height: 1.95;
}}
h1 {{ font-size: 28px; font-weight: 900; line-height: 1.5; margin: 0 0 18px;
      padding-bottom: 14px; border-bottom: 2px solid var(--accent); }}
h2 {{ font-size: 19px; font-weight: 700; margin: 40px 0 14px; padding-top: 16px;
      border-top: 1px solid var(--line); color: var(--accent); page-break-after: avoid; }}
p {{ margin: 0 0 12px; }}
strong {{ font-weight: 700; }}
hr {{ border: 0; border-top: 1px solid var(--line); margin: 32px 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 14px 0 20px; font-size: 13.5px;
         direction: rtl; }}
th, td {{ border-bottom: 1px solid var(--line); padding: 7px 10px; text-align: right;
          vertical-align: top; }}
th {{ font-weight: 700; border-bottom: 1.5px solid var(--ink); background: var(--wash); }}
tr {{ page-break-inside: avoid; }}
code {{ font-family: "DejaVu Sans Mono", monospace; background: var(--wash); padding: 1px 5px;
        border-radius: 3px; font-size: 12.5px; direction: ltr; display: inline-block; }}
pre {{ background: var(--wash); border-radius: 6px; padding: 12px 16px; overflow: auto;
       direction: ltr; text-align: left; font-size: 12.5px; }}
pre code {{ background: none; padding: 0; }}
img {{ max-width: 100%; display: block; margin: 10px auto 4px; border: 1px solid var(--line);
       border-radius: 6px; }}
img + em, p > img + em {{ }}
h2 + p img {{ }}
figure {{ margin: 0; }}
@page {{ size: A4; margin: 18mm 16mm; }}
@media print {{
  body {{ padding: 0; max-width: none; font-size: 11pt; line-height: 1.85; }}
  h1 {{ font-size: 20pt; }}
  h2 {{ font-size: 13.5pt; margin-top: 20pt; }}
  table {{ font-size: 9.5pt; }}
  img {{ page-break-inside: avoid; max-height: 78mm; width: auto; }}
}}
</style>
</head>
<body>
{body}
</body>
</html>
"""

html = os.path.join(HERE, "report.html")
open(html, "w", encoding="utf-8").write(tpl.format(f=FD, body=body))
print("wrote report.html")
pdf = os.path.join(HERE, "CABC-implementation-report.pdf")
subprocess.run(["google-chrome-stable", "--headless", "--disable-gpu", "--no-sandbox",
                "--no-pdf-header-footer", f"--print-to-pdf={pdf}", html], check=False)
print("wrote", pdf, os.path.getsize(pdf), "bytes")
