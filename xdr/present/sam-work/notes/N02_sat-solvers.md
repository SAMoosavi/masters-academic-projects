# N02 — SAT solvers, competition, engineering (slide 5) · T4

citekeys: een2004minisat, wetzler2014drat, biere2024cadical, heule2019satcomp, fichte2023silent
read: full: wetzler + fichte; partial: een (pp.1–2, 19 of 23), biere (pp.133–143); metadata-only ×1 · reader: pdftotext (flow, reliable) + `-layout` cross-check + **page images** for een (its file drops the "c" glyph) · read-on 2026-11-12

## Question

Why does SAT work in practice although it is NP-complete? For slide 5 the four
mechanisms are claimed to be: one shared input format (DIMACS CNF), an annual
competition, a reference design small enough to copy (MiniSat), and proofs that
turn an UNSAT answer into a machine-checkable object (DRAT). CaDiCaL stands for
"current state of the art". Sub-question: what may a "30-year progress" sentence
claim without inventing a number?

## Sources read

| citekey | access | pages actually read |
|---|---|---|
| een2004minisat | open; **extended v1.2, 23 pp** (not LNCS 502–518); pdftotext drops "c" → quotes transcribed from page images | p.1, p.2, p.19 visual; structure from extract |
| wetzler2014drat | open, 8 pp | p.1–6 full (p.7–8 refs) |
| biere2024cadical | open (CAV front matter; printed 133 = PDF 7), 26 pp | p.133–143 full; Table 1 read but **not used** |
| fichte2023silent | open, 9 pp = journal 64–72 | p.64–72 full |
| heule2019satcomp | **oa-blocked** (403), no PDF, Crossref `abstract` = null | metadata only — title/venue/pp.133–154; **zero content claims** |

## Claims

| # | statement | locator | verbatim (≤25 w) | strength |
|---|---|---|---|---|
| C1 | The arc slide 5 has to explain: a worst-case-hard problem became a routine engineering tool. | fichte p.64 | "in stark contrast to its theoretical hardness, SAT has emerged as a central target problem for efficiently solving a wide variety of computational problems." | strong |
| C2 | The progress claim exists only as a qualitative aggregate, anchored at ~2000 — no figure, no benchmark. | fichte p.64 | "SAT solving technology has continuously advanced since a breakthrough around the millennium, which catapulted practical SAT solving ahead by orders of magnitudes." | strong |
| C3 | Progress is algorithmic, not a hardware side-effect — argued by a controlled old-solver/new-machine race. | fichte p.66 (Time Leap Challenge) | "Although hardware improvements make old solvers faster, algorithmic progress dominates and drives today's SAT solving." | strong |
| C4 | The 1993 DIMACS challenge gave the field one ASCII format, still in use; that is what makes solvers interchangeable black boxes. | fichte p.67 | "This standardized input format supports reusing SAT solvers as black boxes and sharing benchmarks." | strong |
| C5 | Independent corroboration that DIMACS CNF is *the* conventional format: even the proof checker takes it. | wetzler p.3 | "Formulas are expected to be in DIMACS CNF format—the conventional input format for SAT solvers." | strong |
| C6 | The competition is annual and its explicit purpose is new solvers + new benchmarks. | fichte p.70 | "Since 2002, the SAT community has organized annual competitive events that encourage novel solver design and gather new benchmark instances." | strong |
| C7 | The competition does *not* crown one algorithm — this bounds what "competition drove progress" may mean. | fichte p.70 | "there is no single best solver in practice" | strong |
| C8 | MiniSat's stated product is a *reference implementation*, i.e. transferable design knowledge, not a record. | een p.19 §5 | "we have provided a minimal reference implementation of a modern conflict-driven SAT-solver" | strong |
| C9 | Reference design = small enough to read in one sitting. | een p.1–2 §1 | "for MINISAT is under 600 lines (not counting comments)" | strong |
| C10 | MiniSat's data structure became the field's shared vocabulary. | fichte p.67 | "SAT solvers use the trail data structure proposed by MiniSat13 to capture the search tree and the implication graph." | strong |
| C11 | The SAT→SMT handoff is concrete, not general: cvc5 replaced its modified MiniSat engine with CaDiCaL. | biere p.134 | "allowed to replace the original but highly modified MiniSat based SAT engine in cvc5 by CaDiCaL" | strong |
| C12 | Small code did not mean slow code — but this is qualitative, with no number attached. | een p.19 §5 | "the performance of MINISAT is comparable to state-of-the-art SAT-solvers" | moderate (authors, 177 instances) |
| C13 | DRAT covers every technique in use, so one checker validates any solver's UNSAT claim. | wetzler p.1 abstract | "all presently known SAT solving and preprocessing techniques can be validated using DRAT-trim" | strong |
| C14 | Why certificates are needed: a shipped, "experimentally correct" solver had a real bug. | wetzler p.1 §1 (Lingeling) | "claimed to be “experimentally correct” on millions of satisfiability benchmarks and was used by industry for over a year and half" | strong |
| C15 | Certifying stopped being optional: the format became a competition requirement. | biere p.137 §4 | "The most prominent format today is DRAT [111] which was mandatory in the SAT competition from 2016 [10] to 2022." | strong |
| C16 | CaDiCaL is state of the art — as its authors' own experiments report it. | biere p.133 abstract | "CaDiCaL despite this flexibility has state-of-the-art performance both in a stand-alone as well as incremental setting" | moderate (self-report) |
| C17 | The 2023 main-track win was a *combination*, not CaDiCaL alone. | biere p.134; p.141 | "It never won though except for the most recent SAT competition in 2023 where CaDiCaL was combined with a strong preprocessor" | strong |
| C18 | Proof emission is a first-class feature, not an add-on: four formats, LRAT native. | biere p.138 §4; p.135 | "It is the first solver to support LRAT natively." | strong |
| C19 | Checking is not free: a top-2023 entry lost on checker timeouts. | biere p.138 §4 | "BreakID-Kissat [9], one of the top performers in the SAT competition 2023, lost due to multiple timeouts during proof checking." | strong |
| C20 | No theory explains the success; the standing explanation is empirical "hidden structure". | fichte p.70–71 | "In 2014, Moshe Vardi pointed out the lack of theoretical understanding of the success in practical SAT solving" | strong |
| C21 | The "checkable" thread has an end point: a fully verified SAT solver exists and is competitive. | biere p.134 | "the only competitive fully verified SAT solver" (IsaSAT) | strong |

## Numbers

**No post-2018 leaderboard. The only performance claim on slide 5 is C2, and it
carries no digit.** Everything below is either a count, a cost, or a refusal.

| value | source · locator | verbatim | scope — read before using |
|---|---|---|---|
| "orders of magnitudes" | fichte p.64 | "catapulted practical SAT solving ahead by orders of magnitudes" | survey aggregate; anchored at the ~2000 breakthrough (**not** the full 30 years); no solver, benchmark, machine or timeout attached |
| 95 s solve / 91 s check / 1096 s old checker | wetzler p.6 | "The solving time with Coprocessor and Glucose 3.0 is 95 seconds and the proof checking time with DRAT-trim is 91 seconds" | **one** benchmark (rbcl xits 09 unknown), 2014 — cost of checking, *not* solver progress |
| 4 of 19 solvers used CDCL in 2002 | fichte p.70 | "In 2002, few solvers used the CDCL architecture (4 out of 19)." | field-wide count at one competition |
| 3 competitions in the 1990s; annual since 2002 | fichte p.67, p.70 | "Three SAT competitions were organized in the 1990s." / "Since 2002, the SAT community has organized annual" | counts, not performance |
| DRAT mandatory 2016–2022 | biere p.137 | "mandatory in the SAT competition from 2016 [10] to 2022" | rule change, no measurement |
| **REFUSED:** any "N× faster in 30 years" | — | not in pack | never print a multiplier |
| **REFUSED:** 158/147/157 of 177 instances @ 10 min | een p.19 | "MINISAT solved 158 instances, while ZCHAFF solved 147 instances and BERKMIN 157 instances" | 2004 solver-vs-solver at a chosen timeout; not a progress claim — kept off the slide |
| **REFUSED:** CaDiCaL Table 1 PAR2 | biere p.142 | — | post-2018 leaderboard; brief bans it |

## Contradictions and gaps

1. **C2 has no number** — and adding one is the classic trap: the same survey also says BMC instances were solved "up to two orders of magnitude faster" (p.67), which is *BMC-scoped* and belongs to N01/slide 4, not to a 30-year claim. Scope word for slide 5: "since ~2000".
2. **"CaDiCaL is SOTA" ≠ "CaDiCaL won".** Its win was Sbva-CaDiCaL (preprocessor + CaDiCaL **1.5.3**, p.141); Kissat, same author, "dominating the SAT competition 2020–2022 (in 2022 all top-ten solvers were descendants of Kissat)" (p.134). Say "a lineage", never "the winner".
3. **heule2019satcomp yields nothing**: 403 + Crossref abstract null → no 2018 winner list, no 2018 results. The competition claim rests on fichte p.70 + biere p.137.
4. **Machine-checkable ≠ machine-verified.** DRAT-trim is an ordinary program. Wetzler only offers reduced proofs that *may* be "leveraged by a mechanically-verified proof checking tool" (p.1), and biere p.138 names LRAT/GRAT as the route "to facilitate formally verified proof checkers (e.g., Cake_Lpr [110])". Never write "DRAT proves the UNSAT".
5. **No theory (C20)** contradicts the tidy reading of slide 3: the honest slide-5 answer is *engineering + empirical hidden structure*, explicitly not a theorem.
6. **C19 is the counterweight** to "certificates are cheap": checking can cost a competitor its result.
7. **MiniSat pagination**: quotes come from the 23-pp extended v1.2 (p.1–2, 19), not LNCS 502–518; the conference paper appeared 2003 (biere p.133, test-of-time award at SAT'22). Cite `een2004, ext. v1.2, p.X`.
8. **Quote convention** (so a reviewer's grep matches): every verbatim string is an exact substring of `pdftotext` output **except** (a) the four MiniSat quotes, transcribed from page images because the file drops the "c" glyph ("a tivity", "heuristi") — verified visually on p.1, p.2, p.19; throughout this file ligatures (ﬁ/ﬂ/ﬀ) and line-break hyphens are normalised before comparing, while curly quotes/apostrophes stay as the source prints them (C14's “experimentally correct” greps verbatim; C13's `vali-`/`dated` needs the hyphen joined); (b) citation markers inside a quote are kept, not elided ("MiniSat13", "[111]", "[9]"); (c) C20 crosses the p.70→71 page break, so it will not grep as one string. C12 is deliberately truncated — the sentence continues "Despite the abstraction layer for boolean constraints, and the lack of more sophisticated heuristics".

## Deck payload

Slide 5 bullets (Persian, RTL; هر بولت یک پیام):

- **قالب مشترک** — DIMACS CNF از چالش ۱۹۹۳ تا امروز؛ همان فایل، هم ورودیِ حل‌کننده است هم ورودیِ بررسی‌کنندهٔ گواهی. (C4, C5)
- **مسابقه** — از ۲۰۰۲ سالانه: بنچمارک تازه + سنجش مستقل؛ در ۲۰۰۲ فقط ۴ از ۱۹ حل‌کننده CDCL بودند. (C6)
- **مهندسی، نه جادو** — پیشرفت الگوریتمی بر سخت‌افزار چیره شده؛ ولی «هیچ حل‌کنندهٔ واحدی بهترین نیست». (C3, C7)
- **طرح مرجع: MiniSat** — زیر ۶۰۰ خط بدون شمردن توضیحات؛ ساختار trail و assumptions او امروز همه‌جاست؛ موتور cvc5 هم تا دیروز MiniSat بود. (C8–C11)
- **وضعیت هنر: CaDiCaL** — گواهی به‌عنوان ویژگی درجه‌یک (DRAT/LRAT/FRAT/VeriPB)؛ ولی برد ۲۰۲۳ با یک پیش‌پردازشگر بود، نه CaDiCaL تنها. (C16–C18)
- **گواهی** — DRAT همهٔ تکنیک‌های شناخته‌شده را می‌پوشاند و از ۲۰۱۶ تا ۲۰۲۲ در مسابقه اجباری بود؛ «ناسازگار» بدون گواهی فقط ادعاست. (C13, C15, C14)
- **اعتماد مجانی نیست** — بررسی گواهی ≈ زمان حل؛ یک ورودی برتر ۲۰۲۳ با تایم‌اوتِ بررسی باخت. (C19)
- **جملهٔ سی سال** — «orders of magnitude»، بدون رقم. (C2؛ gap 1)

**Figure/table (one, not both).** A 3-column, 5-row table — Typst plain `table`,
no packages (plan Δ4):

| سازوکار | چه چیزی خرید | شاهد |
|---|---|---|
| قالب مشترک | حل‌کننده به‌عنوان جعبهٔ سیاه؛ یک فایل برای حل و برای بررسی گواهی | fichte p.67؛ wetzler p.3 |
| مسابقه | بنچمارک تازه + سنجش مستقل + فشار برای گواهی‌دادن | fichte p.70؛ biere p.137 |
| مهندسی | ترتیب: الگوریتم، بعد سخت‌افزار | fichte p.66 |
| طرح مرجع | دانشِ قابل انتقال: MiniSat → همه، از جمله cvc5 | een p.19؛ fichte p.67؛ biere p.134 |
| گواهی | «ناسازگار» از ادعا به شیءِ قابل‌بررسی تبدیل شد | wetzler p.1؛ biere p.137 |

Persian terms (frozen for T9): حل‌کننده = solver · بند = clause · گواهی = certificate ·
مسابقه = competition · مهندسی = engineering · قالب مشترک = shared format ·
طرح مرجع = reference design · بررسی گواهی = proof checking · وضعیت هنر = state of the art.

## Self-check

- 21 claims, each with locator + verbatim; every claim quote checked against the
  page image or the extract of the same page; 0 digits typed from memory.
- Readability: 2 sources full (wetzler, fichte), 2 partial (een, biere), 1 metadata-only (stated in Sources read); C12 and
  C16 labelled for what they are (qualitative / authors' self-report).
