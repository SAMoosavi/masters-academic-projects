#!/usr/bin/env python3
"""Mechanical gate for the deck: RTL flags, cs typeface, text fit, bounds."""
import sys, os
from pptx import Presentation
from pptx.util import Emu
from PIL import ImageFont

F = "/home/sam/.config/opencode/skills/persian-writing/assets/fonts/Vazirmatn-%s.ttf"
_cache = {}
def font(size, bold):
    key = (int(size), bold)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(F % ("Bold" if bold else "Regular"), int(size))
    return _cache[key]

def lines_for(text, size, bold, width_in):
    f = font(size, bold); limit = width_in * 72; n, cur = 1, ""
    for w in text.split(" "):
        t = w if not cur else cur + " " + w
        if f.getlength(t) > limit and cur:
            n += 1; cur = w
        else:
            cur = t
    return n

def rich_lines(p, width_in):
    """Line count honouring per-run font sizes."""
    limit = width_in * 72
    n, cur = 1, 0.0
    for r in p.runs:
        size = r.font.size.pt if r.font.size else 18
        bold = bool(r.font.bold)
        for w in r.text.split(" "):
            adv = font(size, bold).getlength(w if not cur else " " + w)
            if cur + adv > limit and cur:
                n += 1; cur = adv
            else:
                cur += adv
    return n

def main(path):
    prs = Presentation(path)
    W, H = prs.slide_width, prs.slide_height
    problems = []
    for idx, slide in enumerate(prs.slides, 1):
        for sh in slide.shapes:
            if sh.left is None: continue
            r, b = sh.left + sh.width, sh.top + sh.height
            if sh.name.startswith("deco"): continue
            if sh.left < 0 or sh.top < 0 or r > W + 1000 or b > H + 1000:
                problems.append(f"s{idx}: shape out of bounds ({sh.name})")
            if not sh.has_text_frame: continue
            tf = sh.text_frame
            if not tf.text.strip(): continue
            wid = (sh.width - tf.margin_left - tf.margin_right) / 914400
            need = 0.0
            for p in tf.paragraphs:
                if not p.runs: continue
                size = max((r.font.size.pt for r in p.runs if r.font.size), default=18)
                bold = any(r.font.bold for r in p.runs)
                txt = "".join(r.text for r in p.runs)
                ls = p.line_spacing or 1.0
                need += rich_lines(p, wid) * size * ls / 72
                need += ((p.space_before.pt if p.space_before else 0) +
                         (p.space_after.pt if p.space_after else 0)) / 72
            have = sh.height / 914400
            if need > have + 0.06:
                problems.append(f"s{idx}: text needs {need:.2f}in in {have:.2f}in box "
                                f"«{tf.text.strip()[:38]}»")
            if sh.name != "foot" and b / 914400 > 6.95 and sh.top / 914400 < 6.9:
                problems.append(f"s{idx}: text reaches y={b/914400:.2f}in (footer band) "
                                f"«{tf.text.strip()[:30]}»")
    # RTL + cs typeface
    bad_rtl = bad_cs = 0
    for slide in prs.slides:
        for sh in slide.shapes:
            if not sh.has_text_frame: continue
            for p in sh.text_frame.paragraphs:
                if not p.runs: continue
                if p._p.find('{http://schemas.openxmlformats.org/drawingml/2006/main}pPr') is not None:
                    if p._p.pPr.get('rtl') != '1': bad_rtl += 1
                else:
                    bad_rtl += 1
                for r in p.runs:
                    cs = r._r.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}cs')
                    if cs is None or cs.get('typeface') != 'Vazirmatn': bad_cs += 1
    print(f"slides: {len(prs.slides.__iter__.__self__._sldIdLst)}  paragraphs without rtl: {bad_rtl}  runs without cs=Vazirmatn: {bad_cs}")
    if problems:
        print("PROBLEMS:")
        for p in problems: print("  " + p)
    else:
        print("no fit/bounds problems")
    return 1 if problems or bad_rtl or bad_cs else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "../CABC-slides.pptx"))
