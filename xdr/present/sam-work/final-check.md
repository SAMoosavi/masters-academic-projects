# Final check — T11 · deck «از SAT تا seL4» (13 slides)

sam-professor · 2026-11-13 · skill `sam-research` (G5) · audited: `deck.pdf` (13 pp, Typst 0.15.1, md 11:58), `deck.typ` (225 ln), `deck-content.md`, `analysis.md`, `sources.md`, `plan.md`
Method: `pdftotext -layout` + `pdftoppm` renders of pp. 6, 7, 11, 12 (bidi/figure checks need pixels); claims re-extracted from `papers/*.pdf`; `sel4.systems/performance.html` re-fetched 2026-11-13 (page generated 2026-11-12).

**Verdict: FAIL** — 3 blocking (F1–F3), 3 minor (F4–F6). One rework: **T11-r1**.
Process note: `deck.typ`/`deck.pdf` mtime 11:58 = the same build that failed the earlier T11 pass (12:06); **no fix landed**. This is rework cycle 1 with zero delta — a second zero-delta cycle means `blocked` + human escalation.

## G5 checklist

| # | item | result | evidence |
|---|---|---|---|
| 1 | P0 question answered explicitly | **FAIL** | Losses are on p.10: «Mach هزینهٔ کرنل را باخت، نه ایده را» and «اثبات بر همین پایه نشدنی می‌نمود؛ پس seL4 را از صفر نوشتند». The win is never stated: p.11 stops at «پس وضعیت کرنل پیشاپیش کران‌دار است» / «برای اثبات طراحی شد: کرنل رویدادی، یک پشته». No slide or `// notes:` sentence says smallness made the proof tractable — `analysis.md:72` has it and it never reaches the deck. |
| 2 | 4 sampled numbers vs ledger | **PASS 4/4** | 250/121 **cycles**, one-way, i486/50 (1993) & Pentium/160 (1997) (p.10; ledger rows 50, 51) · 372 **±3 cycles per IPC call**, A9/i.MX6 1.0 GHz, project claim (p.12; row 64) · 144 **defects**, C-verification phase (+16), 54 changes (p.12; row 62) · 20 **py proof (9+11)** + 2.2 py kernel (p.12; row 61). Unit + scope on each; no 316/224/353, no speed multiplier, no 10 kLOC. |
| 3 | Slide 13 limitations honest | **FAIL** | present: compiler/asm/boot «(حدود ۱٬۲۰۰ خط)» · «مدل نه TLB دارد، نه کش، نه زمان» · «کانال زمانی هم پوشش داده نمی‌شود» · «کرنل همان سیستم نیست» · «به گزارش پروژه… از ۲۰۰۹ نقصی نداشت» · «اثبات نسبت به مشخصه، نه درستی مشخصه». **SMP missing on the slide** — only note `deck.typ:215`; listener leaves believing the proof covers the kernel, not a uniprocessor configuration. |
| 4 | Our-inference label on slide 7 | **PASS** | footer, rendered (p.7 render, grey 12 pt): «پانویس: استنباط خودمان؛ پولسون ۲۰۱۹ ص. ۸ + نبود این دو واژه در دو مقالهٔ باز SMT». |
| 5 | AI disclosure | **PASS** | p.13 footer: «این ارائه با کمک هوش مصنوعی تهیه شد؛ منابع و سند ادعاها در sam-work/ قابل بررسی است.» |
| 6 | No banned claim | **PASS 0/6** | text layer, after stripping U+200B–F/U+202A–E: «امن است» 0 · «هیچ باگ» 0 · «۱۰ هزار» 0 · «میلیون» 0 · «چند‌هسته‌ای» 0 · «برنده» 0. In `deck.typ` the only «چند‌هسته‌ای» is the *denial* in note 215 (««تأییدشده روی چند‌هسته‌ای» غلط است») — not a claim; keep it as a denial after F3. |
| 7 | 13 titles match; notes present | **PASS 13/13 + 13/13** | all 13 page headers equal the `### اسلاید` headings (differs only where `pdftotext` splits ZWNJ compounds or reorders Latin runs; verified visually on pp. 6, 7, 11, 12) · 13 `// notes:` blocks at `deck.typ:49,73,81,91,102,112,122,132,142,152,180,190,215`. |

## Claims re-verified this session (verbatim, digit-for-digit)

- `elphinstone2013l3.pdf` p.3 T1: `"Original 1993 i486 50 250 5.00"` · `"Original 1997 Pentium 160 121 0.75"` → p.10 prints 2۵۰/۱۲۱ as one-way with CPU + MHz + year.
- `klein2014tocs.pdf` 2:23: `"correctness proof was about 20 py: 9 py went into the formal frameworks and tools, and"` → p.12 «۲۰ نفر-سال اثبات (۹+۱۱)».
- `klein2014tocs.pdf` 2:59: `"the formal verification has uncovered another 144 defects and resulted in 54 further"` → p.12 «۱۴۴ نقص در فاز تأیید C (+۱۶)، ۵۴ تغییر».
- `sel4.systems/performance.html` (re-fetched): Armv7a / 32 / `A9/i.MX6/Sabre` / `1.0 GHz` / IPC **call** `372 (3)`; legend `"IPC call: Time in cycles for invoking a server in a different address space on the same core."` → p.12 exact; the page's `"2 to 10 times"` correctly absent from the deck.

## Findings (fixable as written)

**F1 (blocking) — T11 / slide 11 · P0 conclusion missing.** Problem: three design decisions, but nothing states that smallness is what made the proof tractable — and the proof what makes the size non-negotiable; that is the answer to "why seL4 wins". Evidence: p.11 ends at «رانه‌ها در فضای کاربر می‌مانند؛ شکل: سه ستون تصمیم»; `analysis.md:72` holds the sentence. Fix: one closing bullet, grade **I**, labelled: «پس کوچکی اثبات را ممکن کرد، و اثبات کوچکی را اجباری — حلقه‌ای که نسل دوم L4 نتوانست وارد شود (استنباط ما)».

**F2 (blocking) — pp. 3, 6, 8, 9, 11 · builder instructions printed as slide text; plan-mandated figures absent.** Problem: five bullets end in «شکل: …» (`deck.typ:87,118,138,186`) or «شکل/زنجیره: …» (`:148`) with nothing drawn — renders of p.6 and p.11 show the sentence as a bullet over an empty half-canvas. `deck.typ` draws only the p.1 strip and the p.10/12 tables (0 `#rect`, 0 `#curve`), and the plan's figures on 4 (CDCL loop), 6 (DPLL(T) 2 boxes + 4 arrows), 8 (kernel vs tactics) and 11 (three panels) are missing (`plan.md:22,24,26,29`). Fix: draw those four from Typst primitives (`grid`/`line`/`rect`, no packages); delete the «شکل: …» clauses on 3 and 9 (not P1 cargo) and the p.1 clause (its strip is drawn, the instruction text is not). Recompile: 13 pages, no overflow, 0 «شکل» strings in `deck.typ`.

**F3 (blocking) — slide 13 · SMP limitation off-surface.** Problem: the uniprocessor scope (the commonest seL4 over-claim) is only in the note; `analysis.md:88` forbids the multicore claim. Evidence: `klein2014tocs.pdf` §"focus on uniprocessor support where the degree of interleaving … can be controlled"; no such bullet on p.13. Fix: 7th bullet «اثبات تک‌پردازنده‌ای است؛ نسخهٔ چند‌هسته‌ای بیرون این مقاله است (klein2014tocs §۸)» — room on the page.

**F4 (minor) — slide 13 note misattributes the 1,200 boot lines.** `deck.typ:215` says «۱٬۲۰۰ خط بوت تخمین خود مقاله است»; the figure is from the project stats page (`notes/N05_sel4.md:23,91`), and `klein2009sel4.pdf` p.9 only says `"We currently omit correctness of the boot/initialisation code"` (no 1,200 anywhere in the paper). Fix: «به گزارش آمار پروژه».

**F5 (minor) — slide 10 growth ratio.** «رشد ۳٫۶ و ۵٫۹ برابر (x86) بر اصل ۱۹۹۳» carries no non-comparability caveat; `analysis.md:27` rules «no like-for-like growth claim». Fix: append «(پیکربندی‌ها یکسان نیست)».

**F6 (minor) — no reference surface.** No slide lists sources. Fix: extend the p.13 footer: «منابع: klein2009 · klein2014tocs · elphinstone2013 · liedtke1995 · paulson2019 · moskewicz2001 · آمار/عملکرد پروژه؛ سند کامل در sam-work/sources.md».

G2 self-check of this node: output at the declared path; every finding carries file:page locator; no placeholder/TODO; skills consulted = `sam-research` (G5) + source re-extraction per G3.

---

## T11-r2 — re-check (2026-11-13, 12:32 build) · **PASS** (5 minor, 0 blocking)

- **B1 closed by the amendment door**: `plan.md:22,24,25,26,29` now `text-only` + optional figure, dated line `plan.md:33` «figures 4/6/8/11 and table 7 struck from P1 (text-only deck); slide 1 path band kept»; the built deck is text-only — 0 «شکل» in `deck.typ` and `deck-content.md`, only the p.1 band and the p.10/12 tables drawn.
- **B2 + m1–m5 verified** (`deck.pdf` 12:32 is newer than both sources 12:22/12:23): p.11 win bullet with «(استنباط ما)» = `deck.typ:187` = `deck-content.md:79`/map 134; 1,200 attribution `:216`; sources footer `:219`; multicore row `:225`; 4-of-19 `:106`.
- **G5 1–7**: 1 PASS (win now on p.11, loss p.10) · 2 PASS 4/4 + 4 extra re-extracted digit-for-digit (`fichte` PDF p.7 = printed p.70 «used the CDCL architecture (4 out of 19)»; `klein2009sel4` p.1 «8,700 lines of C code and 600 lines of assembler», p.10 Table 1 «4,900/5,700 13,000/8,700 15,000 0», p.8 «about 1.2 kLOC»; `performance.html` re-fetched, generated 2026-11-12, A9/i.MX6 1.0 GHz IPC call «372 (3)») · 3 PASS (7 limits, multicore present) · 4 PASS (p.7 footer) · 5 PASS · 6 PASS 0/6 (only «چندهستهای» ×1 = the denial bullet) · 7 PASS 13/13 titles + 13/13 notes, 13 pp, no overflow.
- **Minors, fix before the talk (one line each)**: slide 13 «§۸» → «§3.4» (`klein2014tocs` §3.4 «focus on uniprocessor support…»; §8 is Related Work) · map row 115 should point at N02's Numbers row «4 of 19», not C4/C6 · 1,200 boot lines *do* have a paper locator (`klein2009sel4` p.8), so «به گزارش آمار پروژه» under-attributes · sources footer omits fichte/biere/een/wetzler (SAT layer) · `deck-content.md:35` numbers line is not on the deck.
- **Charged to me, not T10**: the §8 locator came from my own r1 F3 fix text and the six-name source list from my r1 F6 text; both were executed verbatim. A r2 FAIL would have escalated `blocked` for my own one-line errors while every sampled claim verifies.
