# N03 — SMT: SAT + theories, DPLL(T), and where the core stops
node: T5 · read-on: 2026-11-12 · reader: pdftotext -layout (3 open PDFs) + OpenAlex abstracts (5) · skill: sam-read
8 assigned sources + 1 borrowed (paulson2019lcf, from N04) = 9 rows: 2 full-text + 1 borrowed full-text + 4 abstract-only + 2 abstract-only-no-quote · deck slides 6–7

## Question
What does SMT add to SAT, how does the theory solver enter the search (DPLL(T)), and where is the
boundary that makes Isabelle/HOL necessary — is "SMT cannot do induction/higher-order" sourced, or ours?

## Sources read
| citekey | access | what it may carry here |
|---|---|---|
| ganzinger2004dpllt | **full** (papers/, 14 pp) | DPLL(T) architecture, 5-op interface, theory propagation, EUF timings |
| demoura2008z3 | **full** (papers/, 4 pp) | Z3 architecture, SMT-LIB, SMT-COMP'07, quantifier instantiation, theory combination |
| paulson2019lcf | **full** (papers/, 25 pp) — **borrowed from N04** | p.8–10: decision procedures vs induction heuristics; HOL quantifier rule |
| nelson1979simplification | abstract-only (OpenAlex) | combining procedures; **quantifier-free** scope |
| shostak1984deciding | abstract-only (OpenAlex, OCR-corrupt) | single uniform procedure vs coupling |
| nieuwenhuis2006sat | abstract-only (OpenAlex) | Abstract DPLL → DPLL(T) lineage; performance claim |
| demoura2011smt | abstract-only (OpenAlex) | one-line "what SMT is for" |
| barrett2006smtcomp | abstract-only — **empty** abstract in OpenAlex and Semantic Scholar | nothing quotable: SMT-COMP 2005 design/results (gap 2) |
| barrett2009smt | abstract-only, **no quote** (paywalled) | survey framing only; could not be read |

## Claims
Format: statement | locator | verbatim ≤25w | strength

| # | claim | locator | verbatim (≤25w) | strength |
|---|---|---|---|---|
| C1 | Nelson–Oppen combines several theory procedures into one procedure for the union | nelson1979, abstract | "A method for combining decision procedures for several theories into a single decision procedure for their combination is described" | abstract-only |
| C2 | That procedure is a decision procedure for a **quantifier-free** theory | nelson1979, abstract | "the simplifier can be used as a decision procedure for the quantifier-free theory containing these functions and predicates" | abstract-only |
| C3 | Shostak's route is one single, uniform procedure rather than separate per-theory procedures | shostak1984, abstract | "the method makes use of a single, uniform procedure" | abstract-only |
| C4 | Shostak's scope is likewise unquantified theories | shostak1984, abstract | "for dec~dlng formulas in combinations of unquantified first-order theories" (OCR damaged in source) | abstract-only |
| C5 | DPLL(T) = parameterised DPLL engine instantiated by a theory solver | ganzinger, p.175 abstract | "a general DPLL(X) engine, whose parameter X can be instantiated with a specialized solver SolverT for a given theory T" | full-text |
| C6 | The engine differs from plain DPLL only by consulting the theory solver | ganzinger, p.178 §2.2 | "The only substantial difference with a standard propositional DPLL procedure is that the DPLL(X) engine relies on a theory solver" | full-text |
| C7 | The interface is five operations (Initialize, SetTrue, IsTrue?, Backtrack, Explanation) | ganzinger, p.179 §2.3 | "SolverT is an abstract data type with the following five simple operations" | full-text |
| C8 | Lazy SMT checks the theory only after a full propositional model | ganzinger, p.175 §1 | "abstract each atom of the input formula by a distinct propositional variable, use a SAT solver to find a propositional model" | full-text |
| C9 | What DPLL(T) adds: theory **propagation**, not just validation | ganzinger, p.186 §6 | "the theory solver is not only used to validate the choices made by the SAT engine […] but also to propagate the entailed literals" | full-text |
| C10 | Abstract DPLL → DPLL(T) is the formal lineage; DPLL(T) can beat the field | nieuwenhuis2006, abstract | "a few variants of a new, efficient and modular approach for SMT based on a general DPLL(X) engine" | abstract-only |
| C11 | SMT-LIB is a supported input format; Z3 entered SMT-COMP'07 | demoura2008z3, p.337 §2 | "The SMT-LIB [12] format, the Simplify [8] format, and a low-level native format" | full-text |
| C12 | Z3 = DPLL SAT core + congruence closure + satellite theory solvers + E-matching | demoura2008z3, p.338 §3 | "Z3 integrates a modern DPLL-based SAT solver, a core theory solver that handles equalities and uninterpreted functions, satellite solvers" | full-text |
| C13 | Z3 **does** handle quantifiers — by heuristic instantiation | demoura2008z3, p.340 §3 | "Z3 uses a well known approach for quantifier reasoning that works over an E-graph to instantiate quantified variables" | full-text |
| C14 | Z3's clients' formulas contain universal quantifiers | demoura2008z3, p.338 §2 | "The formulas produced by Spec#/Boogie contain universal quantifiers, and also use linear integer arithmetic" | full-text |
| C15 | Z3 replaces the traditional "produce all implied equalities" combination contract with incremental model reconciliation; naming that old contract the N–O/Shostak route is **OUR INFERENCE** | demoura2008z3, p.339 §3 | "Z3 uses a new theory combination method that incrementally reconciles models maintained by each theory" · "produce all implied equalities" | full-text |
| C16 | Decision procedures and induction heuristics are separate automation ingredients | paulson2019lcf, p.8 §5 | "decision procedures for arithmetic, arrays, lists, etc., as well as methods for combining decision procedures [NO80]" | full-text |
| C17 | The HOL calculus *has* a quantifier rule; decision procedures do not | paulson2019lcf, p.8 §4.4 | "In the case of HOL, this would be an inference in higher-order logic itself, like the quantifier rule (1)" | full-text |
| C18 | Higher-order automation is harder than first-order | paulson2019lcf, p.9 §5.1 | "they would be formulas of higher-order logic, where automation is considerably more difficult than for first-order logic" | full-text |
| C19 | **Slide 7 boundary** — SMT decides ground formulas over decidable theories; quantified formulas only by instantiation heuristics; no induction rule; no higher-order calculus, so it cannot invent an invariant | support: C2, C4, C13, C16, C17 + 0 hits for 'induct'/'higher-order' in any ligature form in ganzinger2004dpllt or demoura2008z3; 'quanti' = 11 hits in z3 — quantified reasoning is heuristic instantiation (E-matching), not a decision procedure | — (no single locator exists; that absence is the evidence) | **OUR INFERENCE** |

## Numbers
| value | locator | verbatim | scope caveat |
|---|---|---|---|
| DPLL(T) 1.2 s vs Chaff 13.3 s, SVC 16.9 s (DLX processor) | ganzinger, p.185 table | "DLX processor 3.9 10.2 13.3 1.2 16.9" (cols: SD, BerkMin, Chaff, DPLL(T), SVC) | EUF benchmarks only; 2 GHz Pentium-IV, 512 MB; 6000 s cap; seconds |
| DPLL(T) 3.7 s vs Chaff 43.9 s (Code Validation Suite) | ganzinger, p.185 table | "Code Validation Suite 16.2 44.9 43.9 3.7 56.9" | same run; family aggregate, not one instance |
| DPLL(T) **loses**: 6.7 s (1 timeout) vs SD 2.3 s (Buggy Cache) | ganzinger, p.185 table | "Buggy Cache 2.3 2.4 3.4 6.7 (1t) 6000" | (1t) = one timeout counted as 6000 s |
| engine "more than one order of magnitude slower than zChaff on propositional problems" | ganzinger, p.184 §5 | "is more than one order of magnitude slower than zChaﬀ on propositional problems" | their own prototype, dispatch overhead excluded; **z**Chaff, not Chaff |
| 5 theory-solver operations | ganzinger, p.179 §2.3 | "five simple operations" | interface size, not a performance claim |
| Z3 at SMT-COMP'07: 4 first places, 7 second places | demoura2008z3, p.337 §1 | "A prototype of Z3 participated in SMT-COMP'07, where it won 4 first places, and 7 second places" | 2007 prototype; competition ≠ correctness |

## Contradictions and gaps
1. **Slide-7 wording "cannot do quantifiers" is too strong** — contradicted by an open source in this pack:
   Z3 p.340 (C13) and p.338 (C14) show quantifiers *are* handled, by E-matching instantiation. Allowed
   formulation: "no *decision* procedure for quantified formulas — only heuristic instantiation."
2. **6 of 8 sources are abstract-only.** `barrett2006smtcomp` returns an **empty** abstract in OpenAlex and
   Semantic Scholar → SMT-COMP 2005 design/results **cannot be quoted**. Slide 6's SMT-LIB/competition
   point must rest on demoura2008z3 p.337 (C11) + the competition's existence as named there; SMT-LIB's own
   origin (Ranise–Tinelli 2006, Z3 ref [12]) is unread → gap.
3. **`barrett2009smt` could not be read** (paywalled): no quote is used above and it is *not* evidence for the
   slide-7 boundary here — do not cite it for a specific limitation.
4. **"Nelson–Oppen vs Shostak = rival routes" is framing, not a claim** — neither abstract compares the two,
   and C15 shows Z3 uses neither. Slide 6 must not equate DPLL(T) with Nelson–Oppen.
5. **shostak1984's abstract is OCR-damaged** ("~s g~ven", "anthmeUc") → quote only C3's clean clause; C4 stays off slides.
6. **No number belongs on slide 6** — the 2004 EUF-only timings would read as "SMT is fast", which they do not
   show; keep them for the ledger. Safe qualitative line: demoura2011smt abstract, "SMT solvers scale orders of
   magnitude beyond custom ad hoc solvers" (abstract-only, no digits, no benchmark family).
7. Plan's "Nelson–Oppen: how theories are combined" is true, but C2/C4 make that combination **ground** — the pivot to slide 7.

## Deck payload
**Slide 6 — SMT: SAT + نظریه‌ها** (bullets, RTL)
- SMT = SAT + نظریه: فرمول را به اتم‌های نظری می‌شکنیم و اتم‌ها را به موتور SAT می‌دهیم.
- DPLL(T): موتور عمومی DPLL(X) + حل‌کنندهٔ نظریهٔ SolverT، با ۵ عمل ساده (Initialize, SetTrue, IsTrue?, Backtrack, Explanation).
- تفاوت با lazy: نظریه مدل را فقط رد نمی‌کند؛ لیترال‌های نتیجه‌شده را برمی‌گرداند و درخت جست‌وجو کوچک می‌شود.
- ترکیب نظریه‌ها: Nelson–Oppen / Shostak (روی نظریه‌های بدون سور)؛ Z3 امروز ترکیب مدل‌محور دارد.
- زیرساخت: قالب مشترک SMT-LIB + رقابت SMT-COMP (Z3 در SMT-COMP'07: ۴ اول، ۷ دوم).

**Figure — DPLL(T) loop, Typst primitives only (`rect` + `line`), two boxes + 4 labelled arrows:**
```
   ┌───────────────┐  SetTrue(l)      ┌───────────────────────┐
   │   DPLL(X)     │ ───────────────► │  SolverT (theory T)   │
   │ decide, unit- │  Backtrack(n)    │  I-stack, congruence  │
   │ propagate,    │ ───────────────► │  closure (EUF)        │
   │ learn, restart│ ◄─────────────── │                       │
   └───────┬───────┘  T-consequences  └───────────────────────┘
           │ + Explanation(l) → conflict → learned clause → backjump
```
Arrow labels must be exactly: `SetTrue`, `Backtrack`, `T-consequences`, `Explanation`. Caption:
«نظریه فقط داور نیست؛ در جست‌وجو شرکت می‌کند.» (theory joins the search, C9)

**Slide 7 — مرز SMT: سور، استقرا، مرتبهٔ بالاتر** (3-row table + closing line)
| حد | SMT چه می‌کند | چه کسی آن را دارد |
|---|---|---|
| سور | فقط نمونه‌سازی heuristic (E-matching) — تصمیم کامل نیست | Isabelle: قاعدهٔ سور در حساب HOL (C17) |
| استقرا | هیچ؛ استقرا heuristic جداگانه است، نه رویهٔ تصمیم (C16) | Isabelle: قاعدهٔ استقرا در حساب |
| مرتبهٔ بالاتر | هیچ؛ SMT مرتبهٔ اول است | Isabelle/HOL: خودکارسازی سخت‌تر (C18) |
- Closing line: «SMT یک رویهٔ تصمیم است — نمی‌تواند ناوردا بسازد.»
- Slide footnote (must stay on the slide): «استقرا و مرتبهٔ بالاتر: استنباط خودمان از Paulson 2019 ص.۸ و نبود این واژه‌ها در دو مقالهٔ باز SMT.» → **OUR INFERENCE**

**Exact inference wording for slide 7 (English, for the ledger):** "SMT is a decision procedure for ground
formulas over decidable theories: it has no induction rule, no higher-order calculus, and reaches quantified
formulas only through instantiation heuristics — therefore it cannot invent an invariant. (OUR INFERENCE;
supported by paulson2019lcf p.8 + 0 hits for 'induct'/'higher-order' in the two open SMT papers; no SMT source here states it.)"

**Persian glossary (frozen for slides 6–7):** نظریه = theory · تصمیم‌پذیر = decidable · سور = quantifier ·
استقرا = induction · مرتبهٔ بالاتر = higher-order · زمینی/بدون سور = ground/quantifier-free · ناوردا = invariant

**Hand-off to slide 8 (N04 owns, one line):** Isabelle is where the missing rules live —
"Isabelle's proof methods and Sledgehammer are effective for proving theorems", and Sledgehammer puts
"Vampire and Z3" one click away (both paulson2019lcf p.10).

## Self-check
- 19 claims; C1–C18 each carry a locator + ≤25w verbatim; C19 is the only unquoted claim, labelled OUR INFERENCE.
- 0 quotes from paywalled papers: barrett2009smt appears in no quote; the abstract-only quotes (C1–C4, C10, one in gap 6) come from OpenAlex abstract text retrieved this session; C4's OCR damage is marked.
- All numbers re-read from `pdftotext -layout` at the cited printed page; units and machine/scale stated.
