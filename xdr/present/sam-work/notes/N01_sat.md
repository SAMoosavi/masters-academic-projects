# N01 — SAT, DPLL, CDCL (slides 3–4) · T3

## Question

What is SAT; why is it NP-complete yet solved in practice; what do DPLL's two rules do
(unit propagation + splitting); where do the three CDCL innovations come from (conflict
analysis/clause learning, non-chronological backtracking, efficient BCP); and why are
VSIDS and watched literals *engineering*, not logic. Reading is bounded by `sources.md`
ruling 3: four owned sources + **`fichte2023silent` p.4 (CDCL attribution) and p.7 (hidden structure)**.

## Sources read

| citekey | access | pages actually read |
|---|---|---|
| davis1960putnam (JACM 7(3):201–215) | abstract-only (Crossref abstract = full opening page; full text paywalled) | abstract only, no page locators |
| davis1962dpll (CACM 5(7):394–397) | abstract-only — Crossref abstract is **one sentence** | abstract only |
| marquessilva1999grasp (IEEE TC 48(5):506–521) | abstract-only — Crossref has no abstract field; IEEE abstract via OpenAlex `abstract_inverted_index` | abstract only, no page locators |
| moskewicz2001chaff (DAC '01, 530–535) | **full** — `papers/moskewicz2001chaff.pdf`, 6 pp | p.1–4 read in full; p.5 = end of §7 + references; p.6 = Table 1 + option lists (**not read**) |
| fichte2023silent (borrow, N02's source) | full PDF; **p.4 + p.7** (journal p.67, p.70) | p.4 (CDCL attribution), p.7 (hidden structure) |

**Quote convention:** verbatim cells keep the source's punctuation (C3's “hidden structure” is curly in the PDF); ligatures (ﬁ/ﬂ), lost glyphs and line-break hyphenation are normalised before comparing, and `[sic]` marks an error or artefact of the source. fichte2023silent's tight 3-column measure drops inter-word spaces in its text layer (p.4, p.7), so C3 and the p.4 scale cell were read on the page and grep only after space restoration.

## Claims

| # | statement | source + locator | verbatim (≤25 w) | strength |
|---|---|---|---|---|
| C1 | SAT = find a satisfying assignment for a Boolean function, or show none exists. | chaff p.1 | "determining a satisfying variable assignment, V, for a Boolean function, f, or determining that no such V exists" | strong |
| C2 | SAT is a central NP-complete problem — stated as background, not argued. | chaff p.1 | "SAT is one of the central NP-complete problems." | strong |
| C3 | SAT's worst-case hardness vs its practical success; the pack's standing explanation is empirical "hidden structure", not a theory. | fichte2023silent p.7 (journal p.70, borrow) | "industrial instances contain a “hidden structure” that the SAT solver manages to use implicitly" | moderate |
| C4 | The 1960 DP paper is a *proof* procedure for first-order logic, offered precisely because no decision procedure can exist. | davis1960putnam, Crossref abstract | "while no decision procedure exists for quantification theory there are many proof procedures available" | abstract-only |
| C5 | DP's claimed advantage over Gilmore/Wang: it avoids the exponential blow-up. | davis1960putnam, Crossref abstract | "a uniform proof procedure … which does not ordinarily lead to exponentiation" | abstract-only |
| C6 | Unit propagation: all-but-one literal false ⇒ the last literal is forced; applied transitively until fixpoint or conflict. | chaff p.2 (§2) | "Clauses in this state are said to be unit, and this rule is referred to as the unit clause rule." | strong |
| C7 | Propagation is transitive and stops only at fixpoint or conflict — this is the whole of BCP. | chaff p.2 | "bcp() carries out BCP transitively until either there are no more implications … or a conflict is produced" | strong |
| C8 | Splitting: pick an unassigned variable and give it a value; the assignment is a *decision*, pushed on the stack. | chaff p.1 (§1.2) | "The operation of decide() is to select a variable that is not currently assigned, and give it a value." | strong |
| C9 | Baseline (pre-CDCL) backtracking is chronological: undo the implications, flip the **most recent** decision. | chaff p.2 (§1.2 `resolveConflict()`) | "we can just undo all those implications, flip the value of the decision assignment, and allow BCP to then proceed as normal" | strong |
| C10 | GRASP's defining feature is conflict analysis, added on top of ordinary backtracking search. | marquessilva1999grasp, abstract (DOI §) | "augmentation of basic backtracking search with a powerful conflict analysis procedure" | abstract-only |
| C11 | Analysing a conflict's causes is what licenses jumping back past intermediate decision levels. | marquessilva1999grasp, abstract | "enables GRASP to backtrack nonchronologically to earlier levels in the search tree" | abstract-only |
| C12 | "Recording" conflict causes = clause learning; it prevents re-deriving the same conflict. | marquessilva1999grasp, abstract | "by \"recording\" the causes of conflicts, GRASP can recognize and preempt the occurrence of similar conflicts" | abstract-only |
| C13 | Field-level attribution: GRASP = first pillar (NCB + conflict analysis + learning), Chaff = second pillar; CAV 2009 award to both. | fichte2023silent p.4 (borrow) | "The first pillar of the revolution was the solver GRASP … The second pillar was the CDCL-based solver Chaff" | moderate |
| C14 | Chaff's own conflict scheme is *not* a new logic: it is GRASP's analysis + clause addition + UIP identification. | chaff p.3 (§4, opening) | "philosophically very similar to GRASP, employing the same type of conflict analysis, conflict clause addition, and UIP-identification" | strong |
| C15 | BCP dominates solver cost — this is why the BCP engine, not the learning rule, is the engineering target. | chaff p.2 (§2, opening) | "a major potion [sic] (greater than 90% in most cases) of the solvers' run time is spent in the BCP process" | strong |
| C16 | Watched literals: keep two non-false literals per clause, visit only on falsification; backtracking needs **no** repair, unassign is O(1). | chaff p.2 (§2) | "at the time of backtracking, there is no need to modify the watched literals in the clause database" | strong |
| C17 | VSIDS: one counter per (variable, polarity), bumped by conflict clauses, periodically divided by a constant (no factor stated); state-independent ⇒ negligible overhead, only updated on conflict. | chaff p.3 (§3, items 1 and 5) | "Each variable in each polarity has a counter, initialized to 0." / "(5) Periodically, all the counters are divided by a constant." | strong |
| C18 | The authors' own verdict: the speed came from engineering the loop, not from a smarter learning strategy. | chaff p.4 (§7 Conclusions) | "This speedup is not the result of sophisticated learning strategies for pruning the search space, but rather, of efficient engineering" | strong |
| C19 | Naming: the literature Chaff cites calls the baseline "**Davis-Putnam (DP)**", not DPLL — and modern complete solvers are variants of it. | chaff p.1 (abstract + §1) | "Most existing complete solvers are variants of the Davis-Putnam (DP) search algorithm." | strong |

## Numbers

| value | source | locator | verbatim |
|---|---|---|---|
| > 90 % of runtime in BCP | chaff | p.2 | "a major potion [sic] (greater than 90% in most cases) of the solvers' run time is spent in the BCP process" |
| ≈80 % BCP / ≈10 % conflict analysis / ≈10 % decisions | chaff | p.3 | "Conflict analysis is also ~10% of the run-time, with the remaining ~80% of the time spent in BCP" |
| 1–2 orders of magnitude faster than GRASP(A)/(B) and SATO | chaff | p.1 abstract; p.4 | "one to two orders of magnitude performance improvement on difficult SAT benchmarks" |
| machine: 4 × 336 MHz UltraSPARC II, 4 GB, Solaris; suites DIMACS + CMU | chaff | p.4 (§5) | "4 CPU 336 Mhz UltraSparc II Solaris machine with 4GB main memory" |
| 21 min machine (Gilmore, IBM 704) vs 30 min **by hand** (DP's method) | davis1960putnam | Crossref abstract | "causes the machine to computer [sic] for 21 minutes without obtaining a result was worked successfully by hand computation using the present method in 30 minutes" |
| "tens of thousands of variables and clauses" (BMC) — **gap argument only, never on a slide** | fichte2023silent | p.4 | "tens of thousands of variables and clauses" |
| **no figure for "millions of variables" exists anywhere in this pack** | — | chaff 6 pp, three abstracts searched | not found |

## Contradictions and gaps

1. **DPLL is unquotable.** The 1962 Crossref abstract is one sentence ("The programming of a proof procedure is discussed in connection with trial runs and possible improvements.") — nothing on propagation or splitting. C6–C9 are Chaff's *modern restatement* of the pre-CDCL loop, and Chaff names it "Davis-Putnam (DP)" (C19). So the DP→DPLL naming merge is **not sourced here**. One-word fix available on the already-borrowed page: fichte p.4 reads "a DPLL combines DP and DLL to emphasize both contributions" — requires extending ruling 3 by one sentence.
2. **No resolution rule in the DP abstract.** C4–C5 give motivation and the non-exponential claim only; the variable-elimination step textbooks call "DP resolution" is absent. Also: DP is a *proof* procedure for FOL, so never write "DP solved SAT".
3. **"Non-chronological backtracking" is GRASP's word, not Chaff's.** `grep -i chronolog` over the Chaff PDF = 0 hits; its pseudocode flips the most recent decision (C9). C11/C12 are abstract-only, C13 is secondary. Slide 4 may attribute NCB to GRASP, and must not imply Chaff's text introduces it.
4. **"Millions of variables" is unsupported** — the plan's slide-3 wording ("industry solves million-variable instances") and this node's brief both exceed the pack. The only scale datum is fichte p.4 "tens of thousands" (BMC scope), which per amended ruling 3 is gap argument only, never a slide number.
5. **C3 is sourced but weak**: fichte p.70 calls the hidden-structure explanation "a standard view", and the same page records that there is still no theoretical understanding of why it works. Slide 3 may say "empirical hidden structure"; it may not say "SAT is easy" or claim a theory of it.
6. **Chaff's speedup is dated and scoped**: 2001, UltraSPARC II, DIMACS/CMU, vs GRASP/SATO. Never splice with modern figures or with DP-era history; slide 5 (N02) owns speed numbers.
7. **Extraction artefacts to respect**: "a major potion" is a typo in the paper — keep `[sic]`; chaff p.3 has one paragraph whose text is overlaid/garbled in `pdftotext` (the DLIS discussion) — quote nothing from it.
8. **Deliberately not covered**: restarts, clause deletion, UNSAT proof logging (DRAT), and why CDCL made SMT possible — N02/N03 territory.

## Deck payload

- **اسلاید ۳ — تعریف:** SAT یعنی «آیا تخصیصی از صدق/کذب به متغیرها هست که همهٔ بندها را ارضا کند؟» پاسخ «بله» = یک تخصیص؛ پاسخ «نه» = ناسازگاری. (C1)
- **اسلاید ۳ — مسئله NP-کامل است:** SAT یکی از مسائل مرکزی NP-کامل است؛ «سخت» یعنی بدترین حالت، نه هر نمونه. (C2)
- **اسلاید ۳ — چرا در عمل جواب می‌دهد:** ساختار نمونه‌های واقعی + تبدیل جست‌وجو به موتور استنتاج + مهندسی هر گره. توضیحِ ایستادهٔ منابع همین است: نمونه‌های صنعتی «ساختار پنهان» دارند که حل‌کننده ضمنی از آن استفاده می‌کند — ولی نظریه‌ای برای آن نیست. (C3؛ fichte ص.۷۰)
- **اسلاید ۴ — دو قاعدهٔ DPLL:** انتشار واحد (بند واحد، لیترالِ آخر اجبار می‌شود، تا بسته‌شدن یا تعارض) + شاخه‌بندی/تصمیم (یک متغیر آزاد، یک مقدار). همین دو قاعده تمامِ حلقه است. (C6–C8)
- **اسلاید ۴ — نوآوری ۱ و ۲:** تحلیل تعارض → یادگیری بند؛ و «ثبت علتِ تعارض» اجازه می‌دهد به سطح تصمیمِ عاملِ تعارض برگردیم، نه یک قدم عقب (بازگشت غیرزمانی، ایدهٔ GRASP). (C10–C13؛ C14: روش Chaff همان روش GRASP است)
- **اسلاید ۴ — نوآوری ۳:** BCP کارآمد؛ بیش از ۹۰٪ زمان حل‌کننده در BCP می‌گذرد، پس گلوگاه الگوریتم نیست، پیاده‌سازی است. (C15)
- **اسلاید ۴ — مهندسی، نه منطق:** VSIDS شمارندهٔ هر متغیر در هر قطبیت با تقسیم دوره‌ای (C17)؛ watched literals دو لیترالِ دیده‌بان و بازگشتِ بی‌هزینه (C16)؛ حکم خودِ Chaff: سرعت از مهندسی است نه از یادگیریِ هوشمندتر (C18).
- **گارد ۳–۴:** هیچ عدد سرعت بدون solver + سال + ماشین + خانوادهٔ بنچمارک؛ «میلیون‌ها متغیر» ممنوع (gap 4, 6).

**Figure idea (Typst primitives only — `rect` + `line`, no packages, RTL):** one closed CDCL loop, five boxes in a cycle: «تصمیم» → «انتشار واحد (BCP)» → لوزیِ «تعارض؟» → «تحلیل تعارض / یادگیری بند» → «بازگشت غیرزمانی» → back into BCP. From the diamond, a «خیر» arrow to the next decision; an exit arrow «همهٔ متغیرها مقدار گرفتند» → «صدق‌پذیر». Under the backtrack box: «سطح ۰؟ → ناسازگار». Stroke the three CDCL boxes lighter and the two DPLL boxes heavier — the visual message is that CDCL *adds three boxes around the same DPLL loop*, it does not replace it.

**Persian key terms (frozen for T9):** صدق‌پذیری = satisfiability · انتشار واحد = unit propagation · یادگیری بند = clause learning · بازگشت غیرزمانی = non-chronological backtracking · SAT (Latin, unchanged). Needed by the figure: تحلیل تعارض = conflict analysis · لیترال دیده‌بان = watched literal · سطح تصمیم = decision level.
