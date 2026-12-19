#!/usr/bin/env bash
# Build report/HW1.pdf from the markdown sources in report/.
#   ./build.sh            -> report/HW1.pdf
# Requires: pandoc, chromium (or google-chrome-stable).
set -euo pipefail
cd "$(dirname "$0")"

OUT_PDF="report/HW1.pdf"
BUILD="build"
HTML="$BUILD/report.html"

mkdir -p "$BUILD"

# order matters: cover, then exercises, then appendix
FILES=(
  report/00-cover.md
  report/ex1.md
  report/ex2.md
  report/ex3.md
  report/ex4.md
  report/10-appendix.md
)
for f in "${FILES[@]}"; do [[ -f "$f" ]] || { echo "missing: $f" >&2; exit 1; }; done

# single merged markdown source (same order as the pdf)
cat "${FILES[@]}" > report/HW1.md

# ---- RTL template -----------------------------------------------------------
cat > "$BUILD/template.html" <<'TPL'
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<title>$pagetitle$</title>
$for(css)$<link rel="stylesheet" href="$css$">$endfor$
</head>
<body>
$body$
</body>
</html>
TPL

# ---- stylesheet -------------------------------------------------------------
cat > "$BUILD/style.css" <<'CSS'
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
:root { --ink:#1a1a1a; --muted:#555; --line:#c9c9c9; --accent:#0b5f6b; --code:#f4f4f4; }
* { box-sizing: border-box; }
html { font-size: 11.2pt; }
body {
  font-family: "Vazirmatn", "Noto Naskh Arabic", "Noto Sans Arabic", serif;
  color: var(--ink); line-height: 1.85; text-align: right;
  margin: 0; padding: 0;
}
h1, h2, h3, h4 { line-height: 1.5; break-after: avoid; }
h1 { font-size: 1.45rem; border-bottom: 3px solid var(--accent); padding-bottom: .3em; margin: 1.4em 0 .7em; break-before: page; }
h1:first-of-type { break-before: avoid; }
h2 { font-size: 1.15rem; margin: 1.2em 0 .45em; color: var(--accent); }
h3 { font-size: 1.02rem; margin: 1em 0 .35em; }
p, li { text-align: right; }
ul, ol { padding-right: 1.5em; padding-left: 0; }
li { margin: .18em 0; }
a { color: var(--accent); text-decoration: none; word-break: break-all; }
strong { font-weight: 700; }
hr { border: 0; border-top: 1px solid var(--line); margin: 1.6em 0; }
table { border-collapse: collapse; width: 100%; margin: .9em 0 1.2em; font-size: .88rem; }
colgroup { display: none; }   /* pandoc emits equal col widths; let content decide */
th, td { border: 1px solid var(--line); padding: .38em .5em; vertical-align: top; text-align: right; overflow-wrap: break-word; }
td code { overflow-wrap: anywhere; }
th { background: #eef3f4; font-weight: 700; }
tr { break-inside: avoid; }
td code, th code { font-size: .8rem; }
code {
  font-family: "JetBrainsMono Nerd Font", "DejaVu Sans Mono", monospace;
  background: var(--code); padding: .08em .28em; border-radius: 3px;
  font-size: .82rem; direction: ltr; unicode-bidi: embed;
}
pre {
  background: var(--code); border: 1px solid var(--line); border-right: 4px solid var(--accent);
  border-radius: 4px; padding: .6em .8em; overflow-x: auto; white-space: pre-wrap;
  direction: ltr; text-align: left; break-inside: avoid; page-break-inside: avoid;
}
pre code { background: none; padding: 0; font-size: .78rem; line-height: 1.55; }
blockquote {
  margin: .8em 0; padding: .55em .9em; border-right: 4px solid #d9a441;
  background: #fdf7ea; color: #3b3222;
}
blockquote p { margin: .2em 0; }
.cover { text-align: center; margin: 22mm 0 14mm; break-after: page; }
.cover h1 { border: 0; font-size: 1.9rem; margin: 0 0 .5em; break-before: avoid; }
.cover .sub { color: var(--muted); font-size: 1rem; }
figure { margin: 1em 0; text-align: center; break-inside: avoid; }
img { max-width: 100%; border: 1px solid var(--line); }
figcaption { font-size: .85rem; color: var(--muted); }
.statusbox { border: 1px solid #d9a441; background: #fdf7ea; padding: .7em .9em; margin: 1em 0; }
CSS

# ---- pandoc -----------------------------------------------------------------
PANDOC="$(command -v pandoc || true)"
[[ -n "$PANDOC" ]] || PANDOC="$HOME/.local/bin/pandoc"
[[ -x "$PANDOC" ]] || { echo "pandoc not found (pacman is blocked here; use the static tarball in ~/.local/bin)" >&2; exit 1; }

"$PANDOC" "${FILES[@]}" \
  --from=markdown+pipe_tables+backtick_code_blocks+raw_html+fenced_divs+task_lists \
  --to=html5 \
  --template="$BUILD/template.html" \
  --css="style.css" \
  --metadata title="تمرین اول — درس تشخیص نفوذ" \
  --metadata pagetitle="HW1 — تشخیص نفوذ" \
  --standalone \
  --output="$HTML"

# ---- html -> pdf ------------------------------------------------------------
BROWSER="$(command -v chromium || command -v google-chrome-stable || command -v chromium-browser)"
"$BROWSER" \
  --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer \
  --virtual-time-budget=15000 \
  --print-to-pdf="$OUT_PDF" \
  "file://$(pwd)/$HTML" 2>/dev/null

[[ -s "$OUT_PDF" ]] || { echo "pdf build failed" >&2; exit 1; }
echo "OK -> $OUT_PDF ($(du -h "$OUT_PDF" | cut -f1), $(pdfinfo "$OUT_PDF" 2>/dev/null | awk '/^Pages/{print $2}') pages)"
