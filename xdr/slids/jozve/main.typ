// jozve.typ — جزوهٔ جامع درس «سیستم‌های تشخیص نفوذ»
// Typst 0.15 · RTL · Vazirmatn

#import "parts/_helpers.typ": *

#set page(
  paper: "a4",
  margin: (x: 1.9cm, y: 1.8cm),
  numbering: n => fa-num(n),
  footer: context {
    let cur = counter(page).get().first()
    if cur > 1 {
      align(center, text(size: 8.5pt, fill: rgb("#777"))[
        سیستم‌های تشخیص نفوذ — صفحهٔ #fa-num(cur)
      ])
    }
  },
)
#set text(lang: "fa", dir: rtl, font: ("Vazirmatn", "Noto Sans Arabic"), size: 10.2pt)
#set par(justify: true, leading: 0.86em, spacing: 0.72em)
#set heading(numbering: (..nums) => nums.pos().map(fa-num).join("."))
#show math.equation: set text(dir: ltr)
#show raw: set text(dir: ltr, size: 8.4pt)
#show table: set text(size: 8.8pt)
#show table.cell: set align(center + horizon)
#show heading.where(level: 1): set text(size: 16pt)
#show heading.where(level: 2): set text(size: 12.6pt)
#show heading.where(level: 3): set text(size: 10.8pt)
#show heading: set block(above: 1.3em, below: 0.55em)
#set list(indent: 1.0em, spacing: 0.42em)
#set enum(indent: 1.2em, spacing: 0.42em)
#set enum(numbering: n => fa-num(n) + ".")
#set footnote(numbering: n => fa-num(n))
#set figure(gap: 0.5em)
#show figure.caption: set text(size: 8.6pt, fill: rgb("#444"))

// ---------- صفحهٔ عنوان ----------
#align(center)[
  #v(2.2cm)
  #text(size: 22pt, weight: "bold")[جزوهٔ جامع]
  #v(0.25cm)
  #text(size: 17pt)[سیستم‌های تشخیص نفوذ]
  #v(0.3cm)
  #text(size: 11pt, fill: rgb("#444"))[از «چرا تشخیص» تا ناظر مرجع، #L[TCB]، #L[seL4] و #L[CHERI]]
  #v(1.0cm)
  #line(length: 40%, stroke: 0.7pt + rgb("#888"))
  #v(0.8cm)
  #text(size: 10pt)[بر پایهٔ چهار جلسهٔ درس، ۱۹۳ اسلاید و خواندنی‌های اعلام‌شده]
  #v(0.3cm)
  #text(size: 9.4pt, fill: rgb("#666"))[شمارهٔ هر ادعا به اسلاید یا منبع ارجاع داده شده است]
]
#v(1.4cm)
#align(center, block(width: 82%, box-tip[
  *این جزوه چه فرقی با خلاصه‌نویسی معمول دارد؟* هر عدد، سال، نام ابزار و نقل‌قول، شمارهٔ اسلایدی دارد که از آن آمده (#L[S0-07] یعنی جلسهٔ صفر، اسلاید ۷). هر جا از خودم افزوده‌ام، با «افزودهٔ من» علامت خورده. هر جا متن کامل یک مقاله در دسترس نبود، همان‌جا نوشته شده «فقط چکیده».
]))
#pagebreak()

#block(text(size: 9.2pt, {
  show outline.entry: set block(above: 0.28em, below: 0em)
  outline(title: [فهرست مطالب], indent: auto, depth: 2)
}))
#pagebreak()

#include "parts/00-guide.typ"
#include "parts/01-why.typ"
#include "parts/02-intrusion.typ"
#include "parts/03-architecture.typ"
#include "parts/04-refmon.typ"
#include "parts/05-readings.typ"
#include "parts/06-appendix.typ"
#include "parts/07-bank.typ"
