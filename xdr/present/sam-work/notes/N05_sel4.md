# N05 — seL4: design decisions, proof chain, and what assurance does not cover

T7 · sam-master · 2026-11-12 · skills: sam-read, sam-search · 5 clusters, ≤150 ln · every PDF quote re-extracted with `pdftotext -layout` this session.
**Extraction convention:** pdftotext drops the `µ` glyph and italic markup. Quoted text below restores it as `⟨µ⟩`, and drops the space pdftotext inserts before a full stop after italic markup ("MA ."); table rows are whitespace-normalised (column gaps collapsed to `·`). Web quotes (sel4project2026\*, ts2026proofstats) come from HTTP fetch on 2026-11-12, not pdftotext. Everything else is byte-for-byte from the text layer.

## Question

What three design decisions let seL4 succeed where Mach and second-generation L4 failed, what exactly does its proof chain establish (and at what measured cost in lines, person-years and IPC cycles), and which links of that chain are *outside* the proof?

## Sources read

| citekey | depth | what it carried here |
|---|---|---|
| liedtke1995ukernel | full | Table 2 (Mach/L3 cost), minimality principle §2, non-portability §5 |
| elphinstone2013l3 | full | Table 1 (121 cyc), Table 2 (kLOC growth), §3.1–3.4 design retrospective, §4.1 event kernel |
| klein2009sel4 | full | MA→ME→MC (p.8), Table 1 + >150 invariants + 200k + 20 py (p.10) |
| klein2014tocs | full | 144 defects (2:59), 20 py = 9+11 (2:23), confidentiality config assumptions (2:41) |
| klein2017provably | full | the not-proved list: TLB/cache/time, boot, tool chain (p.6) |
| hartig1997performance | locator-only | §5.2 Table 2 getpid, §5.3 AIM 5 % (not re-derived) |
| murray2013infoflow | locator-only | abstract: intransitive non-interference, 8,830 LoC, timing excluded |
| sewell2013translation | locator-only | abstract: C→11,736 instructions, gcc 4.5.1 -O1, asm omitted |
| klein2014proofeng | locator-only | abstract: ~400,000 lines of Isabelle/HOL artefacts (all projects) |
| ts2026proofstats | locator-only | 7,500 verified C, boot 1,200, 200k, 25 py, 160 bugs |
| sel4project2026proofs | locator-only | "no functional correctness defects in verified code since … 2009"; "10,000 lines of verified code" |
| sel4project2026perf | locator-only | 372 (3) cyc IPC call row; "2 to 10 times" claim |
| liedtke1993ipc | **abstract-only** | paywalled, no local copy — only its 22× result *as quoted* in liedtke1995ukernel p.2 |

## Claims

### Cluster 1 — IPC cost (all labels explicit: round trip ≠ one-way ≠ call)
| # | statement | locator | verbatim (≤25 w) | str |
|---|---|---|---|---|
| 1.1 | Same CPU, same 1-byte RPC: Mach (v3.0 per fn 6, p.5) = 230 µs round trip / 5,750 cycles one-way (= 115 µs); L3 = 10 µs round trip / 250 cycles one-way (= 5 µs). Table 2's own ratio is 23×. | liedtke1995ukernel p.7 Table 2 (cols "RPC time (round trip)", "cycles/IPC (oneway)"); version fm p.5 fn 6 | "Mach 486, 50 230 ⟨µ⟩s 5750" … "L3 486, 50 10 ⟨µ⟩s 250" | A |
| 1.2 | Table 2 measures a round trip = **two** IPC operations, so every **µs** figure from it halves when quoted one-way; the cycles column is already labelled one-way and does not. | liedtke1995ukernel p.7, text under Table 2 | "Table 2 gives the costs of echoing one byte by a round trip RPC, i.e. two IPC operations." | A |
| 1.3 | The headline ‘22× faster than Mach’ is the *1993* paper's claim, restated in a footnote; the 1993 paper itself was not read. | liedtke1995ukernel p.2 fn. 2 (quoting liedtke1993ipc) | "1993] is 22 times faster than in Mach, both running on a 486." | B |
| 1.4 | 121 cycles is original L4 on a **1997 Pentium/160 MHz**, one-way; the 1993 i486/50 row is 250 cycles. 121 is *not* a 486 number. | elphinstone2013l3 p.3 Table 1 (caption "One-way IPC cost") | "Original 1993 i486 50 250 5.00" … "Original 1997 Pentium 160 121 0.75" | A |
| 1.5 | seL4 today: 372 (±3) cycles for an IPC **call** on Armv7a A9/i.MX6 at 1.0 GHz; but elphinstone's 2013 table has 316 cycles **one-way** on the same core — different operation, different number. | sel4project2026perf; elphinstone2013l3 p.3 Table 1 | "IPC call: Time in cycles for invoking a server in a different address space on the same core." / "seL4 2013 Cortex A9 1,000 316 0.32" | B/A |
| 1.6 | Second-gen L4 kept system-level overhead small: L4Linux AIM throughput 5 % below native Linux, and the MkLinux penalty was 5× (in-kernel) / 7× (user) larger. | hartig1997performance p.1 abstract, §5.2–5.3 | "AIM benchmarks report a maximum throughput which is only 5% lower than that of native Linux." | B |

### Cluster 2 — L4 minimality, and why gen-2 L4 grew (authors' retrospective, not "proven")
| # | statement | locator | verbatim (≤25 w) | str |
|---|---|---|---|---|
| 2.1 | The minimality principle: a concept stays in the kernel only if removing it would destroy required functionality. | liedtke1995ukernel p.2 §2; restated elphinstone2013l3 p.3 §3.1 | "a concept is tolerated inside the ⟨µ⟩-kernel only if moving it outside the kernel … would prevent the implementation of the system's required functionality" | A |
| 2.2 | Liedtke's stated design drivers are minimality **and** IPC speed, and he concedes µ-kernels are "inherently not portable" because speed came from hand-tuned, machine-specific code. | liedtke1995ukernel p.1 abstract, §5 | "illustrate why ⟨µ⟩-kernels are inherently not portable, although they improve portability of the whole system" | A |
| 2.3 | The L4 line grew 3.6× (Pistachio, 23.0 vs 6.4 kLOC) and 5.9× (Fiasco.OC, 37.6 vs 6.4), while seL4 stayed at 10.2; verification became the argument for staying small, and no L4 kernel is ‘pure’ (all keep a scheduler). | elphinstone2013l3 p.4 Table 2 + §3.1 | "Pistachio x86 22.4 1.4 23.0 … Fiasco.OC x86 36.2 1.1 37.6 … seL4 ARMv6 9.7 0.5 10.2" | A |
| 2.4 | The reason gen-2 code was *not* retro-verifiable is stated as size + not being designed for it — seL4 was rebuilt from scratch instead. | elphinstone2013l3 p.3 | "Aiming for formal verification, which seemed infeasible for a code base not designed for the purpose, we instead opted for a from-scratch implementation" | A |

### Cluster 3 — the three seL4 decisions
| # | statement | locator | verbatim (≤25 w) | str |
|---|---|---|---|---|
| 3.1 | Decision 1 — capability model: all kernel objects and address spaces are named by unforgeable capabilities, not by convention. | klein2009sel4 p.2 §2.1 | "Memory management in seL4 is explicit: both in-kernel objects and virtual address spaces are protected and managed via capabilities." | A |
| 3.2 | Decision 2 — **no dynamic kernel memory**: kernel objects exist only by retyping user-supplied Untyped memory, so kernel state is bounded a priori. | elphinstone2013l3 p.10 §3.4.3 Table 3 | "Retyping is the only way to create objects in seL4." / "all spatial allocation is explicit and directed by user-level code, including kernel memory" | A |
| 3.3 | Decision 3 — designed to be proved *from the start*, which is what the gen-2 code bases were not. | elphinstone2013l3 p.3 | "Unlike any of the other systems, seL4 is designed from the beginning to support formal reasoning about security and safety" | A |
| 3.4 | Supporting choice: event kernel with a **single** kernel stack (no per-thread kernel stacks), partly because it keeps the C semantics provable. | klein2009sel4 p.5 (single kernel stack); elphinstone2013l3 p.12 §4.1 (event kernel, C semantics) | "using an event-based kernel execution model, with a single kernel stack" / "An event-based kernel that avoids in-kernel page-fault exceptions preserves the semantics of the C language." | A |
| 3.5 | Drivers and memory management stay in user space: the kernel keeps only grant/map/flush for memory. | liedtke1995ukernel p.3 §2.1 "I/O" | "Controlling I/O rights and device drivers is thus also done by memory managers and pagers on top of the ⟨µ⟩-kernel." | A |

### Cluster 4 — the proof chain MA → ME → MC and its price
| # | statement | locator | verbatim (≤25 w) | str |
|---|---|---|---|---|
| 4.1 | Two refinement theorems, composed by transitivity: ME refines MA, MC refines ME, therefore MC refines MA. MC is the C program read into Isabelle. | klein2009sel4 p.8 §4.5 (Thm 1–3) | "Theorem 1. ME refines MA. … Theorem 2. MC refines ME." | A |
| 4.2 | The chain is bounded by assumptions at both ends: compiler, assembly, hardware, and boot/init (~1.2 kLOC) are assumed, and only entry/exit points are related. | klein2009sel4 p.8 "Assumptions" | "We currently omit correctness of the boot/initialisation code which takes up about 1.2 kLOC of the kernel" | A |
| 4.3 | >150 invariants sit across the layers, and establishing them — not the correspondence proof — was the bulk of the work. | klein2009sel4 p.10 Table 1 + §5.2 | "We have proved over 150 invariants on the different specification levels" / "80 % of the effort in the first refinement went into establishing invariants" | A |
| 4.4 | Sizes: abstract spec 4,900 Isabelle LOC; executable spec 5,700 Haskell / 13,000 Isabelle; implementation 8,700 C / 15,000 Isabelle, 0 invariants. | klein2009sel4 p.10 Table 1 | "abst. — 4,900 ∼75 110,000" · "exec. 5,700 13,000 ∼80 55,000" · "impl. 8,700 15,000 0" (cells joined by ·) | A |
| 4.5 | 200,000 lines of Isabelle script is the whole proof **including** frameworks, libraries and generated proofs — larger than Table 1's 165,000 proof lines. | klein2009sel4 p.10, note to Table 1 | "The overall size of the proof, including framework, libraries, and generated proofs (not shown in the table) is 200,000 lines of Isabelle script." | A |
| 4.6 | Effort: 20 py of proof = 9 py frameworks/tools + 11 py seL4-specific (≈8 py first refinement, 3 py second); kernel development was 2.2 py. Text says "about 20"; the Fig. 19 table totals 20.5 py. | klein2014tocs p.2:23 (also klein2009sel4 p.10) | "about 20 py: 9 py went into the formal frameworks and tools, and 11 py on the seL4-specific proof" | A |
| 4.7 | The proof found 144 defects in the C-verification phase and forced 54 further (non-bug) code changes; 16 more predate verification — "testing and internal student projects" = student projects + the x86 port; 160 in total. | klein2014tocs p.2:59 §7.3.1; ts2026proofstats | "the formal verification has uncovered another 144 defects and resulted in 54 further changes to the code to aid in the proof" | A |
| 4.8 | The chain reaches the binary by **translation validation**, not by a verified compiler: 11,736 instructions of gcc 4.5.1 -O1 output checked against C semantics. | sewell2013translation p.1 abstract | "from around 9 500 lines of C source code down to 11 736 instructions on the binary level" | B |
| 4.9 | On top of functional correctness: intransitive non-interference for 8,830 LoC of C, explicitly excluding timing behaviour. | murray2013infoflow p.1 abstract | "a variant of intransitive noninterference" … "fine-grained timing behaviour of the hardware is not covered by the formal baseline model" | B |

### Cluster 5 — what is *not* proved
| # | statement | locator | verbatim (≤25 w) | str |
|---|---|---|---|---|
| 5.1 | Not proved #1: that the specification is the *intended* one. The proof constrains implementation vs spec, nothing above that. | klein2009sel4 p.9 | "The proof does not guarantee that the specification describes the behaviour the user expects." | A |
| 5.2 | Not proved #2: compiler, assembly, boot, and hardware. The model has no TLB, no caches, no execution time, only an abstracted context/mode switch and interrupt controller. | klein2017provably p.6; klein2009sel4 p.1 | "it does not contain the TLB and caches, it does not model the initialisation of the kernel and the boot process of the machine" | A |
| 5.3 | Not proved #3: covert/timing channels — a direct consequence of time being absent from the model. | klein2017provably p.6; murray2013infoflow p.1 | "The absence of time in the model is important for information flow: the proof does not show absence of timing side channels." | A |
| 5.4 | Not proved #4: configurations. Confidentiality additionally assumes non-timer interrupts disabled and no partition able to destroy partition-crossing resources; SMP coverage is separate/experimental. | klein2014tocs p.2:41; p.2 (multicore) | "The confidentiality proof makes a few further assumptions about the system configuration" | A |
| 5.5 | The project reports no functional-correctness defects in verified code since 2009 (as of 2026-11-12) — its own status claim, scoped to verified code — defects *have* occurred in unverified configs (SMP, x64 VT-x). | sel4project2026proofs | "there have been no functional correctness defects in verified code since the functional correctness proof completed in 2009" | C |
| 5.6 | System ≠ kernel: verified kernel + unverified drivers/FS still fails. The papers say this; no slide may claim seL4 is secure. | klein2017provably p.5 | "functional correctness alone does not yet tell us that the specified behaviour is also the intended behaviour" | A |

## Numbers

| value | locator | scope (must travel with the number) |
|---|---|---|
| 230 µs · 5,750 cyc | liedtke1995ukernel p.7 T2; version fm p.5 fn 6 | Mach, 1-byte RPC on i486/50, 1995 — **two different quantities**: 230 µs **round trip** = 11,500 cyc, and 5,750 cyc = **one-way** = 115 µs. Never write "230 µs = 5,750 cyc" |
| 10 µs · 250 cyc | liedtke1995ukernel p.7 T2 | L3, i486/50, same benchmark, same split: 10 µs **round trip** = 500 cyc; 250 cyc **one-way** = 5 µs |
| 22× | liedtke1995ukernel p.2 fn.2 | L3 vs Mach, both on a 486 — 1993 claim quoted second-hand; Table 2's own ratio is 23× |
| 121 cyc / 0.75 µs | elphinstone2013l3 p.3 T1 | original L4, **1997 Pentium/160 MHz**, one-way; the 1993 i486/50 row of the same table is 250 cyc / 5.00 µs |
| 372 (3) / 353 (2) cyc | sel4project2026perf | Armv7a A9/i.MX6/Sabre 1.0 GHz, IPC **call** / **reply**, mean (std dev), sel4bench, retrieved 2026 |
| 316 cyc / 0.32 µs | elphinstone2013l3 p.3 T1 | seL4 2013, Cortex A9 1 GHz, one-way — not the same quantity as 372; klein2009sel4 p.10 adds 224 cyc for an ARMv6/532 MHz C fastpath that was not yet in the 2009 verified code base (fastpath verification is klein2014tocs §4.6) |
| 8,700 C + 600 asm | klein2009sel4 p.1 (T1 p.10: impl. 8,700 / 15,000 Isabelle) | kernel implementation, 2009 snapshot |
| 7,500 verified C | ts2026proofstats | assembly + ~1,200 boot lines excluded |
| 4,900 / 13,000 / 5,700 | klein2009sel4 p.10 T1 | abstract-spec Isabelle LOC / executable-spec Isabelle LOC / executable Haskell LOC |
| 200,000 | klein2009sel4 p.10 | proof script incl. frameworks+libraries+generated, 2009; project page notes ~500,000 by 2015 |
| ≈155 (">150") invariants | klein2009sel4 p.10 T1 (~75 abst. + ~80 exec.) | Table 1's ~75 + ~80 ≈ 155; the prose says "over 150". Across spec levels; not "properties of the system" |
| 20 py = 9 + 11 (table 20.5) | klein2014tocs p.2:23, Fig. 19 | **proof only**; kernel dev 2.2 py separately; prose says "about 20", the Fig. 19 table sums to 20.5 py; stats page's 25 py = whole project, never merged |
| 144 (+54) | klein2014tocs p.2:59 | defects found in C-verification phase (+54 = changes, not bugs); the 16 earlier came from "testing and internal student projects" = student projects + x86 port; 160 total (ts2026proofstats) |
| 11,736 instructions | sewell2013translation p.1 | gcc 4.5.1 -O1 binary of a 9,500-LoC snapshot; assembly still omitted |

## Contradictions and gaps

1. **22× vs 23×.** Liedtke's footnote (quoting the 1993 paper) says 22×; Table 2's own numbers give 230/10 = 23×. Quote the table, mention 22× only as the paper's claim.
2. **Three seL4 IPC numbers, three definitions.** 372 (3) = IPC *call*, i.MX6/1 GHz, 2026; 316 = one-way IPC, Cortex A9/1 GHz, 2013; 224 = one-way, ARMv6/532 MHz, fastpath *not yet verified*. Never put seL4's cycles in the same bar as Mach's µs without saying which operation.
3. **C size drifts by snapshot.** 8,700 (2009) / 9,500 (sewell 2013) / 8,830 (murray 2013). Pick one per slide and date it.
4. **Project pages disagree with each other.** proofs.html says "10,000 lines of verified code"; stats page says 7,500 verified C of 8,700 (+600 asm, 1,200 boot). Use 7,500 and say what is excluded.
5. **200k vs 400k vs 500k** are three different scopes (2009 functional-correctness proof / all 2014 artefacts / 2015 all proof files). The deck's "200k" must be labelled 2009.
6. **144 vs 160.** 144 = C-verification-phase defects; 160 = all C bugs incl. the 16 from testing + student projects / x86 port (ts2026proofstats). "144 bugs found by the proof" is correct; "144 bugs in seL4" is not.
7. **"2–10× faster than any microkernel"** is the project's own claim; no independent benchmark in this pack, and no post-1995 Mach measurement at all (Mach numbers here are 1995, i486). hartig1997 is locator-only — T14 must re-quote its Table 2 before slide 10 uses it.
8. **"Lost provability" is a retrospective.** elphinstone2013l3 is design history by the seL4 authors, not a controlled comparison; and they concede no L4 kernel is "pure" (all ship a scheduler). Say "the authors' account", never "proven".
9. **SMP.** Only an "experimental x86 multicore version … lifts large parts of the functional correctness proof" (klein2014tocs p.2); no full multicore proof. Slide 13 must not imply otherwise.

## Deck payload
**Slide 10 — Mach و نسل دوم L4: دو شکست، دو بها**
- Same 1-byte RPC round trip, same 50 MHz i486: Mach = 230 µs, L3 = 10 µs (23×). liedtke1995ukernel Table 2 — *round trip*, not one-way.
- The cost was in the kernel, not the idea: Liedtke's rule — a concept stays only if removing it breaks required functionality.
- Gen-2 L4 won speed with hand-tuned, machine-specific code ("inherently not portable") and then grew 3.6× (Pistachio 23.0) and 5.9× (Fiasco.OC 37.6) over the 6.4 kLOC original, while seL4 stayed at 10.2.
- That base was not verifiable afterwards → seL4 was rebuilt from scratch. Persian: میکروکرنل · هزینهٔ IPC.

| | Mach | L3 / original L4 | seL4 |
|---|---|---|---|
| CPU, year | i486/50, 1995 meas. | i486/50 1993 · Pentium/160 1997 | Cortex-A9/1.0 GHz, 2026 |
| operation | 1-byte RPC **round trip** | round trip · **one-way** | IPC **call** |
| cost | 230 µs = 11,500 cyc round trip; 5,750 cyc = **115 µs one-way** | 10 µs = 500 cyc round trip; 250 cyc = 5 µs one-way · **121 cyc** one-way | **372 (3) cyc** per call |
| what it shows | the kernel added the cost | design fixed it | no evidence verification forced a slowdown; no same-machine comparison exists |

**Slide 11 — سه تصمیم طراحی seL4**
1. **قابلیت** — capability model: every object and right is an unforgeable capability; nothing is ambient authority.
2. **تخصیص** — no dynamic kernel memory: objects only by retyping user-supplied Untyped memory → kernel state bounded, invariants finite. Drivers and memory managers stay in user space.
3. **designed to be proved** — spec first, event kernel (single kernel stack), no in-kernel page faults, C semantics preserved.

**Slide 12 — زنجیرهٔ اثبات و اعدادش** (figure, left→right; arrow = "refines")
```
MA abstract spec      →  ME executable spec       →  MC C program              →  binary
4,900 Isabelle LOC       5,700 Haskell/13,000 Is.    8,700 C + 600 asm             11,736 instr.
~75 invariants           ~80 invariants              0 inv. (7,500 C verified)     (translation validation,
110,000 proof lines      55,000 proof lines                                        gcc 4.5.1 -O1)
     └──── Thm 1: ME refines MA ────┘ └─ Thm 2: MC refines ME ─┘ ⇒ Thm 3: MC refines MA
```
- 200,000 lines of Isabelle proof (2009, incl. frameworks) for ~10 kLOC of kernel; 80 % of phase-1 effort went into invariants, not the correspondence proof.
- 20 py of proof = 9 tools + 11 kernel-specific; kernel itself 2.2 py. Never add the page's 25 py (different scope).
- 144 defects found by the C-verification phase (+16 earlier, from testing and student projects / the x86 port); 54 further proof-driven changes.
- 372 (±3) cycles per IPC **call**, ARMv7a A9/i.MX6, 1.0 GHz — ادعای پروژه, sel4bench, 2026.
- On top: integrity, intransitive non-interference (8,830 LoC), sound WCET, C→binary validation. Persian: پالایش · ناوردا · اثبات.

**Slide 13 — چه چیزی اثبات نمی‌شود**
- Spec validity: the proof says "implementation matches spec", never "spec is what you want"; and kernel ≠ system, so verified kernel + unverified drivers/FS still fails.
- Below C: compiler, assembly, boot (~1.2 kLOC), and the hardware model (no TLB, no caches, no time).
- Covert/timing channels: excluded because time is absent from the model.
- Configuration: confidentiality assumes interrupts disabled and no partition-crossing resource destruction; SMP only partially lifted.
- "No functional-correctness defect in verified code since 2009" = project-reported status, dated, scoped — never "seL4 has no bugs".
- **میکروکرنل** اثبات‌شده = **اثبات** نسبت به مشخصه، نه اثبات درستی مشخصه.
