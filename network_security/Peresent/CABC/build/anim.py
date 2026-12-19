#!/usr/bin/env python3
"""Slide transitions + entrance animations, injected as raw DrawingML.

The timing tree mirrors what PowerPoint itself writes (checked against a
PowerPoint-authored deck on this machine): tmRoot -> mainSeq -> one <p:par>
gate per click group -> one effect <p:par> per shape.
"""
from lxml import etree
from pptx.oxml.ns import qn

FADE_MS = 500


class _Ids:
    def __init__(self):
        self.n = 2

    def next(self):
        self.n += 1
        return self.n


def transition(slide, spd="med"):
    """Append <p:transition> after clrMapOvr (schema order: cSld, clrMapOvr, transition, timing)."""
    tr = etree.SubElement(slide._element, qn("p:transition"))
    tr.set("spd", spd)
    etree.SubElement(tr, qn("p:fade"))


def _gate(parent, cid, delay):
    """<p:par> wrapper: delay='indefinite' waits for a click, '0' starts with the slide."""
    par = etree.SubElement(parent, qn("p:par"))
    ctn = etree.SubElement(par, qn("p:cTn"))
    ctn.set("id", str(cid))
    ctn.set("fill", "hold")
    st = etree.SubElement(ctn, qn("p:stCondLst"))
    etree.SubElement(st, qn("p:cond")).set("delay", delay)
    return etree.SubElement(ctn, qn("p:childTnLst"))


def _effect(parent, ids, spid, node_type, delay):
    par = etree.SubElement(parent, qn("p:par"))
    ctn = etree.SubElement(par, qn("p:cTn"))
    ctn.set("id", str(ids.next()))
    ctn.set("presetID", "10")          # Fade
    ctn.set("presetClass", "entr")
    ctn.set("presetSubtype", "0")
    ctn.set("fill", "hold")
    ctn.set("grpId", "0")
    ctn.set("nodeType", node_type)
    st = etree.SubElement(ctn, qn("p:stCondLst"))
    etree.SubElement(st, qn("p:cond")).set("delay", str(delay))
    body = etree.SubElement(ctn, qn("p:childTnLst"))

    # make the shape visible before it animates
    setnode = etree.SubElement(body, qn("p:set"))
    cb = etree.SubElement(setnode, qn("p:cBhvr"))
    t = etree.SubElement(cb, qn("p:cTn"))
    t.set("id", str(ids.next()))
    t.set("dur", "1")
    t.set("fill", "hold")
    s = etree.SubElement(t, qn("p:stCondLst"))
    etree.SubElement(s, qn("p:cond")).set("delay", "0")
    tgt = etree.SubElement(cb, qn("p:tgtEl"))
    etree.SubElement(tgt, qn("p:spTgt")).set("spid", str(spid))
    names = etree.SubElement(cb, qn("p:attrNameLst"))
    etree.SubElement(names, qn("p:attrName")).text = "style.visibility"
    to = etree.SubElement(setnode, qn("p:to"))
    etree.SubElement(to, qn("p:strVal")).set("val", "visible")

    # the fade itself
    ae = etree.SubElement(body, qn("p:animEffect"))
    ae.set("transition", "in")
    ae.set("filter", "fade")
    cb2 = etree.SubElement(ae, qn("p:cBhvr"))
    t2 = etree.SubElement(cb2, qn("p:cTn"))
    t2.set("id", str(ids.next()))
    t2.set("dur", str(FADE_MS))
    tgt2 = etree.SubElement(cb2, qn("p:tgtEl"))
    etree.SubElement(tgt2, qn("p:spTgt")).set("spid", str(spid))


def build(slide, auto=(), clicks=(), stagger=140):
    """auto: shape ids that fade in as the slide appears.
    clicks: list of groups; each group is a list of (shape_id, delay_ms)."""
    auto = list(auto)
    clicks = [list(g) for g in clicks if g]
    if not auto and not clicks:
        return
    ids = _Ids()
    timing = etree.SubElement(slide._element, qn("p:timing"))
    tn = etree.SubElement(timing, qn("p:tnLst"))
    root_par = etree.SubElement(tn, qn("p:par"))
    root = etree.SubElement(root_par, qn("p:cTn"))
    root.set("id", "1")
    root.set("dur", "indefinite")
    root.set("restart", "never")
    root.set("nodeType", "tmRoot")
    root_child = etree.SubElement(root, qn("p:childTnLst"))

    seq = etree.SubElement(root_child, qn("p:seq"))
    seq.set("concurrent", "1")
    seq.set("nextAc", "seek")
    seq_ctn = etree.SubElement(seq, qn("p:cTn"))
    seq_ctn.set("id", "2")
    seq_ctn.set("dur", "indefinite")
    seq_ctn.set("nodeType", "mainSeq")
    main_child = etree.SubElement(seq_ctn, qn("p:childTnLst"))

    bld = []

    def emit(effects, gate_delay, first):
        outer = _gate(main_child, ids.next(), gate_delay)
        inner = _gate(outer, ids.next(), "0")
        for i, (spid, delay) in enumerate(effects):
            _effect(inner, ids, spid, first if i == 0 else "withEffect", delay)
            bld.append(spid)

    if auto:
        emit([(s, i * stagger) for i, s in enumerate(auto)], "0", "afterEffect")
    for g in clicks:
        emit(g, "indefinite", "clickEffect")

    prev = etree.SubElement(seq, qn("p:prevCondLst"))
    c = etree.SubElement(prev, qn("p:cond"))
    c.set("evt", "onPrev")
    c.set("delay", "0")
    etree.SubElement(etree.SubElement(c, qn("p:tgtEl")), qn("p:sldTgt"))
    nxt = etree.SubElement(seq, qn("p:nextCondLst"))
    c = etree.SubElement(nxt, qn("p:cond"))
    c.set("evt", "onNext")
    c.set("delay", "0")
    etree.SubElement(etree.SubElement(c, qn("p:tgtEl")), qn("p:sldTgt"))

    bl = etree.SubElement(timing, qn("p:bldLst"))
    for spid in dict.fromkeys(bld):
        p = etree.SubElement(bl, qn("p:bldP"))
        p.set("spid", str(spid))
        p.set("grpId", "0")
