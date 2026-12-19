# Analysis — T8 · why Mach / gen-2 L4 lose and seL4 wins, and what each SAT→seL4 layer must add

Inputs: N01–N05 (5 notes; 0 unreadable) + sources.md + reviews/G3-T3-T7.md + plan.md. Built from the **approved rework** versions (T3-c1…T7-c1 all PASS), so the G3-T3-T7 must-fix items are already inside the note text I cite. Partial sources stay marked: N01 3/4 abstract-only · N02 2 partial + 1 metadata-only · N03 6/8 abstract-only · N04 3 metadata-only · N05 1 abstract-only + 7 locator-only (13 sources: 5 full + 7 locator + 1 abstract).
Grades: **A** primary full text re-extracted · **B** locator/web or abstract-only · **C** project-reported (vendor page) · **I** our inference (labelled on the slide).

## Evidence table

| slide | load-bearing claim(s) | note IDs | grade | source locator |
|---|---|---|---|---|
| 3 | SAT = a satisfying assignment or a proof none exists; NP-complete is a *worst-case* statement; practice works because industrial instances carry a "hidden structure" the solver uses implicitly — and no theory explains it | N01 C1, C2, C3; N02 C20 | A (chaff, fichte full) | chaff p.1; fichte p.7 = journal p.70; fichte p.70–71 |
| 4 | DPLL is only propagation + decision; CDCL adds conflict analysis/learning (GRASP) and non-chronological backtracking; BCP is the bottleneck (>90 % of runtime); VSIDS + watched literals are engineering, not logic — Chaff says so itself | N01 C6–C8, C10–C18 | A (chaff p.1–4); B (GRASP abstract); A (fichte p.4 attribution) | chaff p.1–2, p.3, p.4; marquessilva1999grasp abstract; fichte p.4 |
| 5 | Progress = shared DIMACS format + annual competition + a copyable reference design (MiniSat) + DRAT certificates + engineering; no single best solver; the progress claim exists only qualitatively | N02 C2–C19 | A (fichte, wetzler full); A/B (een p.1–2,19; biere pp.133–143) | fichte p.64, 66, 67, 70; wetzler p.1, p.3; een p.19; biere p.133, 134, 137, 138 |
| 6 | DPLL(T) = parameterised DPLL engine + a theory solver behind a 5-operation interface; theory *propagates*, not just validates; SMT-LIB is the shared format; Z3 = SAT core + congruence closure + E-matching | N03 C5–C9, C11–C12 | A (ganzinger, z3 full) | ganzinger p.175, 178, 179, 186; demoura2008z3 p.337–340 |
| 7 | SMT decides ground formulas over decidable theories; quantified formulas only by instantiation heuristics; no induction rule; no higher-order calculus → it cannot invent an invariant | N03 C19 (**I**) supported by C2, C4, C13, C16, C17 | **I** (slide footnote required) | paulson2019lcf p.8; absence in ganzinger + z3 (ligature-normalised: quanti 11 / induct 0 / higher-order 0) |
| 8 | LCF: inference rules live in a kernel with the exclusive right to make theorems; `thm` is abstract; tactics sit outside and may be wrong; the kernel stores statements, not proofs; the code generator is *inside* the trusted base | N04 C4–C13, C22 | A | paulson2019lcf p.2–3, p.12; paulson1989lcf p.2 |
| 9 | Isar = readable structured proof language (maintenance, not beauty); Sledgehammer calls Z3/Vampire but only the axiom list (≤8) comes back and is re-proved by kernel tactics; limits: invalid conjectures undetected, proofs need upkeep | N04 C14–C21 | A | paulson2019lcf p.9–10, p.13 §8.1, p.20 §10 |
| 10 | Mach paid 230 µs per 1-byte RPC **round trip** where L3 paid 10 (same i486/50) — the cost was in the kernel; L4 won speed with machine-specific code ("inherently not portable") and grew 3.6×/5.9×; that base was not retro-verifiable → from-scratch seL4 | N05 1.1–1.4, 2.1–2.4 | A (liedtke1995, elphinstone full); B for the 22× quote | liedtke1995 p.7 Table 2, p.2 §2, p.1; elphinstone p.3 Table 1, p.3 §3.1, p.4 Table 2 |
| 11 | Three decisions: (1) everything named by unforgeable capabilities; (2) no dynamic kernel memory — objects only by retyping user-supplied Untyped memory; (3) designed-to-be-proved from the start (event kernel, single kernel stack, no in-kernel page faults) + drivers/memory stay in user space | N05 3.1–3.5 | A | klein2009 p.2 §2.1, p.5; elphinstone p.3, p.10 §3.4.3, p.12 §4.1; liedtke1995 p.3 §2.1 |
| 12 | MA→ME→MC composed by transitivity; 4,900 / 13,000 / 5,700 spec LOC; 8,700 C + 600 asm, 7,500 verified; 200,000 proof lines (2009); 20 py proof (9+11) + 2.2 py kernel; 144 defects; 372 cyc per IPC **call** | N05 4.1–4.9 | A; 7,500 + 372 = **C**; 11,736 + 8,830 = **B** | klein2009 p.8 §4.5, p.10 Table 1 + note; klein2014tocs p.2:23, p.2:59; sewell p.1; murray p.1; ts2026proofstats; sel4project2026perf |
| 13 | Not proved: that the spec is the intended one; compiler/assembly/boot (~1.2 kLOC)/hardware (no TLB, no caches, no time); timing channels; configuration assumptions; kernel ≠ system; "no defect since 2009" is project-reported and scoped | N05 5.1–5.6 | A; 5.5 = **C** | klein2009 p.9, p.8; klein2017 p.5, p.6; klein2014tocs p.2:41, p.5; sel4project2026proofs |

## Contradiction matrix

| contested point | positions, each with locator | ruling |
|---|---|---|
| **seL4/L4 IPC cycles** | 372 (3) IPC **call**, i.MX6/A9 1.0 GHz, sel4bench 2026 (sel4project2026perf) · 353 (2) IPC **reply**, same page · 316 **one-way**, seL4 2013 Cortex A9 1.0 GHz (elphinstone p.3 T1) · 224 **one-way** optimised C path, ARMv6/532 MHz, "**not yet in the verified code base**" (klein2009 p.10) · 121 **one-way**, original L4 1997 Pentium/160 (elphinstone p.3 T1) · 250 **one-way**, original L4 1993 i486/50 (same table) | Four operations, four CPUs, three decades. **Ruling:** no single chart mixes them; every printed cycle figure carries operation + CPU + clock + year. Slide 10 prints 250 and 121 only (one-way, historical); slide 12 prints 372 (call). 316/224/353 never appear beside 372. Do not follow N05 1.5's "same core" — 316 and 372 are the same core *family*, not the same machine. |
| **kernel size** | 8,700 C + 600 asm, 2009 (klein2009 p.1, p.10 T1) · 7,500 verified C, assembly excluded (ts2026proofstats) · 9,500 C, 2013 snapshot (sewell p.1) · 8,830 C, 2013, infoflow (murray p.1) · "10,000 lines of verified code" (sel4project2026proofs) · 10.2 kLOC incl. asm, later ARMv6 snapshot (elphinstone p.4 T2) | Not one number; six snapshots, two kinds of count. **Ruling:** slide 12 uses **8,700 C + 600 asm (2009)** and prints **7,500 verified C, assembly + ~1,200 boot lines excluded**. Never print "10,000 verified code" (project page, C-grade, contradicts its own stats page) and never print 10.2, 9,500 or 8,830 on a slide. **Print the architecture with every kLOC figure — 10.2 is ARMv6, 23.0 / 37.6 are x86, 8.7k / 9.5k / 8.8k are other builds — and draw no like-for-like growth claim from this table.** N05's slide-12 draft "~10 kLOC" is **deleted** (8,700 + 600 = 9,300, not 10 k). |
| **proof size** | 200,000 lines of Isabelle script = 2009 functional-correctness proof, incl. frameworks/libraries/generated (klein2009 p.10 note; Table 1 itself = 110,000 + 55,000 = 165,000) · ~400,000 = all projects' Isabelle/HOL scripts, 2014 (klein2014proofeng, locator-only) · ~500,000 = stats page, 2015 | Three scopes, not three estimates. **Ruling:** the deck's "200k" is always labelled **2009, this proof**. 400k/500k may appear in one speaker-note sentence at most, each with its year and scope; never as "the proof keeps growing" without the scope word. |
| **person-years** | ~20 py = 9 frameworks/tools + 11 seL4-specific proof (klein2014tocs p.2:23) · 20.5 py = Fig. 19 table sum, same paper · 25 py = whole project (ts2026proofstats) · 2.2 py = kernel development (klein2014tocs) | Different objects. **Ruling:** print **"20 py proof (9 + 11) + 2.2 py kernel"**. Never merge 25 into 20 (different scope), never average 20 and 20.5 — the prose says "about 20", the table sums 20.5; if a listener asks, say so. |
| **SAT speed** | Chaff: "one to two orders of magnitude", 2001, 4×336 MHz UltraSPARC II, vs GRASP/SATO on DIMACS+CMU (chaff p.1, p.4) · fichte: "orders of magnitudes" since a breakthrough "around the millennium", survey aggregate, no solver/benchmark/machine (fichte p.64) · Sbva-CaDiCaL: 2023 main-track **win**, CaDiCaL 1.5.3 "combined with a strong preprocessor" (biere p.134, p.141) | Three incompatible scopes and one non-number. **Ruling:** slide 5 prints **no multiplier** — only "orders of magnitude since ~2000" as a qualitative survey claim. **No speed multiplier on any slide — Chaff's 1–2 orders lives in the ledger only**, and there it must carry solver + year + machine + benchmark family. The 2023 win is evidence of a *lineage/competition regime*, never a speed multiple; say "a combination", not "CaDiCaL won". |
| **why SAT works** | N01 C3 (as submitted): "no source in the pack explains why", reconciliation "ours" · N02 C2/C20 + fichte p.7/p.70: hidden structure is "a standard view", no theory exists (Vardi 2014) | **Resolved in T3-c1; N02 is right.** No original claim of ours. Slide 3 credits fichte p.70 and says "empirical hidden structure, no theory" — the old "this is our argument" line is dead. Only slide 7's boundary stays **I**. |
| **22× vs 23×** | 22× = 1993 paper's claim, quoted in liedtke1995 p.2 · 23× = 230/10 from Table 2, same page | 23× is our arithmetic on A-grade table cells; 22× is second-hand (1993 original unread, abstract-only). **Ruling:** print 23×, mention "the 1993 paper claimed 22×" only in notes. |
| **defects** | 144 = C-verification phase (klein2014tocs p.2:59) · 54 = further proof-driven *changes*, not bugs · 16 = pre-verification, from testing/student projects + x86 port · 160 = all C bugs (ts2026proofstats) | Consistent once scoped. **Ruling:** "144 bugs found by the C-verification phase (+16 earlier), 54 further proof-driven changes". Never "144 bugs in seL4"; never add 144+16+54. |
| **"2–10× faster than any microkernel"** | project performance page (sel4project2026perf) only; no independent benchmark anywhere in the pack; no post-1995 Mach measurement | **Ruling:** not a slide number. If slide 10 needs it, label **ادعای پروژه / project claim**, no chart, no comparison to 121. hartig1997's 5 % / 5× / 7× are locator-only and must be re-quoted before any slide uses them — currently off-slide. |
| **DP vs DPLL naming** | chaff p.1 calls the baseline "Davis-Putnam (DP)" · fichte p.4 footnote: "a DPLL combines DP and DLL to emphasize both contributions" · davis1962dpll abstract is one sentence, quotes nothing | Settled, not contradictory: use **DPLL** on slides, attribute the DP step historically, cite fichte p.4 for the merge, and never write "DP solved SAT" (DP was a *proof* procedure for FOL, N01 C4). |

## Numbers ledger (numbers that reach a slide — plus the one ledger-only breakdown, flagged)

| value | where | note claim | source · locator | verbatim | scope caveat |
|---|---|---|---|---|---|
| >90 % of solver runtime in BCP | 4 | N01 C15 | chaff p.2 | "greater than 90% in most cases" | Chaff 2001, their solver; `[sic]` typo "potion" nearby — do not quote that word |
| ~80 % BCP / ~10 % conflict analysis / ~10 % decisions | ledger only | N01 C15 | chaff p.3 | "Conflict analysis is also ~10% of the run-time, with the remaining ~80% of the time spent in BCP" | **Slide 4 prints >90 % (N01 C15); this p.3 80/10/10 breakdown stays in the ledger as the difficult-instance breakdown.** Same run; percentages of runtime, not a speedup |
| 1993 / 2002 / 4 of 19 | 5 | N02 C4, C6 | fichte p.67, p.70 | "In 2002, few solvers used the CDCL architecture (4 out of 19)." · "Since 2002, the SAT community has organized annual" · p.67: "1993's DIMACS implementation challenge, introduced the standard ASCII" | DIMACS format from the 1993 challenge; competition annual since 2002; 4/19 is a field-wide count at one event |
| <600 lines | 5 | N02 C9 | een p.19 §5 | "for MINISAT is under 600 lines (not counting comments)" | MiniSat 2004 ext. v1.2; code size, not speed |
| 5 operations | 6 | N03 C7 | ganzinger p.179 §2.3 | "five simple operations" | interface size (Initialize, SetTrue, IsTrue?, Backtrack, Explanation) |
| 4 first / 7 second places | 6 | N03 C11 | demoura2008z3 p.337 §1 | "won 4 first places, and 7 second places" | SMT-COMP'07 **prototype**; competition ≠ correctness |
| ≤8 axioms | 8–9 | N04 C18 | paulson2019lcf p.10 §5.2 | "typically contain no more than eight axioms" | typical, not guaranteed; size of the kernel input, not a speed claim |
| 230 µs = 11,500 cyc round trip; 5,750 cyc = 115 µs one-way | 10 | N05 1.1 | liedtke1995 p.7 T2 | "Mach 486, 50 230 ⟨µ⟩s 5750" | Mach 3.0, 1-byte RPC, i486/50, 1995; **never write "230 µs = 5,750 cyc"** (round trip = 2 IPC ops) |
| 10 µs = 500 cyc round trip; 250 cyc = 5 µs one-way | 10 | N05 1.1 | liedtke1995 p.7 T2 | "L3 486, 50 10 ⟨µ⟩s 250" | L3, same benchmark, same split |
| 250 cyc / 5.00 µs | 10 | N05 1.4 | elphinstone p.3 T1 | "Original 1993 i486 50 250 5.00" | original L4, **one-way**, i486/50 |
| 121 cyc / 0.75 µs | 10 | N05 1.4 | elphinstone p.3 T1 | "Original 1997 Pentium 160 121 0.75" | original L4, **one-way**, 1997 Pentium/160 — **not** a 486 number (ruling 1) |
| 23× | 10 | N05 1.1 | liedtke1995 p.7 T2 (our division) | 230 / 10 | our arithmetic on T2; the paper's own claim is 22× (1993, second-hand) |
| 3.6× / 5.9× | 10 | N05 2.3 | elphinstone p.4 T2 (our division) | 23.0 / 6.4 · 37.6 / 6.4 | growth of Pistachio / Fiasco.OC over the 6.4 kLOC original; authors' retrospective; **x86 vs the original's build — not like-for-like** |
| 6.4 / 23.0 / 37.6 / 10.2 kLOC | 10 | N05 2.3 | elphinstone p.4 T2 | "Pistachio x86 22.4 1.4 23.0 … Fiasco.OC x86 36.2 1.1 37.6 … seL4 ARMv6 9.7 0.5 10.2" | kernel C + asm, *that* snapshot; **23.0 / 37.6 are x86, 10.2 is a later ARMv6 build — print the architecture with every kLOC, no like-for-like growth claim** |
| 4,900 / 13,000 / 5,700 LOC | 12 | N05 4.4 | klein2009 p.10 T1 | "abst. — 4,900" · "exec. 5,700 13,000" | abstract spec Isabelle LOC / executable spec Isabelle LOC / executable Haskell LOC — **spec, not code** |
| 8,700 C + 600 asm; 7,500 verified | 12 | N05 4.4 | klein2009 p.1; ts2026proofstats | "comprises 8,700 lines of C code and 600 lines of assembler" / "7,500 lines of C code" | 2009 snapshot (8.7k); 7,500 is the verified subset, a different build from 9.5k/8.8k; assembly + ~1,200 boot lines excluded |
| 110,000 / 55,000 proof lines | 12 | N05 4.4/4.5 | klein2009 p.10 T1 | "abst. — 4,900 ∼75 110,000" · "exec. 5,700 13,000 ∼80 55,000" | per-layer in Table 1; excludes frameworks/libraries/generated → 165,000 < 200,000 |
| 200,000 lines | 12 | N05 4.5 | klein2009 p.10 (note to T1) | "is 200,000 lines of Isabelle script" | **2009, this proof only**, incl. frameworks/libraries/generated; ≠ 400k (all projects, 2014) ≠ 500k (2015 stats) |
| >150 invariants (Table: ~75 + ~80 ≈ 155) | 12 | N05 4.3 | klein2009 p.10 T1 + §5.2 | "We have proved over 150 invariants on the different specification levels" | across spec levels, not "properties of the system"; round to ">150" |
| 80 % of phase-1 effort on invariants | 12 | N05 4.3 | klein2009 §5.2 | "80 % of the effort in the first refinement went into establishing invariants" | first refinement only; the correspondence proof was the other 20 % |
| 20 py = 9 + 11; 2.2 py kernel | 12 | N05 4.6 | klein2014tocs p.2:23 | "about 20 py: 9 py went into the formal frameworks and tools, and 11 py on the seL4-specific proof" | proof only; Fig. 19 table sums 20.5; 25 py = whole project — never merged; 2.2 py is kernel development |
| 144 / 16 / 54 / 160 | 12 | N05 4.7 | klein2014tocs p.2:59; ts2026proofstats | "the formal verification has uncovered another 144 defects and resulted in 54 further changes" | 144 = C-verification phase; 16 = pre-verification (testing/student projects + x86 port); 54 = changes, not bugs; 160 = all C bugs |
| 11,736 instructions | 12 | N05 4.8 | sewell p.1 | "11 736 instructions on the binary level" | gcc 4.5.1 -O1 binary of a 9,500-LoC snapshot (other build); assembly still omitted; translation validation, not a verified compiler |
| 372 (±3) cycles per IPC **call** | 12 | N05 1.5 | sel4project2026perf | "IPC call: Time in cycles for invoking a server in a different address space on the same core." | Armv7a A9/i.MX6/Sabre 1.0 GHz, mean (std dev), sel4bench, 2026, **project-reported**; reply = 353 (±2), different operation |

## Answer to the P0 question

Neither Mach nor gen-2 L4 lost on "microkernel vs monolithic": each lost a different property that seL4's design had to buy back. **(I) is only that framing; each clause below carries its locator (point 5's 372 is C-grade).**
1. **Mach lost the kernel's own cost.** Same i486/50, same 1-byte RPC: 230 µs round trip vs L3's 10 µs (Table 2; 23×). The tax sat in the kernel, not in the idea — a 6.4 kLOC L4 did in 10 µs what Mach's kernel did in 230 (liedtke1995 p.7; elphinstone p.4 T2; N05 1.1).
2. **L4 won that cost with machine-specific code, and paid in growth.** Liedtke's own price: µ-kernels are "inherently not portable" because the speed is hand-tuned asm (p.1, §5). With no constraint forcing minimality, Pistachio reached 23.0 and Fiasco.OC 37.6 kLOC against the original 6.4 (3.6× / 5.9×), while seL4 stopped at 10.2 (elphinstone p.4 T2, the authors' own table) — 23.0 / 37.6 are x86 builds against the 6.4 kLOC 486 original, 10.2 is ARMv6, so no like-for-like growth claim follows.
3. **That base was not verifiable afterwards** — "infeasible for a code base not designed for the purpose" — so seL4 was rebuilt from scratch, designed from the beginning for formal reasoning (elphinstone p.3).
4. **seL4 wins because three decisions make smallness provable:** capabilities make naming unforgeable; retyping user-supplied Untyped memory means kernel state is bounded a priori, so invariants are finite; an event kernel with a single stack and no in-kernel page faults preserves C semantics (N05 3.1–3.4). Size makes the proof tractable; the proof then makes size non-negotiable — the loop gen-2 L4 could not enter (I).
5. **The price is stated, not hidden:** 200,000 proof lines, 20 py proof + 2.2 py kernel, 144 defects found — and 372 cycles per IPC call today.
Confidence: **high** that these are the documented reasons (all A-grade, from the design's own papers); **medium** on causal strength — the "grew, therefore unverifiable" account is the seL4 authors' retrospective, not a controlled comparison, and no same-machine seL4-vs-L4 benchmark exists in the pack.
What would change it: an independent post-2010 Mach/L4-vs-seL4 benchmark, or a non-seL4-author history showing gen-2 L4 shrank on its own.

## Gaps and what the deck must not say

- **Never "seL4 is secure/verified".** The proof covers the kernel against its spec; spec validity is unproved (klein2009 p.9), and a verified kernel with unverified drivers/FS still fails (klein2017 p.5). Say: smaller claim, checkable.
- **Never "no bugs since 2009" as a fact.** It is a **project-reported status**, dated, scoped to verified code in verified configurations; defects *did* occur in unverified configs (SMP, x64 VT-x). "seL4 has no bugs" is out.
- **Never "10,000 lines of verified code", and never 10k as spec size.** Verified C is 7,500 (ts page); specs are 4,900 / 13,000 (klein2009 p.10). The seed's دههزار خطی conflation is dead (sources.md ruling 2). Slide 12 says 8,700 + 600, of which 7,500 C verified.
- **Never "millions of variables".** Unsupported by the whole pack; the only scale datum is "tens of thousands" (BMC, gap-only, never printed).
- **No SAT speed multiplier, and no splicing.** Chaff's 1–2 orders (2001, UltraSPARC II, vs GRASP/SATO) ≠ fichte's "orders of magnitude since ~2000" ≠ the 2023 Sbva-CaDiCaL win. Slide 5 carries no digits for progress.
- **Never "DRAT proves UNSAT".** DRAT-trim is an ordinary unverified program; verified checking is a separate route (LRAT/Cake_Lpr). Certificates make the answer checkable, not proved. Same for Isabelle: "smaller trusted base", not "nothing needs trusting" (code generator is inside the kernel; code translation unverified).
- **No Sledgehammer success percentage anywhere** (paywalled, no number obtainable), and never "Isabelle finds the proof" or "checks your specification".
- **Do not put 372 and 121 (or "2–10× faster") in one chart.** Different operation, CPU, clock and decade; "2–10×" is the project's own claim with no independent benchmark. And 121 is a 1997 Pentium number — the plan's "486-era" wording is wrong (ruling 1).
- **Never "144 bugs in seL4".** 144 is the C-verification-phase count; 54 are further changes, not bugs; 160 is all C defects per project stats. Say "144 defects found by the C-verification phase (+16 earlier), 54 further proof-driven changes".
- **Never "seL4 is verified on multicore".** Only an experimental x86 multicore version exists, with "a formal argument that lifts large parts of the functional correctness proof"; the main proof is uniprocessor (klein2014tocs p.2).
- **Never "CaDiCaL won 2023".** That entry was **Sbva-CaDiCaL = CaDiCaL 1.5.3 + a strong preprocessor** (biere p.134) — say "a combination".

## Persian terms (final, frozen for T9/T10)

| FA ← EN | FA ← EN |
|---|---|
| صدق‌پذیری ← satisfiability | بند ← clause |
| انتشار واحد ← unit propagation | تحلیل تعارض ← conflict analysis |
| یادگیری بند ← clause learning | بازگشت غیرزمانی ← non-chronological backtracking |
| لیترال دیده‌بان ← watched literal | سطح تصمیم ← decision level |
| حل‌کننده ← solver | گواهی ← certificate |
| بررسی گواهی ← proof checking | قالب مشترک ← shared format |
| طرح مرجع ← reference design | مسابقه ← competition |
| وضعیت هنر ← state of the art | مهندسی ← engineering |
| نظریه ← theory | تصمیم‌پذیر ← decidable |
| سور ← quantifier | نمونه‌سازی ← instantiation |
| استقرا ← induction | مرتبهٔ بالاتر ← higher-order |
| بدون سور/زمینی ← ground/quantifier-free | ناوردا ← invariant |
| هستهٔ اثبات ← proof kernel | قاعدهٔ استنتاج ← inference rule |
| قضیه ← theorem | تاکتیک ← tactic |
| دستیار اثبات ← proof assistant | پایهٔ اعتماد ← trusted base |
| خودکارسازی ← automation | اثبات ساختاریافته ← structured proof |
| پالایش ← refinement | مشخصه ← specification |
| قابلیت ← capability | تخصیص ← allocation |
| میکروکرنل ← microkernel | هزینهٔ IPC ← IPC cost |
| فراخوانی IPC ← IPC call | رفت‌وبرگشت ← round trip |

Self-check: 11/11 evidence rows have ≥1 note ID + locator; 10 contradictions (6 required + 4 found); every ledger row quoted from a note and tagged with its note claim; 3 claims marked (I) — N03 C19, and each factual clause carries its locator; the two interpretive sentences (lines 68, 72) are marked (I); no new sources; no TODO.
