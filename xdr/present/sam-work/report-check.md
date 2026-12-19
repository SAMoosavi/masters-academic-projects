# Report check — T14 (G5)

**T14: FAIL** — 4 major + 7 minor (F1–F11) → rework `T13-r1`.
**T14-r1: PASS** — all 11 findings closed. Verified on `pdftotext -layout` of the rebuilt `report.pdf`: 22 pp A4, 0 U+FFFD, no placeholders in `report.typ`.
Basis: `report.pdf` text pp. 1–22; sources re-opened in `papers/` (klein2014tocs, elphinstone2013l3, liedtke1995ukernel, demoura2008z3, moskewicz2001chaff).

## T14-r1 — F1–F11 closed

| # | Verdict | Evidence (report.pdf) |
|---|---------|----------------------|
| F1 | PASS | «۱۹۹۳» on the 250 row: p.14 «i486 با ۵۰ مگاهرتز در ۱۹۹۳، ۲۵۰ چرخه»، p.19 Q6، p.22 §15.3؛ p.18 §11 now «۲۵۰ چرخهٔ یکطرفهٔ ۱۹۹۳ یا ۱۲۱ چرخهٔ یکطرفهٔ ۱۹۹۷» — pairing no longer reverses |
| F2 | PASS | 0 hits for «[۳۰، ص. ۲]»؛ 7 quotes cite 2:23 (×3: pp.15, 17, 19)، 2:59 (×2: pp.16, 19)، 2:41 (p.17)، 2:5 (p.17) |
| F3 | PASS | §14 p.20 «ده مدخل (۸، ۱۳، ۱۴، ۱۶، ۱۷، ۱۹، ۲۰، ۲۱، ۲۳، ۳۱) … ۲۵ مدخل دیگر»؛ all ten have 0 bracket-citation hits؛ ۱۰+۲۵=۳۵ = ref count |
| F4 | PASS | «استنباط ما» only at typ 327 (§5)، 366 (§6)، 399 (§7) + 536 (recap pointing back to §5)؛ §15.4 lists exactly §5/§6/§7 |
| F5 | PASS | p.16 «شکل ۱۹ … [۳۰، ص. ۲:۵۶]» — confirmed in klein2014tocs.pdf: footer «2:56» carries «Proof Effort 20.5 py». My earlier 2:54 was wrong; 2:56 accepted |
| F6 | PASS | 6.4 kLOC now [۲۷، ص. ۴] (Elphinstone Table 2 `Original 486 … 6.4`)؛ 23× stays [۲۴، ص. ۷، جدول ۲] |
| F7 | PASS | ref [5] «LNCS 2919, 502–518. (نسخهٔ گستردهٔ ۲۳ص)»؛ §15.2.4 matches |
| F8 | PASS | «هیچ ابزار صوری» at p.4 and p.16؛ p.16 continues «با خواندن، بازبینی و آزمون مدل پر میشود، که همه بیرون از هستهٔ اثباتاند» |
| F9 | PASS | «هر عدد کارایی» (p.1 preface) and «عددهای کارایی همهجا با عمل، پردازنده، سال و دامنهٔ اعتبار» (§1.1 p.2) |
| F10 | PASS | 22× «نقل قولی دستدوم» at pp.13, 19؛ Mach 3.0 dual-cited [۲۴، ص. ۵، پانویس ۶] (fn reads «Mach 3.0, NORMA MK 13») + [۲۴، ص. ۷، جدول ۲]؛ 16 defects now «از پروژههای دانشجویی و پورت x86» — «آزمون» gone |
| F11 | PASS | p.8 «پاسخ منابع این است»؛ 0 hits for «ایستاده» |

## 3-claim spot-check (§§3–8), re-checked digit-for-digit

1. §5 p.11 «سور: نمونهسازی heuristic دارد، رویهٔ تصمیم ندارد [۱۵، ص. ۳۴۰]» → Z3 2008 p.340: «Quantifier instantiation using E-matching … works over an E-graph to instantiate quantified variables». Locator and claim match.
2. §7 pp.13/19 «L3 در ۱۰ میکروثانیه … ۲۳۰ میکروثانیه … ۵٬۷۵۰ چرخه … نسبت ۲۳ برابر» → Liedtke 1995 p.7 Table 2: `L3 486, 50 … 10 s … 250` و `Mach 486, 50 … 230 s … 5750`؛ fn 6 on p.5 = «Mach 3.0, NORMA MK 13».
3. §3.6 p.8 «یک تا دو مرتبهٔ بزرگی … چهار پردازندهٔ ۳۳۶ مگاهرتزی UltraSPARC II … DIMACS و CMU [۴، ص. ۱ و ۴]» → Chaff p.1 abstract «one to two orders of magnitude … GRASP and SATO»؛ p.4 «4 CPU 336 Mhz UltraSparc II … 4GB» + DIMACS/CMU.
4. Bonus arithmetic (F6 region): 23.0/6.4 = 3.59 → «۳٫۶»؛ 37.6/6.4 = 5.88 → «۵٫۹»؛ Table 2 rows Pistachio 23.0, Fiasco.OC 37.6, seL4 ARMv6 10.2 all present.

## Final gates

- 22 pp (`pdfinfo` Pages: 22), 0 U+FFFD (85,368 chars extracted), no `TODO`/placeholder in `report.typ`.
- No banned claim introduced: 0 hits for «امن است», «۱۰ هزار خط مشخصه», «میلیونها», «تأییدشده روی چندهسته», CaDiCaL-winner, any SAT speed multiplier. The only «هیچ باگی» is the p.19 question («آیا seL4 از ۲۰۰۹ هیچ باگی نداشته است؟»), refuted two lines later («پس «هیچ باگ» بهطور مطلق غلط است»); p.16 states «جملهٔ «seL4 باگ ندارد» از این گزارش بیرون است».
- «۱۰٬۰۰۰» survives once, p.22 §15.3, as a correction: «به کد تأییدشده اشاره دارد، نه به اندازهٔ مشخصه».

## T14 (original) findings, kept for the trail

F1 1993 missing from 250 row + reversed §11 pairing؛ F2 six Klein locators on p.2 instead of 2:23/2:59/2:41/2:5؛ F3 uncited count 8 vs 10؛ F4 §15.4 claimed a §7 label that did not exist؛ F5 2:54→2:56؛ F6 6.4 kLOC mis-sourced to Liedtke p.7؛ F7 ref [5] unannotated extended version؛ F8 «هیچ ابزاری» self-contradiction؛ F9 over-broad «هر عدد» promise؛ F10 missing 22× caveat, single Mach citation, «آزمون» added to 16 defects؛ F11 «پاسخ ایستادهٔ منابع».
Checks 1/3/4/5/6/9 passed in T14 and were frozen; T14-r1 re-checked only F1–F11 + spot-check.

## Graph rows (supervisor to apply)

- T13-r1: status `done`, verdict `PASS sam-professor(G5, T14-r1): F1–F11 all closed; report.typ+report.pdf rebuilt at 22 pp; 3-claim spot-check + banned-claim sweep clean`.
- T14-r1: status `done`, verdict `PASS sam-professor(G5): all 11 findings closed, 22 pp, 0 U+FFFD, no banned claim; report-check.md`.
- T14 superseded by T14-r1; T13 stays `failed` in the record but its rework closed every finding.

**What a reader should still not trust:** the 22× Mach/L3 factor (a second-hand quote, not the table's own 23×), the 20 vs 20.5 person-year gap that the report reports rather than resolves, and the 372-cycle seL4 figure, which has no independent benchmark.
