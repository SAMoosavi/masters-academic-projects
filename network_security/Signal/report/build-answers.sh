#!/usr/bin/env bash
# Build the Persian answer PDF from work/answers/qNN.md
set -euo pipefail
cd "$(dirname "$0")"

mkdir -p answers .build
python3 - <<'EOF'
import re, glob, os
# Turn bare multi-letter identifiers inside math into \text{...} so that
# Typst renders them as one word instead of spaced single letters.
for f in sorted(glob.glob('../work/answers/q*.md')) + ['../work/answers/short.md']:
    s = open(f, encoding='utf8').read()
    def conv(m):
        body = m.group(1) if m.group(1) is not None else m.group(2)
        cmds = []
        def protect(mm):
            cmds.append(mm.group(0))
            return '\x00%d\x00' % (len(cmds) - 1)
        body = re.sub(r'\\text\{[^{}]*\}|\\[A-Za-z]+', protect, body)
        body = re.sub(r'([A-Za-z]{2,})', r'\\text{\1}', body)
        body = re.sub(r'\x00(\d+)\x00', lambda mm: cmds[int(mm.group(1))], body)
        wrap = '$$' if m.group(1) is not None else '$'
        return wrap + body + wrap
    s = re.sub(r'\$\$(.+?)\$\$|\$(.+?)\$', conv, s, flags=re.S)
    open(os.path.join('.build', os.path.basename(f)), 'w', encoding='utf8').write(s)
EOF

for n in 01 02 03 04 05 06 07 08 09 10; do
  src=".build/q${n}.md"
  [ -f "$src" ] || { echo "missing $src"; exit 1; }
  pandoc "$src" -f markdown -t typst -o "answers/q${n}.typ"
done
pandoc .build/short.md -f markdown -t typst -o answers/short.typ

python3 - <<'EOF'
import re, glob
for f in sorted(glob.glob('answers/q*.typ')) + ['answers/short.typ']:
    s = open(f, encoding='utf8').read()
    # drop pandoc heading labels (Persian labels are noise)
    s = re.sub(r'^<[^>\n]+>\s*$', '', s, flags=re.M)
    # drop a leading duplicate question heading
    lines = s.splitlines()
    if lines and lines[0].startswith('==') and ('پرسش' in lines[0] or 'پاسخ' in lines[0]):
        lines = lines[1:]
        while lines and not lines[0].strip():
            lines = lines[1:]
    s = "\n".join(lines)
    # included files resolve paths relative to themselves
    s = s.replace('image("img/', 'image("../img/')
    # tables inside figures cannot break across pages: unwrap them
    s = s.replace('#figure(\n  align(center)[#table(', '#table(')
    s = s.replace('\n  )]\n  , kind: table\n  )', '\n  )')
    # give wide tables a sensible column distribution
    s = re.sub(r'columns: \((20%, ){4}20%\)', 'columns: (auto, auto, 1fr, 1fr, auto)', s)
    if f.endswith('q06.typ'):
        s = s.replace('columns: (33.33%, 33.33%, 33.33%)', 'columns: (18%, 30%, 52%)')
    if f.endswith('q07.typ'):
        s = s.replace('columns: (50%, 50%)', 'columns: (30%, 70%)')
    if f.endswith('q10.typ'):
        s = s.replace('columns: (25%, 25%, 25%, 25%)', 'columns: (12%, 34%, 26%, 28%)')
    if f.endswith('short.typ'):
        # one numbered heading per question, and readable table widths
        s = re.sub(r'^== ', '= ', s, flags=re.M)
        s = s.replace('columns: (33.33%, 33.33%, 33.33%)', 'columns: (24%, 16%, 60%)')
        s = s.replace('columns: (50%, 50%)', 'columns: (34%, 66%)')
    open(f, 'w', encoding='utf8').write(s)
EOF

typst compile main.typ Signal-Answers-FA.pdf
typst compile short.typ Signal-Answers-Short-FA.pdf
echo "built: $(pwd)/Signal-Answers-FA.pdf and Signal-Answers-Short-FA.pdf"
