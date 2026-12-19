# Plan — T1 · P0/P1 (sam-professor)

Run `xdr/present` · 2026-11-12 · skill: sam-research (G1 applied; G2 self-check below)
Seed `sel4-smt-isabelle.md` (246 ln, 22 refs, **no SAT section**) = ground material, not truth.
`[v]` = figure taken from seed or unverified; must be confirmed against a primary source before it reaches a slide.

## P0 — scope

1. **Audience** — CS master's seminar, mixed theory/systems. Assumed: NP-completeness, basic first-order logic. Not assumed: SAT-solver internals, Isabelle, microkernel history.
2. **Question** — What must be added at each link of SAT → CDCL → SMT → Isabelle/HOL → seL4 for the final sentence "this kernel binary has no behaviour outside its specification" to be true, and why did Mach and second-generation L4 fail where seL4 succeeded?
3. **In scope** — one mechanism idea per layer (≤2 concepts), the hand-off between layers (the pivot is: SMT stops at quantifiers/induction → Isabelle; Isabelle is the tool that makes seL4's proof chain machine-checkable), and hard numbers *with their scope*.
4. **Out of scope** — soundness/completeness proofs, DPLL(T) theory detail, Isar syntax tutorial, seL4 API, user-level verification, IPC micro-optimisation lore, proof-engineering as a discipline (one sentence max).
5. **Deliverable** — Persian RTL Typst deck, 13 slides ≈ 12 min, speaker notes per slide; `sam-work/deck.typ` → `deck.pdf`. Rule: theory light, mechanism + evidence heavy; every number carries source + scope on the same slide.

## P1 — outline (13 slides, Σ ≈ 12:20; cut slide 5 to 3 lines if over)

| # | اسلاید | one-line message | cargo |
|---|---|---|---|
| 1 | سه‌گانهٔ اعتماد: از SAT تا seL4 | 12 min answers one question: what makes a kernel claim *checkable*? | title, arc strip |
| 2 | مسئله: آزمون، غیاب خطا را نشان نمی‌دهد | test shows presence of bugs; only proof shows absence — and the kernel is where this hurts | **no quotation** — Dijkstra strike (sources.md ruling 4: no EWD source in this run); say it in our own words |
| 3 | SAT: یک فرمول، یک بله/خیر | SAT is NP-complete, yet industry solves million-variable instances — the reason is structure, not luck | definition, 3-SAT |
| 4 | DPLL → CDCL: سه نوآوری | unit propagation + conflict analysis + clause learning with non-chronological backtracking turned search into an engine | text-only; *optional:* CDCL loop figure |
| 5 | مهندسی: چرا SAT در عمل جواب می‌دهد | shared format + competition + years of engineering, not one clever algorithm | **numbers** speedup [v] |
| 6 | SMT: SAT + نظریه‌ها | DPLL(T): the theory solver joins the search instead of checking after it | text-only; *optional:* DPLL(T) boxes figure |
| 7 | مرز SMT: سور، استقرا، مرتبهٔ بالاتر | SMT is a decision procedure — it cannot invent an invariant; that gap is the entry point | text-only, 3 limits as bullets |
| 8 | Isabelle/HOL: هستهٔ کوچک، اعتماد بزرگ | trust moves from a big tool to a small kernel that only rules can extend (LCF) | text-only; *optional:* kernel/tactics figure |
| 9 | Isar و Sledgehammer | structured proofs for humans, Sledgehammer→Z3 for the routine steps — this is the SMT↔Isabelle bridge | 1-line chain |
| 10 | Mach و نسل دوم L4: دو شکست، دو بها | Mach lost on cost of IPC, L4 won speed by hand-tuned asm and then lost provability by growing (Fiasco, Pistachio) | **numbers** 121 cyc [v] |
| 11 | seL4: سه تصمیم طراحی | capability model + no dynamic kernel memory + designed-to-be-proved is what changed the outcome | text-only list; *optional:* 3-panel figure |
| 12 | زنجیرهٔ اثبات و اعدادش | MA → ME → MC refinement, 200k proof lines for 7.5k LoC verified, 144 bugs found, 372 cycles IPC | **table + numbers** |
| 13 | چه چیزی اثبات نمی‌شود | assurance is a chain: spec, compiler, asm, hardware, covert channels stay outside — and that is the honest conclusion | limitations, close |

2026-11-13: figures 4/6/8/11 and table 7 struck from P1 (text-only deck); slide 1 path band kept.

## Leaf tasks — deltas vs `graph.md`

Kept as-is: **T3** (SAT DPLL→CDCL), **T5** (SMT), **T6** (Isabelle), **T8** (analysis), **T11**, **T12**.
All four note nodes: ≥2 primary sources each; **T3/T4 are net-new writing** — the seed has nothing to copy for SAT.

**Δ1 — split T7** (currently seL4 + Mach/L4 in one 150-line note = overloaded):
T7 → `notes/N05_sel4.md` (design decisions, MA/ME/MC, proof sizes, binary verification, what is *not* proved).
**New T13** — Note microkernel lineage: Mach, L4, Fiasco, Pistachio → `notes/N06_microkernel-lineage.md` (Liedtke 1995 principle, 121 cyc, why each lost: cost / asm / growth / no spec). T8 `needs` += T13.

**Δ2 — new T14 (numbers ledger)** — needs T2, T3–T7, T13 → `sam-work/numbers.md`: one row per slide number = value · source · page/section · verbatim quote · scope caveat · ok/to-verify. This is the gate that stops a wrong number reaching slide 12; T11 audits it, it does not rebuild it.

**Δ3 — T9 tightened** — needs T8 + T14; per slide: ≤1 message, claim map row `claim → note locator`; freeze one Persian glossary (SAT، حل‌کننده، مشخصه، ناوردا، پالایش، قابلیت) so slides do not drift.

**Δ4 — split T10:** T10a build `deck.typ` + compile clean, 13 frames, RTL, Vazirmatn, page count = 13, no frame overflow; **new T15** speaker notes (Persian, ≤100 words/slide, no claim absent from the map). Figures have **no packages**: draw slides 4/6/8 diagrams from Typst primitives (`rect`/`line`) or as tables — say so up front, do not discover it at compile time.

## Risks

1. **"No functional-correctness bug in verified code since 2009"** — a negative claim, unfalsifiable by search. Word it as the project's reported status, dated, scoped to *verified configurations under proof assumptions*; never "seL4 has no bugs".
2. **"2–10× faster" and 372 vs 121 cycles** — project's own claim, and the 121-cycle L4 figure is a 486-era number; putting them in one chart is a category error. One slide context each, labelled ادعای پروژه.
3. **SAT/SMT speedup figures** — the classic trap (attributed to the wrong benchmark family or era). Any number needs benchmark + solver + year; otherwise say "orders of magnitude" without digits.
4. **Kernel ≠ system** — verified kernel with unverified drivers/FS still fails; slide 13 must state it, or slide 12 over-claims.
5. **Scope creep** — 12 min cannot carry DPLL(T) theory *and* LCF. If over time, cut slide 5 to three lines; never cut 10–13.

## Success criterion

After the talk a listener can, unprompted: (a) say why testing cannot establish absence of bugs and what replaces it; (b) give one sentence on why CDCL made SMT possible; (c) name where SMT stops and why Isabelle/HOL takes over; (d) state the LCF trust argument in one sentence; (e) explain in two sentences why Mach and 2nd-gen L4 lost and which three seL4 decisions changed the outcome; (f) cite three numbers with their scope, and one thing seL4 does *not* prove.

G2: output exists, no placeholders, every number above marked `[v]` or traceable to a seed ref; skills consulted = sam-research.
