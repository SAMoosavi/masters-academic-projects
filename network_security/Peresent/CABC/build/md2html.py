#!/usr/bin/env python3
"""presenter-notes.md -> RTL print-ready HTML."""
import os, markdown

HERE = os.path.dirname(os.path.abspath(__file__))
FDIR = "/home/sam/.config/opencode/skills/persian-writing/assets/fonts"
src = os.path.join(HERE, "..", "presenter-notes.md")
out = os.path.join(HERE, "..", "presenter-notes.html")

body = markdown.markdown(open(src, encoding="utf-8").read(),
                         extensions=["tables", "sane_lists"])

tpl = """<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<title>متن ارائه: CABC</title>
<style>
@font-face {{ font-family: Vazirmatn; src: url("file://{f}/Vazirmatn-Regular.ttf"); font-weight: 400; }}
@font-face {{ font-family: Vazirmatn; src: url("file://{f}/Vazirmatn-Bold.ttf"); font-weight: 700; }}
@font-face {{ font-family: Vazirmatn; src: url("file://{f}/Vazirmatn-Black.ttf"); font-weight: 900; }}
:root {{ --ink:#1f2328; --muted:#6b7280; --line:#e4e7eb; --wash:#f5f6f8; }}
* {{ box-sizing: border-box; }}
body {{
  font-family: Vazirmatn, sans-serif; direction: rtl; text-align: right;
  color: var(--ink); background: #fff; margin: 0 auto; padding: 56px 64px 96px;
  max-width: 900px; font-size: 15px; line-height: 1.95; font-weight: 400;
}}
h1 {{ font-size: 30px; font-weight: 900; line-height: 1.4; margin: 0 0 28px;
      padding-bottom: 14px; border-bottom: 2px solid var(--ink); }}
h2 {{ font-size: 20px; font-weight: 700; margin: 44px 0 14px; padding-top: 10px;
      border-top: 1px solid var(--line); page-break-after: avoid; }}
h1 + p, h2 + p {{ margin-top: 0; }}
p {{ margin: 0 0 12px; }}
strong {{ font-weight: 700; }}
hr {{ border: 0; border-top: 1px solid var(--line); margin: 36px 0; }}
blockquote {{
  margin: 10px 0 18px; padding: 14px 22px 14px 18px;
  border-right: 3px solid var(--ink); background: var(--wash);
  font-size: 16.5px; line-height: 2.05; page-break-inside: avoid;
}}
blockquote p {{ margin: 0 0 10px; }}
blockquote p:last-child {{ margin-bottom: 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 14px 0 22px; font-size: 13.5px; }}
th, td {{ border-bottom: 1px solid var(--line); padding: 7px 10px; text-align: right; }}
th {{ font-weight: 700; border-bottom: 1.5px solid var(--ink); }}
code {{ font-family: inherit; background: var(--wash); padding: 1px 5px; border-radius: 3px; font-size: 13.5px; }}
ul, ol {{ padding-right: 22px; margin: 0 0 14px; }}
li {{ margin-bottom: 6px; }}
a {{ color: inherit; }}
@page {{ size: A4; margin: 18mm 16mm; }}
@media print {{
  body {{ padding: 0; max-width: none; font-size: 11.5pt; line-height: 1.85; }}
  h1 {{ font-size: 20pt; }}
  h2 {{ font-size: 14pt; margin-top: 22pt; }}
  blockquote {{ background: none; border-right-width: 2px; font-size: 12pt; }}
  table {{ font-size: 9.5pt; }}
  tr, blockquote, li {{ page-break-inside: avoid; }}
}}
</style>
</head>
<body>
{body}
</body>
</html>
"""
open(out, "w", encoding="utf-8").write(tpl.format(f=FDIR, body=body))
print("wrote", os.path.normpath(out))
