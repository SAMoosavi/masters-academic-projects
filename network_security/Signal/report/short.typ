#let fa(n) = str(n).replace("0", "۰").replace("1", "۱").replace("2", "۲").replace("3", "۳").replace("4", "۴").replace("5", "۵").replace("6", "۶").replace("7", "۷").replace("8", "۸").replace("9", "۹")

#set text(font: ("Vazirmatn", "Noto Sans"), lang: "fa", dir: rtl, size: 10.5pt)
#set align(right)
#set par(justify: false, leading: 0.78em, spacing: 0.95em)
#set page(
  paper: "a4",
  margin: (top: 2.1cm, bottom: 1.9cm, x: 2cm),
  numbering: (..n) => fa(n.pos().first()),
  header: context {
    set text(size: 8pt, fill: luma(130))
    align(center)[پاسخ‌های کوتاه — تحلیل رسمی امنیت پروتکل پیام‌رسان Signal]
  },
)
#show heading.where(level: 1): set text(size: 14pt, weight: "bold")
#show heading.where(level: 2): set text(size: 11.5pt, weight: "bold")
#show heading.where(level: 3): set text(size: 10.5pt, weight: "bold")
#show heading: set block(above: 1.1em, below: 0.45em)
#set table(stroke: 0.5pt + luma(170), inset: (x: 5pt, y: 3.5pt))
#show table: set text(size: 9.2pt)
#show table.cell: set par(leading: 0.5em)

#heading(level: 1, numbering: none)[پاسخ‌های کوتاه]

این برگه خلاصهٔ امتحانی ده پرسش است: هر پاسخ یک جملهٔ خلاصه، چند نکتهٔ کلیدی و یک «نکتهٔ امتحان» دارد. برای جزئیات و ارجاع دقیق به بخش‌ها، نسخهٔ کامل (`Signal-Answers-FA.pdf`) موجود است.

#include "answers/short.typ"
