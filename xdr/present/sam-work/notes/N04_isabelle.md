# N04 — Isabelle/HOL: small kernel, big trust (LCF), Isar, Sledgehammer
node: T6 · read-on: 2026-11-12 · reader: `pdftotext -layout` (2 open PDFs) · skills: sam-read, sam-search
5 sources = 2 full-text + 3 metadata-only · deck slides 8–9 · all locators = printed page

## Question
What is Isabelle; how does the LCF architecture (abstract `thm`, kernel extends only by rules, tactics outside)
make a huge proof trustworthy; what do Isar and Sledgehammer add; and what does Isabelle **not** solve
(spec validity, proof discovery, maintenance cost)?

## Sources read
| citekey | access | pages used |
|---|---|---|
| paulson1989lcf | **full** (papers/, 37 pp) | p.1 abstract; p.2 (PDF p.3) — rules/tactics/soundness |
| paulson2019lcf | **full** (papers/, 25 pp) | p.2–3 §1–2 (LCF kernel), p.9–10 §5.2–6 (Sledgehammer), p.12 §7 (code gen), p.13 §8 (Isar), p.20 §10 (AFP) |
| wenzel1999isar | **metadata-only** (paywalled; Crossref + Semantic Scholar abstracts both elided) | title/venue only |
| boehme2010sledgehammer | **metadata-only** (paywalled; abstracts elided) | title/venue only — **no number used** |
| nipkow2002isabelle | **metadata-only** (book; no abstract exists) | title/venue only (textbook anchor) |

## Claims
Format: statement | locator | verbatim ≤25w | strength

| # | claim | locator | verbatim (≤25w) | strength |
|---|---|---|---|---|
| C1 | Isabelle is an interactive prover, generic over several calculi | paulson2019lcf p.2 §1 | "Isabelle is a leading interactive theorem prover. It is generic, supporting a number of different formal calculi" | full-text |
| C2 | The name to put on the slide is **Isabelle/HOL**, not "Isabelle" | paulson2019lcf p.2 §1 | "but by far the most important of these is its instantiation to higher-order logic: Isabelle/HOL" | full-text |
| C3 | seL4's kernel proof *is* an Isabelle/HOL application — the deck's slide 8→12 link | paulson2019lcf p.2 §1 | "It is the basis for the seL4 project, under which an entire operating system kernel was verified, proving full functional correctness" | full-text |
| C4 | **The LCF approach**: the calculus's inference rules live in a kernel with the exclusive right to make theorems | paulson2019lcf p.2 §2 | "implementing the inference rules of a logical calculus within a proof kernel that has the exclusive right to create theorems" | full-text |
| C5 | That architecture is credited with the soundness record | paulson2019lcf p.2 §2 | "Such a kernel is indeed found in most modern systems, and is responsible for their good record of soundness." | full-text |
| C6 | **The trust mechanism**: `thm` is an abstract type; the ML type checker is the whole guarantee | paulson2019lcf p.3 §2 | "ML’s type checker was our guarantee that anything of type thm had definitely been created exclusively by the application of inference rules" | full-text |
| C7 | Why scale is affordable: the kernel keeps statements, not proofs | paulson2019lcf p.3 §2 | "type thm doesn’t need to store the proofs of theorems but only their statements" | full-text |
| C8 | Tactics sit **outside** the kernel | paulson2019lcf p.3 §2 | "Remarkably, even tactics lie outside the proof kernel." | full-text |
| C9 | A tactic promises subgoals and returns a validation; the promise is unchecked | paulson2019lcf p.3 §2 | "it returns a function operating on values of type thm, but we have no guarantee that this function will deliver the promised theorem" | full-text |
| C10 | 1989 original: a rule is a function on theorems; only rules build theorems | paulson1989lcf p.2 | "Each inference rule is a function from theorems to theorems. A theorem can be built only by applying rules to existing theorems." | full-text |
| C11 | 1989 already accepted that a tactic may be wrong — soundness rests on `thm`, not on tactics | paulson1989lcf p.2 | "Still, a tactic can be invalid : promising more than it can deliver." ⟨sic: space before colon is in source⟩ | full-text |
| C12 | Genericity's mechanism: Isabelle rules are propositions, not ML functions (this is what differs from LCF/HOL) | paulson1989lcf p.1 abstract | "It represents rules as propositions (not as functions) and builds proofs by combining rules." | full-text |
| C13 | The authors state the trade-off themselves: harder to build, less to trust | paulson2019lcf p.3 §2 | "We see that the LCF architecture makes proof procedures harder to implement, while reducing the amount of code that has to be trusted." | full-text |
| C14 | Isar = structured, human-readable proof language | paulson2019lcf p.13 §8.1 | "the acronym stands for Intelligible semi-automated reasoning" | full-text (+ wenzel1999isar = origin, metadata-only) |
| C15 | The problem Isar answers: a tactic script says nothing at a given point | paulson2019lcf p.13 §8.1 | "somebody looking at a machine proof can have no idea what is being proved at a given point: it is like playing blindfold chess" | full-text |
| C16 | Isar's second goal is maintenance, not beauty | paulson2019lcf p.13 §8.1 | "a good balance of readability versus maintainability, such that small changes to definitions and theorem statements should lead to reasonably small changes to proofs" | full-text |
| C17 | **Sledgehammer's rule** — a **quote-within-quote**: the 2019 authors here quote their own 2006 tool paper [MQP06]. Their own statement in this paper is C18. | "[MQP06, p. 1576], quoted in paulson2019lcf p.9 §5.2" | "The automatic prover should not be trusted; instead, proofs should be translated back into the formalism of the interactive prover." | full-text (secondary quote) |
| C18 | Mechanism: only the axiom list is taken from the ATP, then re-proved by kernel tactics (≤8 axioms, see Numbers) | paulson2019lcf p.10 §5.2 | "extract from their output nothing but the list of axioms—each a known Isabelle theorem—used in the proof" | full-text |
| C19 | Sledgehammer calls Vampire and Z3 — the arrow labels for the figure | paulson2019lcf p.10 §5.2 | "It puts the latest theorem provers, such as Vampire and Z3 [dMB08], at their disposal with a single click" | full-text |
| C20 | **Limit — spec/proof discovery**: a false conjecture is not detected; the user just loses hours | paulson2019lcf p.10 §6 | "given an invalid conjecture they normally fail to detect the invalidity, let alone produce an informative counterexample" | full-text |
| C21 | **Limit — maintenance**: keeping proofs alive is a standing burden; Isar only softens it | paulson2019lcf p.20 §10 | "the self-imposed requirement to maintain all AFP articles in working order puts a burden on the Isabelle developers" | full-text |
| C22 | **Limit — trusted base ≠ zero**: code generation is inside it | paulson2019lcf p.12 §7 | "Isabelle’s code generator is part of the trusted kernel." | full-text |
| C23 | **Limit — it is not a program verifier**; it proves VCs, and code translation is unverified | paulson2019lcf p.2 §1 | "Isabelle is not directly concerned with program verification" · "The translation process itself is currently unverified" | full-text |
| C24 | The three paywalled sources carry **no claims** here: Isar's origin paper, the Sledgehammer evaluation, the textbook | wenzel1999isar · boehme2010sledgehammer · nipkow2002isabelle | titles only: "Isar - A Generic Interpretative Approach to Readable Formal Proof Documents"; "Sledgehammer: Judgement Day"; "Isabelle/HOL: A Proof Assistant for Higher-Order Logic" (subtitle from Springer landing page) | metadata-only |
| C25 | **Deck boundary (OUR INFERENCE)**: the kernel certifies "this `thm` follows from these rules and assumptions" — never "this statement says what you meant" | C4 + C6 + C20; no source states it in these words | — (absence of a validity rule is the argument; no counter-quote exists) | **OUR INFERENCE** |

## Numbers
| value | locator | verbatim | scope caveat |
|---|---|---|---|
| "no more than eight axioms" per Sledgehammer problem | paulson2019lcf p.10 §5.2 | "This list would typically contain no more than eight axioms" | typical, not a guarantee; it is why the replay is cheap — a size of *input to the kernel*, not a speed claim |
| **Sledgehammer success rate: DO NOT USE** | boehme2010sledgehammer is paywalled, abstract elided in Crossref and Semantic Scholar | — (no verbatim obtainable) | a % here would be fabricated; slide 9 states mechanism only |

## Contradictions and gaps
1. **"A small kernel makes a huge proof trustworthy" must be weakened to "smaller trusted base"** — C22 puts the
   code generator *inside* the trusted kernel, C23 calls code translation unverified. Never "nothing needs trusting".
2. **The trust argument covers `thm`, not tactics** (C8/C9/C11): a buggy tactic wastes work or fails; it cannot mint a
   bad theorem, because it must return through the kernel. Slide 8 must not imply Isar/Sledgehammer are verified.
3. **No Sledgehammer number exists for us**: `boehme2010` is paywalled with the abstract elided in Crossref *and*
   Semantic Scholar → mechanism-only. Separately, S2 lists a green-OA copy of `wenzel1999isar` at
   `inria.hal.science/hal-01599172` — not in `papers/`, not fetched, so no quote here; approve the fetch if a
   first-hand Isar sentence is wanted instead of C14's 2019 statement.
4. **"Isabelle does not check your specification" is only half-sourced**: C20 documents the failure mode (false
   conjectures are not caught); no pack source states the principle. Kept as C25, OUR INFERENCE; word it as "the
   kernel checks the proof, not the meaning of the statement".
5. **Don't attribute HOL facts to Paulson 1989** — that paper is Isabelle-86 over a meta-logic M (C10–C12); HOL,
   Isar, Sledgehammer and AFP come from paulson2019lcf. Both open papers are by the system's own authors, so no
   independent audit of the LCF trust claim exists in this pack: gap, state it rather than paper over it.
6. **Pivot from slide 7 (N03)**: SMT answers "unsat", Isabelle returns a `thm` built by rules (C4, C17) — one sentence on slide 9, not a chart.

## Deck payload
**Slide 8 — Isabelle/HOL: هستهٔ کوچک، اعتماد بزرگ** (bullets, RTL)
- Isabelle یک دستیار اثبات تعاملی و عام است (چند منطق)؛ نمونهٔ کاری‌اش Isabelle/HOL است — و اثبات seL4 روی همین است. (C1–C3)
- هستهٔ اثبات: قواعد استنتاج **داخل** هسته‌اند و تنها راه ساختن قضیه‌اند؛ قضیه‌ها نوع انتزاعی `thm` دارند. (C4, C6)
- تاکتیک‌ها **بیرون** هسته‌اند: زیرهدف می‌سازند و یک تابع «تأیید» برمی‌گردانند؛ می‌توانند اشتباه باشند، ولی قضیهٔ غلط نمی‌سازند. (C8, C9, C11)
- اینکه در عمل جواب می‌دهد: هسته اثبات‌ها را ذخیره نمی‌کند، فقط گزاره‌ها را. (C7)
- بهایش: نوشتن رویه‌های اثبات سخت‌تر می‌شود، در عوض کد کمتری باید مورد اعتماد باشد. (C13)
- محدودیت روی همان اسلاید: تولید کد هم بخشی از هستهٔ مورد اعتماد است — پایهٔ اعتماد **کوچک‌تر** می‌شود، نه صفر. (C22)

**Figure — kernel / `thm`, Typst primitives only (`rect` + `line`), 2 outside boxes + 1 closed kernel box:**
```
   ┌── بیرون از هسته ────────────────────────────────────────────┐
   │  تاکتیک‌ها: simp / auto / گام‌های Isar ──► subgoals + validation │
   └────────────────────────────┬────────────────────────────────┘
                                │ فقط مقادیر نوع thm از مرز رد میشوند (C6)
   ╔════════════════════════════▼════════════════════════════════╗
   ║  هستهٔ اثبات — قواعد استنتاج: هر کدام thm → thm؛ thm انتزاعی (C4) ║
   ╚════════════════════════════▲════════════════════════════════╝
                                │ فهرست اصلها: ≤۸ → بازسازی با تاکتیک ساده (C18)
   ┌────────────────────────────┴────────────────────────────────┐
   │  Sledgehammer ──► Z3 / Vampire — «قابل اعتماد نیست» (C17, C19) │
   └─────────────────────────────────────────────────────────────┘
```
Only two arrows cross the kernel boundary (`thm` upward, axiom list downward); box widths are indicative — Typst draws real `rect`s. Caption: «اعتماد از ابزار بزرگ به هستهٔ کوچک منتقل می‌شود.» (C4)

**Slide 9 — Isar و Sledgehammer: پل SMT ↔ Isabelle** (4 bullets + 1-line chain)
- Isar = اثبات ساختیافته و خوانا برای انسان: «Intelligible semi-automated reasoning» = استدلال نیمهخودکارِ فهمپذیر؛ هدفش تغییرات کوچک → اصلاح کوچک. (C14, C16)
- چرا لازم شد: نگاه به اسکریپت تاکتیکی مثل «شطرنج با چشم‌بسته» است — معلوم نیست الان چه چیزی اثبات می‌شود. (C15)
- Sledgehammer: Z3 و Vampire با یک کلیک؛ ولی ATP مورد اعتماد نیست — فقط فهرست اصل‌ها برمی‌گردد و داخل هسته بازسازی می‌شود. (C17–C19)
- حد صریح: قضیهٔ نادرست را پیدا نمی‌کند (ساعت‌ها وقت تلف می‌شود) و نگهداری اثبات‌ها بار دارد. (C20, C21)
- زنجیرهٔ یک‌خطی: **SMT/ATP پیدا می‌کند → فهرست اصل‌ها (≤۸) → تاکتیک ساده داخل هسته → `thm`**.

**What slide 8 must NOT over-claim (binding for T10a/T11)**
1. not "Isabelle is verified" / "nothing needs to be trusted" — C22, C23; say "smaller trusted base".
2. not "tactics are checked" — C8, C9, C11; only `thm` is.
3. not "Isabelle finds the proof for you" — C20; Sledgehammer is a bridge, not an oracle.
4. not "Isabelle checks that your specification is right" — C25 is OUR INFERENCE; word it as kernel-checks-proof-not-meaning.
5. no Sledgehammer percentage anywhere (Numbers guard row).
6. name Isabelle/**HOL** (C2) — the generic framework is not what proved seL4.

**Persian glossary (frozen for slides 8–9):** هستهٔ اثبات = proof kernel · قضیه = theorem · تاکتیک = tactic ·
خودکارسازی = automation · دستیار اثبات = proof assistant · قاعدهٔ استنتاج = inference rule · پایهٔ اعتماد = trusted base

## Self-check
- 25 claims; C1–C23 each carry a printed-page locator + ≤25w verbatim; C24 is metadata-only (labelled); C25 is the only unquoted claim, labelled OUR INFERENCE.
- Every quote re-verified this session against `pdftotext -layout` page text (hyphenation at line breaks removed, nothing else altered); 28 candidate quotes checked, 0 mismatches.
- 0 quotes from paywalled sources; no book page locators; no Sledgehammer success number.
- All Persian terms from the assigned set appear with their English; figure uses only `rect`/`line`.
