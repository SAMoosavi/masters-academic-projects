#!/usr/bin/env python3
"""Rough visual preview of the pptx (geometry + shaped Persian text) as PNGs."""
import io, os, sys
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.enum.dml import MSO_FILL
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/home/sam/.config/opencode/skills/persian-writing/assets/fonts"
S = 1.6                      # px per point

def E(v): return int(v / 914400 * 72 * S)
_fc = {}
def F(pt, bold):
    k = (int(pt * S), bold)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f"{FD}/Vazirmatn-{'Bold' if bold else 'Regular'}.ttf", k[0])
    return _fc[k]

def wrap(words, font, limit):
    lines, cur = [], ""
    for w in words:
        t = w if not cur else cur + " " + w
        if font.getlength(t, direction="rtl") > limit and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur: lines.append(cur)
    return lines or [""]

def draw_para(d, p, x, y, w, default=18):
    runs = [r for r in p.runs if r.text]
    if not runs: return 0
    size = max((r.font.size.pt for r in runs if r.font.size), default=default)
    bold = any(r.font.bold for r in runs)
    ls = p.line_spacing or 1.2
    txt = "".join(r.text for r in runs)
    color = (31, 35, 40)
    for r in runs:
        try:
            c = r.font.color.rgb
            color = (c[0], c[1], c[2])
        except Exception:
            pass
    bullet = txt.lstrip().startswith("•")
    ind = E(201168) if bullet else 0
    font = F(size, bold)
    lines = wrap(txt.split(" "), font, w - ind)
    lh = int(size * S * ls)
    al = p.alignment
    for i, line in enumerate(lines):
        if al == PP_ALIGN.CENTER:
            d.text((x + w // 2, y + i * lh), line, font=font, fill=color,
                   anchor="ma", direction="rtl", language="fa")
        elif al == PP_ALIGN.LEFT:
            d.text((x, y + i * lh), line, font=font, fill=color,
                   anchor="la", direction="rtl", language="fa")
        else:
            xx = x + w if (i == 0 or not bullet) else x + w - ind
            d.text((xx, y + i * lh), line, font=font, fill=color,
                   anchor="ra", direction="rtl", language="fa")
    return len(lines) * lh

def block_height(tf):
    tot = 0
    for p in tf.paragraphs:
        if not p.runs: continue
        sz = max((r.font.size.pt for r in p.runs if r.font.size), default=18)
        tot += int(sz * S * (p.line_spacing or 1.2))
        tot += int(((p.space_before.pt if p.space_before else 0) +
                    (p.space_after.pt if p.space_after else 0)) * S)
    return tot

def render(path, outdir):
    prs = Presentation(path)
    W, H = E(prs.slide_width), E(prs.slide_height)
    for i, sl in enumerate(prs.slides, 1):
        try:
            c = sl.background.fill.fore_color.rgb
            base = (c[0], c[1], c[2])
        except Exception:
            base = (255, 255, 255)
        img = Image.new("RGB", (W, H), base)
        d = ImageDraw.Draw(img)
        for sh in sl.shapes:
            if sh.left is None: continue
            x, y = E(sh.left), E(sh.top)
            w, h = E(sh.width), E(sh.height)
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                p = Image.open(io.BytesIO(sh.image.blob)).convert("RGB").resize((w, h))
                img.paste(p, (x, y))
                continue
            if sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE and not sh.text_frame.text.strip():
                oval = str(sh.auto_shape_type).startswith("OVAL")
                try:
                    filled = sh.fill.type == MSO_FILL.SOLID
                except Exception:
                    filled = False
                if filled:
                    c = sh.fill.fore_color.rgb
                    col = (c[0], c[1], c[2])
                    if oval:
                        d.ellipse([x, y, x + w, y + h], fill=col)
                    else:
                        d.rectangle([x, y, x + w, y + h], fill=col)
                elif oval:
                    try:
                        c = sh.line.color.rgb
                        col = (c[0], c[1], c[2])
                    except Exception:
                        col = (200, 200, 200)
                    lw = max(1, int((sh.line.width.pt if sh.line.width else 1) * S))
                    d.ellipse([x, y, x + w, y + h], outline=col, width=lw)
                continue
            if sh.has_text_frame and sh.text_frame.text.strip():
                tf = sh.text_frame
                try:
                    filled = sh.fill.type == MSO_FILL.SOLID
                except Exception:
                    filled = False
                if filled:
                    c = sh.fill.fore_color.rgb
                    d.rectangle([x, y, x + w, y + h], fill=(c[0], c[1], c[2]))
                anc = tf.vertical_anchor
                cy = y + E(tf.margin_top)
                avail = h - E(tf.margin_top) - E(tf.margin_bottom)
                if str(anc).startswith("MIDDLE") or str(anc).startswith("BOTTOM"):
                    tot = block_height(tf)
                    cy += (avail - tot) // 2 if str(anc).startswith("MIDDLE") else avail - tot
                x0 = x + E(tf.margin_right)
                ww = w - E(tf.margin_left) - E(tf.margin_right)
                for p in tf.paragraphs:
                    if not p.runs: continue
                    cy += int((p.space_before.pt if p.space_before else 0) * S)
                    cy += draw_para(d, p, x0, cy, ww)
                    cy += int((p.space_after.pt if p.space_after else 0) * S)
        img.save(os.path.join(outdir, f"slide{i:02d}.png"))

if __name__ == "__main__":
    out = os.path.join(HERE, "preview")
    os.makedirs(out, exist_ok=True)
    render(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "CABC-slides.pptx"), out)
    print("ok")
