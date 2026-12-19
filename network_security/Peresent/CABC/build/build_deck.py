#!/usr/bin/env python3
"""Build the CABC Persian deck: content.json + notes.json -> ../CABC-slides.pptx"""
import json, os, sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image, ImageFont
import anim

STATIC = "--static" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "Vazirmatn"
FDIR = "/home/sam/.config/opencode/skills/persian-writing/assets/fonts"

PAPER   = RGBColor(0xF8, 0xF6, 0xF1)
INK     = RGBColor(0x16, 0x19, 0x1D)
MUTED   = RGBColor(0x6E, 0x74, 0x79)
LINE    = RGBColor(0xE2, 0xDD, 0xD2)
WASH    = RGBColor(0xF0, 0xED, 0xE4)
ACCENT  = RGBColor(0x0E, 0x5C, 0x4A)
ACC_SOFT= RGBColor(0xE6, 0xEF, 0xEA)
AMBER   = RGBColor(0xA8, 0x70, 0x1C)
DARK    = RGBColor(0x0E, 0x13, 0x17)
DARK2   = RGBColor(0x22, 0x2A, 0x30)
ON_DARK = RGBColor(0xF8, 0xF6, 0xF1)
ON_DARK2= RGBColor(0xC6, 0xCC, 0xC8)
ACC_LT  = RGBColor(0x6F, 0xAE, 0x97)

SW, SH, M = 13.333, 7.5, 0.85
RIGHT = SW - M
W = RIGHT - M
LIMIT = 6.78

def fa(n):
    return str(n).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))

# ---------- primitives ----------
def bg(slide, color):
    f = slide.background.fill
    f.solid(); f.fore_color.rgb = color

def rtl(p, align=PP_ALIGN.RIGHT):
    p.alignment = align
    p._p.get_or_add_pPr().set('rtl', '1')

def fa_run(run, size, bold=False, color=INK, font=FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rPr.set('lang', 'fa-IR')
    cs = rPr.find(qn('a:cs'))
    if cs is None:
        cs = etree.SubElement(rPr, qn('a:cs'))
    cs.set('typeface', font)

def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    shp = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = shp.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return shp

def para(tf, first, text, size=18, bold=False, color=INK, align=PP_ALIGN.RIGHT,
         before=0, after=0, spacing=1.4, bullet=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    rtl(p, align)
    p.space_before = Pt(before)
    p.space_after = Pt(after)
    p.line_spacing = spacing
    if bullet:
        pPr = p._p.get_or_add_pPr()
        pPr.set('marL', '201168'); pPr.set('indent', '-201168')
        text = "•  " + text
    r = p.add_run(); r.text = text
    fa_run(r, size, bold, color)
    return p

def p_box(slide, x, y, w, h, text, size=18, bold=False, color=INK,
          align=PP_ALIGN.RIGHT, spacing=1.4, anchor=MSO_ANCHOR.TOP):
    shp = textbox(slide, x, y, w, h, anchor)
    para(shp.text_frame, True, text, size, bold, color, align, spacing=spacing)
    return shp.shape_id

def rule(slide, x, y, w, color=LINE, h=0.014):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = color
    s.line.fill.background(); s.shadow.inherit = False
    return s

def picture(slide, name, x, y, w, h, pad=0.09):
    """Draws a white plate sized to the image, then the image. Returns [plate_id, pic_id]."""
    path = os.path.join(HERE, "fig", name)
    iw, ih = Image.open(path).size
    sc = min(w / iw, h / ih)
    pw, ph = iw * sc, ih * sc
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    pl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(px - pad), Inches(py - pad),
                                Inches(pw + 2 * pad), Inches(ph + 2 * pad))
    pl.fill.solid(); pl.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    pl.line.color.rgb = LINE; pl.line.width = Pt(0.75); pl.shadow.inherit = False
    pic = slide.shapes.add_picture(path, Inches(px), Inches(py), Inches(pw), Inches(ph))
    return [pl.shape_id, pic.shape_id]

_fonts = {}
def wrapped_lines(text, size, width_in):
    key = round(size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(os.path.join(FDIR, "Vazirmatn-Regular.ttf"), key)
    f = _fonts[key]
    limit = width_in * 72
    lines, cur = 1, ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if f.getlength(trial) > limit and cur:
            lines += 1; cur = word
        else:
            cur = trial
    return lines

def seq(ids, step=170, start=0):
    return [(i, start + n * step) for n, i in enumerate(ids)]

# ---------- shared blocks ----------
def chrome(slide, d, idx, total):
    ids = [p_box(slide, M, 0.42, W, 0.26, d["kicker"], 10.5, True, ACCENT),
           p_box(slide, M, 0.72, W, 0.82, d["title"], 29, True, INK, spacing=1.16)]
    rule(slide, M, 1.60, W, LINE, 0.012)
    rule(slide, RIGHT - 1.3, 1.57, 1.3, ACCENT, 0.05)
    rule(slide, M, 7.08, W, LINE, 0.02)
    fw = W * idx / total
    rule(slide, RIGHT - fw, 7.08, fw, ACCENT, 0.02)
    num = p_box(slide, M, 6.88, 1.0, 0.22, fa(idx), 10, False, MUTED, PP_ALIGN.LEFT)
    ft = p_box(slide, 3.4, 6.88, RIGHT - 3.4, 0.22, d["_footer"], 8.5, False, MUTED)
    for shp in slide.shapes:
        if shp.shape_id in (num, ft):
            shp.name = "foot"
    return ids

def callout(slide, text, y=6.06, h=0.7, size=14):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(y), Inches(W), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = ACC_SOFT
    s.line.fill.background(); s.shadow.inherit = False
    rule(slide, RIGHT - 0.055, y, 0.055, ACCENT, h)
    tf = textbox(slide, M + 0.24, y, W - 0.46, h, MSO_ANCHOR.MIDDLE).text_frame
    para(tf, True, text, size, False, INK, spacing=1.35)
    return s.shape_id

def bullets(slide, items, x, y, w, size=19.5, gap=16, formula=16.5):
    """One textbox per item so each can fade in on its own."""
    ids, cy = [], y
    for it in items:
        if it["k"] == "n":
            sz, al, sp, bold, col = size, PP_ALIGN.RIGHT, 1.3, True, INK
        elif it["k"] == "f":
            sz, al, sp, bold, col = formula, PP_ALIGN.CENTER, 1.3, False, INK
        else:
            sz, al, sp, bold, col = size, PP_ALIGN.RIGHT, 1.62, False, INK
        inner = w - 0.30 if it["k"] == "b" else w
        hh = wrapped_lines(it["t"], sz, inner) * sz * sp / 72
        shp = textbox(slide, x, cy, w, hh + 0.06)
        para(shp.text_frame, True, it["t"], sz, bold, col, al, spacing=sp,
             bullet=(it["k"] == "b"))
        ids.append(shp.shape_id)
        cy += hh + gap / 72
    return ids, cy - gap / 72

# ---------- layouts ----------
def lay_title(slide, d):
    bg(slide, DARK)
    for x, y, sz, col, wd in ((-1.5, 5.1, 4.6, DARK2, 1.4), (-3.3, 3.3, 8.2, DARK2, 1.4)):
        o = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(sz), Inches(sz))
        o.fill.background(); o.line.color.rgb = col; o.line.width = Pt(wd)
        o.shadow.inherit = False
        o.name = "deco"
    k = p_box(slide, 5.2, 1.02, RIGHT - 5.2, 0.3, d["kicker"], 11, True, ACC_LT)
    t = p_box(slide, 5.2, 1.36, RIGHT - 5.2, 1.9, d["title"], 112, True, ON_DARK,
              spacing=0.95)
    rule(slide, RIGHT - 4.95, 3.34, 4.95, ACC_LT, 0.08)
    sub = textbox(slide, 5.2, 3.78, RIGHT - 5.2, 1.4).text_frame
    for i, line in enumerate(d["subtitle"]):
        para(sub, i == 0, line, 23, False, ON_DARK2, spacing=1.5)
    meta = textbox(slide, 5.2, 5.55, RIGHT - 5.2, 1.1).text_frame
    for i, line in enumerate(d["meta"]):
        para(meta, i == 0, line, 11.5, i == 0, ON_DARK if i == 0 else MUTED,
             spacing=1.5, after=4)
    return [], [], 6.75, 7.0

def lay_bullets(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    has_c = bool(d.get("callout"))
    ids, bottom = bullets(slide, d["body"], M, 1.95, W)
    clicks = [seq(ids, 170)]
    if has_c:
        clicks.append([(callout(slide, d["callout"]), 0)])
    return auto, clicks, bottom, LIMIT

def lay_cards3(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    gap, n = 0.28, len(d["cards"])
    w = (W - gap * (n - 1)) / n
    ids = []
    for i, c in enumerate(d["cards"]):
        x = RIGHT - w - i * (w + gap)
        s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(1.98),
                                   Inches(w), Inches(3.28))
        s.fill.solid(); s.fill.fore_color.rgb = WASH
        s.line.fill.background(); s.shadow.inherit = False
        tf = s.text_frame
        tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.28)
        tf.margin_top = tf.margin_bottom = Inches(0.2)
        para(tf, True, c["h"], 17.5, True, INK, spacing=1.3)
        para(tf, False, c["s"], 13.5, False, MUTED, before=12, spacing=1.5)
        if c.get("w"):
            para(tf, False, c["w"], 13.5, False, MUTED, before=10, spacing=1.5)
        bar = rule(slide, x, 1.98, w, ACCENT, 0.05)
        ids += [bar.shape_id, s.shape_id]
    clicks = [[(ids[i], (i // 2) * 220) for i in range(len(ids))]]
    clicks.append([(callout(slide, d["callout"], y=5.62, h=0.86, size=14.5), 0)])
    return auto, clicks, 5.6, LIMIT

def lay_numbered3(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    ids = []
    for i, it in enumerate(d["items"]):
        y = 1.98 + i * 1.55
        ids.append(p_box(slide, RIGHT - 0.8, y - 0.06, 0.8, 0.7, fa(i + 1), 32, True,
                         ACCENT, PP_ALIGN.LEFT, spacing=1.0))
        ids.append(p_box(slide, M, y, W - 1.3, 0.42, it["h"], 20, True, INK, spacing=1.2))
        ids.append(p_box(slide, M, y + 0.48, W - 1.3, 0.6, it["s"], 14.5, False, MUTED,
                         spacing=1.45))
        if i < 2:
            rule(slide, M, y + 1.32, W, LINE, 0.01)
    clicks = [seq(ids, 120)]
    return auto, clicks, 1.98 + 2 * 1.55 + 1.1, LIMIT

def lay_bullets_fig(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    fw, fh = 4.95, 3.55
    fid = picture(slide, d["fig"], M, 2.0, fw, fh)
    p_box(slide, M, 5.66, fw, 0.28, d["figcap"], 9.5, False, MUTED, PP_ALIGN.CENTER)
    x = M + fw + 0.55
    ids, bottom = bullets(slide, d["body"], x, 1.98, RIGHT - x, size=16.5, gap=15)
    return auto + fid, [seq(ids, 170)], bottom, LIMIT

def lay_twocol(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    gap = 0.5
    w = (W - gap) / 2
    groups = []
    bottom = 0
    for side, x, col in (("right", RIGHT - w, ACCENT),
                         ("left", M, AMBER if d.get("left_tint") == "amber" else ACCENT)):
        c = d[side]
        p_box(slide, x, 1.92, w, 0.34, c["h"], 16, True, col)
        rule(slide, x, 2.32, w, col, 0.03)
        ids, b = bullets(slide, [{"k": "b", "t": t} for t in c["items"]],
                         x, 2.5, w, size=16, gap=13)
        groups.append(seq(ids, 160))
        bottom = max(bottom, b)
    if d.get("callout"):
        groups.append([(callout(slide, d["callout"], y=6.02, h=0.74), 0)])
    return auto, groups, bottom, LIMIT

def lay_cards6(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    gap, w, h = 0.26, (W - 0.52) / 3, 1.76
    ids = []
    for i, c in enumerate(d["cards"]):
        col, row = i % 3, i // 3
        x = RIGHT - w - col * (w + gap)
        y = 1.98 + row * (h + 0.26)
        s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                   Inches(w), Inches(h))
        s.fill.solid(); s.fill.fore_color.rgb = WASH
        s.line.fill.background(); s.shadow.inherit = False
        tf = s.text_frame
        tf.word_wrap = True; tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.22)
        tf.margin_top = tf.margin_bottom = Inches(0.14)
        para(tf, True, c["h"], 15.5, True, INK, spacing=1.2)
        para(tf, False, c["s"], 12.5, False, MUTED, before=8, spacing=1.4)
        bar = rule(slide, x, y, w, ACCENT, 0.04)
        ids += [bar.shape_id, s.shape_id]
    clicks = [[(ids[i], (i // 6) * 260) for i in range(len(ids))]]
    clicks.append([(callout(slide, d["callout"], y=5.96, h=0.68, size=13.5), 0)])
    return auto, clicks, 1.98 + 2 * h + 0.26, LIMIT

def lay_stat_fig(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    big = p_box(slide, M, 1.9, 4.9, 1.0, d["stat"], 66, True, ACCENT, spacing=1.0)
    sub = p_box(slide, M, 2.94, 4.9, 0.3, d["stat_sub"], 13.5, False, MUTED)
    # one badge per line: a "·" between an RTL number and a trailing Latin name
    # lets the bidi algorithm swap the two halves.
    bad = [p_box(slide, M, 3.20 + i * 0.24, 4.9, 0.26, b, 12, True, INK)
           for i, b in enumerate(d["stat_badges"])]
    fid = picture(slide, d["fig"], M, 3.78, 4.9, 2.34)
    p_box(slide, M, 6.2, 4.9, 0.26, d["figcap"], 9.5, False, MUTED, PP_ALIGN.CENTER)
    x = M + 5.3
    ids, bottom = bullets(slide, d["body"], x, 1.95, RIGHT - x, size=16, gap=13)
    return auto + [big, sub] + bad + fid, [seq(ids, 170)], bottom, LIMIT

def lay_refs(slide, d):
    auto = chrome(slide, d, d["_idx"], d["_total"])
    ids = []
    for i, it in enumerate(d["items"]):
        ids.append(p_box(slide, M, 2.0 + i * 0.74, W, 0.55, it, 14, False, INK, spacing=1.5))
    clicks = [seq(ids, 150), [(callout(slide, d["callout"], y=6.06, h=0.7, size=13), 0)]]
    return auto, clicks, 2.0 + 5 * 0.74, LIMIT

LAYOUTS = {"title": lay_title, "bullets": lay_bullets, "cards3": lay_cards3,
           "numbered3": lay_numbered3, "bullets_fig": lay_bullets_fig,
           "twocol": lay_twocol, "cards6": lay_cards6, "stat_fig": lay_stat_fig,
           "refs": lay_refs}

def main():
    content = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))
    notes = json.load(open(os.path.join(HERE, "notes.json"), encoding="utf-8"))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
    blank = prs.slide_layouts[6]
    warns, total = [], len(content["slides"])
    for i, d in enumerate(content["slides"], 1):
        d["_footer"], d["_idx"], d["_total"] = content["footer"], i, total
        s = prs.slides.add_slide(blank)
        if d["layout"] != "title":
            bg(s, PAPER)
        auto, clicks, bottom, limit = LAYOUTS[d["layout"]](s, d)
        if not STATIC:
            anim.transition(s)
            anim.build(s, auto, clicks)
        ntf = s.notes_slide.notes_text_frame
        ntf.text = notes.get(str(i), "")
        for p in ntf.paragraphs:
            p._p.get_or_add_pPr().set('rtl', '1')
        if bottom > limit:
            warns.append(f"  s{i} {d['layout']}: content reaches {bottom:.2f}in > {limit:.2f}in")
    out = os.path.join(HERE, "..", "CABC-slides-static.pptx" if STATIC else "CABC-slides.pptx")
    prs.save(out)
    print("saved", os.path.normpath(out), "|", total, "slides")
    print("\n".join(warns) if warns else "layout check: no overflow")

if __name__ == "__main__":
    main()
