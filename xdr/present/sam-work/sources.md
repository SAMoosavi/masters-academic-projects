# Sources — T2 pack · SAT → SAT solvers → SMT → Isabelle/HOL → seL4 + microkernel lineage

Run `xdr/present` · 2026-11-12 · sam-doctor · skills: sam-search, sam-read
Method: every DOI resolved against `api.crossref.org/works/<DOI>`; arXiv via `export.arxiv.org/api`;
open-access links from OpenAlex `best_oa_location` / Semantic Scholar; web refs fetched with HTTP 200.
Seed refs = the 22 numbered entries at the end of `sel4-smt-isabelle.md`. Papers: `sam-work/papers/`
(`<citekey>.pdf` + `<citekey>.src.json` with sha256, retrieved URL, access). No metadata below was typed from memory.
Access: `open` = PDF in `papers/`; `paywalled` = landing page only; `oa-blocked` = OA link exists but returned 403/429.

| citekey | short title | yr | DOI / URL | status | pdf | note | why it is in the deck |
|---|---|---|---|---|---|---|---|
| davis1960putnam | Computing Procedure for Quantification Theory | 1960 | 10.1145/321033.321034 | VERIFIED | — | N01 | the DP resolution procedure — the "DP" in DPLL (slide 3) |
| davis1962dpll | A machine program for theorem-proving | 1962 | 10.1145/368273.368557 | VERIFIED | — | N01 | DPLL itself: unit propagation + splitting (slides 3–4) |
| marquessilva1999grasp | GRASP | 1999 | 10.1109/12.769433 | VERIFIED | — | N01 | clause learning + non-chronological backtracking start here (slide 4) |
| moskewicz2001chaff | Chaff | 2001 | 10.1145/378239.379017 | VERIFIED | papers/moskewicz2001chaff.pdf | N01 | VSIDS + watched literals = the two engineering ideas behind CDCL speed (slide 4) |
| een2004minisat | An Extensible SAT-solver (MiniSat) | 2004 | 10.1007/978-3-540-24605-3_37 | **MISMATCH** — extended version 1.2 (23 pp); local PDF pagination; extraction drops "c" — quotes must be read visually | papers/een2004minisat.pdf | N02 | small, complete reference solver; the design SMT backends copied (slide 5). Not LNCS 502–518 (17 pp) — no LNCS page locators |
| wetzler2014drat | DRAT-trim | 2014 | 10.1007/978-3-319-09284-3_31 | VERIFIED | papers/wetzler2014drat.pdf | N02 | UNSAT answers become machine-checkable — trust chain, slide 12 echo |
| biere2024cadical | CaDiCaL 2.0 | 2024 | 10.1007/978-3-031-65627-9_7 | VERIFIED | papers/biere2024cadical.pdf | N02 | current state of the art; proof-producing CDCL (slides 5, 12) |
| heule2019satcomp | SAT Competition 2018 | 2019 | 10.3233/sat190120 | VERIFIED | — (oa-blocked) | N02 | competition + shared format as the driver of progress (slide 5) |
| fichte2023silent | The Silent (R)evolution of SAT | 2023 | 10.1145/3560469 | VERIFIED | papers/fichte2023silent.pdf | N02 | 30-year progress survey; the only defensible "orders of magnitude" source (slide 5) |
| nelson1979simplification | Simplification by Cooperating Decision Procedures | 1979 | 10.1145/357073.357079 | VERIFIED | — | N03 | Nelson–Oppen: how theories are combined (slide 6) |
| shostak1984deciding | Deciding Combinations of Theories | 1984 | 10.1145/2422.322411 | VERIFIED | — | N03 | the rival combination route; DPLL(T) lineage (slide 6) |
| ganzinger2004dpllt | DPLL(T): Fast Decision Procedures | 2004 | 10.1007/978-3-540-27813-9_14 | VERIFIED | papers/ganzinger2004dpllt.pdf | N03 | the DPLL(T) architecture = slide 6 figure |
| nieuwenhuis2006sat | Solving SAT and SAT Modulo Theories | 2006 | 10.1145/1217856.1217859 | VERIFIED | — | N03 | formal abstract-DPLL → DPLL(T); the theory-solver interface (slide 6) |
| barrett2006smtcomp | First SMT Competition (SMT-COMP 2005) | 2005 | 10.1007/s10817-006-9026-1 | MISMATCH (JAR 35(4) 2005, not 36/2006) | — | N03 | SMT-LIB + benchmark sharing, same argument as SAT competitions (slide 6) |
| demoura2008z3 | Z3 | 2008 | 10.1007/978-3-540-78800-3_24 | VERIFIED | papers/demoura2008z3.pdf | N03 | the solver Sledgehammer calls (slides 8–9) |
| barrett2009smt | Satisfiability Modulo Theories (Handbook ch.) | 2009 | 10.3233/978-1-58603-929-5-825 | VERIFIED | — | N03 | reference survey for what SMT does *not* decide (slide 7) |
| demoura2011smt | SMT: Introduction and Applications | 2011 | 10.1145/1995376.1995394 | VERIFIED | — | N03 | one-paragraph "what SMT is for" for slide 6 |
| paulson1989lcf | The Foundation of a Generic Theorem Prover | 1989 | 10.1007/BF00248324 | VERIFIED | papers/paulson1989lcf.pdf | N04 | LCF kernel + abstract types = the trust argument (slide 8) |
| wenzel1999isar | Isar | 1999 | 10.1007/3-540-48256-3_12 | VERIFIED | — | N04 | structured proof language humans can read (slide 9) |
| nipkow2002isabelle | Isabelle/HOL (book) | 2002 | 10.1007/3-540-45949-9 | VERIFIED (authors metadata-only: Crossref book record has no author field; authors from Springer landing page/cover) | — | N04 | HOL instantiation; textbook anchor for slide 8 |
| boehme2010sledgehammer | Sledgehammer: Judgement Day | 2010 | 10.1007/978-3-642-14203-1_9 | VERIFIED | — | N04 | the SMT→Isabelle bridge, with measured success (slide 9) |
| paulson2019lcf | From LCF to Isabelle/HOL | 2019 | 10.1007/s00165-019-00492-1 | VERIFIED (arXiv 1907.02836, journal_ref matches) | papers/paulson2019lcf.pdf | N04 | 40-year trust lineage in one paper; best single slide-8 source |
| liedtke1993ipc | Improving IPC by Kernel Design | 1993 | 10.1145/168619.168633 | VERIFIED | — | N05 | primary L4 IPC design paper (paywalled here); its "22× faster than Mach" result is only quotable via liedtke1995ukernel p.2 unless a copy is found |
| liedtke1995ukernel | On µ-kernel construction | 1995 | 10.1145/224056.224075 | VERIFIED | papers/liedtke1995ukernel.pdf | N05 | Table 2: Mach 230 µs vs L3 10 µs **round trip** (one-way = 115 µs / 5750 cycles) — the citable Mach number |
| hartig1997performance | Performance of µ-kernel-based systems | 1997 | 10.1145/268998.266660 | MISMATCH (seed DOI 10.1145/263767.263775 → 404; correct DOI used) | papers/hartig1997performance.pdf | N05 | second-gen L4 speed + MkLinux/Mach comparison (slide 10) |
| klein2009sel4 | seL4: Formal Verification of an OS Kernel | 2009 | 10.1145/1629575.1629596 | VERIFIED | papers/klein2009sel4.pdf | N05 | MA→ME→MC chain + Table 1 sizes (slide 12) |
| elphinstone2013l3 | From L3 to seL4 | 2013 | 10.1145/2517349.2522720 | VERIFIED | papers/elphinstone2013l3.pdf | N05 | lineage + Table 1 containing the 121-cycle L4 point (slide 10) |
| murray2013infoflow | seL4: Proof of Information Flow Enforcement | 2013 | 10.1109/SP.2013.35 | VERIFIED | papers/murray2013infoflow.pdf | N05 | security properties on top of functional correctness (slide 12) |
| sewell2013translation | Translation Validation for a Verified OS Kernel | 2013 | 10.1145/2491956.2462183 | VERIFIED | papers/sewell2013translation.pdf | N05 | C→binary step; how the proof reaches machine code (slides 12–13) |
| klein2014tocs | Comprehensive Formal Verification of an OS Microkernel | 2014 | 10.1145/2560537 | VERIFIED | papers/klein2014tocs.pdf | N05 | 20 py, 144 defects, full proof architecture — the numbers paper |
| klein2014proofeng | Proof Engineering Considered Essential | 2014 | 10.1007/978-3-319-06410-9_2 | VERIFIED | papers/klein2014proofeng.pdf | N05 | why 200k proof lines need engineering (slide 12 footnote) |
| klein2017provably | Provably Trustworthy Systems | 2017 | 10.1098/rsta.2015.0404 | MISMATCH (seed authors wrong: Elphinstone/Heiser/Sewell are not authors; actual = Klein, Andronick, Keller, Matichuk, Murray, O'Connor) | papers/klein2017provably.pdf | N05 | what assurance does *not* cover (slide 13) |
| ts2026proofstats | Proof Statistics: seL4 | n.d. (retr. 2026-11-12) | trustworthy.systems/projects/OLD/l4.verified/numbers | VERIFIED (HTTP 200) | — (html) | N05 | canonical stats: 8,700/600/7,500, 200k, 144, 25 py |
| sel4project2026proofs | seL4 Proofs | n.d. (retr. 2026-11-12) | sel4.systems/Verification/proofs.html | VERIFIED (HTTP 200) | — (html) | N05 | what each proof layer claims; "10,000 lines of verified code" |
| sel4project2026perf | Performance | n.d. (retr. 2026-11-12) | sel4.systems/performance.html | VERIFIED (HTTP 200) | — (html) | N05 | 372 (3) cycles IPC call + the project's 2–10× claim |
| ~~dijkstra_ewd249~~ | *no source* | — | — | **STRIKE — not used; slide 2 carries no quotation** | — | — | F8 ruling: no EWD text was ever fetched; the plan's slide-2 quote is deleted, not sourced |

Seed ref 9 was arXiv-only; journal version identified (DOI above). Seed refs 3–5 are the three web rows. All 22 seed refs accounted for: 21 mapped to a row, 1 (ref 8, Härtig) re-DOI'd.

## Note assignments (each source exactly once)

| note | # | citekeys | gap? |
|---|---|---|---|
| N01 SAT / DP / DPLL / CDCL | 4 | davis1960putnam, davis1962dpll, marquessilva1999grasp, moskewicz2001chaff | only Chaff readable locally; DP/DPLL/GRASP are paywalled → those claims stay `abstract-only`. **Borrow condition:** ruling 3 — `fichte2023silent` for the p.4 attribution quote and the hidden-structure gap argument only, never as a slide number or perf figure; the mechanism comes from Chaff (open PDF); nothing is attributed to DP/DPLL/GRASP beyond their abstracts |
| N02 solvers + competition | 5 | een2004minisat, wetzler2014drat, biere2024cadical, heule2019satcomp, fichte2023silent | competition results PDF is oa-blocked; no 2023/24 results source verified → do not cite a post-2018 winner list |
| N03 SMT | 8 | nelson1979simplification, shostak1984deciding, ganzinger2004dpllt, nieuwenhuis2006sat, barrett2006smtcomp, demoura2008z3, barrett2009smt, demoura2011smt | 6 of 8 paywalled (all but ganzinger2004dpllt, demoura2008z3). Those two carry DPLL(T) + solver architecture only — **not** quantifiers/induction/higher-order (0 hits for 'induct'/'higher-order' in any ligature form; 'quanti' = 11 hits in z3 — quantified reasoning is heuristic instantiation (E-matching), not a decision procedure). Slide 7's "SMT cannot do induction or higher-order" is **not sourced**: SMT solvers decide ground formulas over theories; quantified/inductive/higher-order reasoning is outside that core — **OUR INFERENCE**. Support: **paulson2019lcf** (open) p.8 (HOL calculus is higher-order with a quantifier rule; induction ×3 pp.8/14/20, `quantifier` ×4) + the 0-hit grep above; `barrett2009smt` unread/paywalled → survey claim only, no quote. Defensible fallback line: "SMT is a decision procedure — it cannot invent an invariant." Counts: `grep -o -i 'higher.order'` = 24 in body pp.2–18 / 51 incl. refs; hyphenated-only = 23 / 37 |
| N04 Isabelle | 5 | paulson1989lcf, wenzel1999isar, nipkow2002isabelle, boehme2010sledgehammer, paulson2019lcf | Isar, the book, and Sledgehammer are paywalled; slide 9's Sledgehammer claim must come from the open LCF paper + Z3, not from a % |
| N05 seL4 + lineage | 13 | see cluster split below | no source gap; reading is bounded by the split below |

**N05 cluster split** (one note, ≤150 lines; 13 sources → 5 clusters). Read in full: `liedtke1995ukernel`, `elphinstone2013l3`, `klein2009sel4`, `klein2014tocs`, `klein2017provably`. Locator-only (cite a table/section, do not summarize): the other 8. `liedtke1993ipc` is **abstract-only** — paywalled, no local copy; only its 22× result as quoted in `liedtke1995ukernel` p.2 is citable.

| N05 cluster | sources | what it may carry |
|---|---|---|
| IPC cost | liedtke1995ukernel (Table 2), hartig1997performance, elphinstone2013l3 (Table 1), sel4project2026perf, liedtke1993ipc (**abstract-only** — 22× claim only as quoted in liedtke1995ukernel p.2, i486) | measured Mach/L4/seL4 latency, dated per machine, round trip vs one-way stated |
| L4 design principle | liedtke1995ukernel, elphinstone2013l3 | minimality, fast IPC path, "IPC is the root of the design" — restated off the open papers; the 1993 table is not openable |
| MA/ME/MC chain | klein2009sel4, klein2014tocs, sewell2013translation, murray2013infoflow | abstract→executable→C→binary + infoflow on top |
| proof/code stats | klein2009sel4 p.1/p.10, klein2014tocs, ts2026proofstats, sel4project2026proofs, klein2014proofeng | 8.7k/600, 7.5k, 4.9k/13k, 200k, 144, 20 py — each from its own locator |
| what is not proved | klein2017provably, sel4project2026proofs, sewell2013translation | hardware, unverified code, configurations, stated assumptions |

## Ledger rulings (professor, T2-r1 — binding for T8/T14)

1. **121 cycles is the original L4 on 1997 Pentium/160 MHz** (elphinstone2013l3 Table 1); the 1993 i486/50 row is 250 cycles. The plan's "486-era" wording is wrong.
2. **10k = verified C code, not spec size** (sel4project2026proofs); the specs are 4.9k abstract / 13k executable (klein2009sel4 p.10 Table 1).
3. **N01 borrow condition:** `fichte2023silent` may be borrowed for N01 **only** for (a) the p.4 GRASP/Chaff attribution quote and (b) the gap argument (hidden structure, p.7/journal p.70); never as a slide number or a performance figure.
4. **Slide-2 Dijkstra quote: STRICKEN** — no EWD source in the run; slide 2 carries no quotation.

## Numbers ledger (doctor-level presence check; T14/T8 must re-quote verbatim)

| number | where the deck uses it | source · locator | verbatim | scope caveat | present |
|---|---|---|---|---|---|
| Mach IPC cost | slide 10 | liedtke1995ukernel, p.7 Table 2 | extract: "Mach 486, 50 230 s 5750" (µ symbol dropped by pdftotext; column header = "RPC time (round trip)", cycles column = "(oneway)") | **230 µs is a 1-byte RPC round trip (two IPC ops); one-way = 115 µs / 5750 cycles.** 1995 measurement, Mach 3.0 on i486/50 | YES |
| L4 121 cycles | slide 10 | elphinstone2013l3, Table 1 (PDF p.3) | "Original 1997 Pentium 160 121 0.75" | **ruling 1: 121 = 1997 Pentium/160; i486/50 row = 250 cycles**; both are one-way IPC (Table 1 caption) | YES |
| seL4 372 cycles | slide 12 | sel4project2026perf | "Armv7a 32 A9/i.MX6/Sabre 1.0 GHz 372 (3)" | 2020s sel4bench, ARMv7a, mean (std dev); IPC *call*, not reply | YES |
| 8.7k C + 600 asm | slide 12 | klein2009sel4 p.1 (also p.10 Table 1 "impl. 8,700 15,000 0") | "comprises 8,700 lines of C code and 600 lines of assembler" | kernel implementation; 7,500 of the C is verified | YES |
| 7.5k verified C | slide 12 | **ts2026proofstats only** — `grep 7,500` = 0 in klein2009sel4 | "7,500 lines of C code. We currently do not verify the assembly code" | verified C of the 8,700; asm + boot unverified | YES |
| 200k proof lines (paper) | slide 12 | klein2009sel4 p.10, Table 1 note | "is 200,000 lines of Isabelle script" | 2009 figure, proof only; **the paper never says "proof script"** | YES |
| 200k proof lines (project page) | slide 12 | ts2026proofstats | "All together 200,000 lines of Isabelle proof script." | stats page notes ~500k by 2015 — say which year | YES |
| 20 person-years | slide 12 | klein2014tocs p.2:23 | "about 20 py: 9 py … frameworks and tools, and 11 py … seL4-specific proof" | proof only; +2.2 py kernel dev. Stats page's "25 person years" is a different, wider scope — never merge the two | YES |
| 144 bugs | slide 12 | klein2014tocs p.2:59; ts2026proofstats | "the formal verification has uncovered another 144 defects and resulted in 54 further changes" | C-verification phase only; 16 further defects found pre-verification | YES |
| 4.9k spec lines | slide 12 | klein2009sel4 p.10 Table 1 | "abst. — 4,900" | abstract spec, Isabelle LOC | YES |
| 13k spec lines | slide 12 | klein2009sel4 p.10 Table 1 | "exec. 5,700 13,000" | executable spec, Isabelle LOC (Haskell 5,700) | YES |
| 10k "spec lines" | **not used on any slide; guard row — never present 10k as spec size** | sel4project2026proofs ("in the entire 10,000 lines of verified code") + seed error at `sel4-smt-isabelle.md:89` ("اثبات یک کرنل ده‌هزار خطی") | "in the entire 10,000 lines of verified code" | **verified *code*, not spec**; specs are 4.9k/13k (klein2009sel4 p.10). The seed conflated the two — ruling 2 | NO (not a spec count) |

## What is still missing

1. **Mach IPC cost** is now sourced, but only as a 1995 i486 measurement (Liedtke's own table) and via the 1993 paper's 22× claim as *quoted* in the 1995 paper p.2 (the 1993 original is paywalled). No independent 2020s Mach benchmark exists in the pack — keep the claim historical and dated.
2. **SAT-competition results past 2018** — the 2018 report is the newest verified source; anything about "current" winners or speedups is unsupported. Slide 5 must use fichte2023silent's aggregate claim, not a fresh leaderboard.
3. **Sledgehammer success rate** — boehme2010sledgehammer is paywalled (metadata only). If slide 9 wants a number, drop it or find an OA copy; otherwise state the mechanism only.
4. **N01 readability** — DP/DPLL/GRASP have no local PDF. N01's note will be `abstract-only` for three of four sources (ACM DL blocks this network); the CDCL attribution sentence is covered by the `fichte2023silent` borrow (ruling 3). Slide 4's mechanism claims rest on Chaff + secondary descriptions.
5. **"No functional-correctness bug since 2009"** — the pack has the project's *reported status* pages only. Keep the plan's risk wording: project-reported, dated, scoped to verified configurations.
6. **Fiasco/Pistachio "lost by growing"** — supported by elphinstone2013l3 (open PDF), but the paper frames it as design history, not a controlled comparison. Say "the authors' retrospective", not "proven".

## Self-check
- 36 rows, all with a status: 31 VERIFIED (incl. 3 web, 1 with authors metadata-only), 4 MISMATCH, 1 STRIKE (Dijkstra — no source), 0 NOT FOUND (1 seed DOI dead → replaced).
- 18 PDFs in `sam-work/papers/`, each `pdfinfo`-parseable and sha256'd in its `.src.json`; 17 rows landing-page only, marked `paywalled`/`oa-blocked`.
- Every DOI came from a Crossref/S2/arXiv/OpenAlex response or an HTTP fetch this session; no DOI typed from memory.
- Note coverage: N01 4, N02 5, N03 8, N04 5, N05 13 — all ≥4; N05 bounded to 5 clusters, 5 full reads + 8 locator-only.
- Rework re-verified against the files this session: `pdfinfo` een2004minisat = 23 pp; `grep 7,500` klein2009sel4 = 0; p.10 = "Isabelle script"; numbers page = "Isabelle proof script"; liedtke1995ukernel Table 2 header "RPC time (round trip)"; elphinstone2013l3 Table 1 = i486/50 250, Pentium/160 121; proofs.html = "10,000 lines of verified code".
