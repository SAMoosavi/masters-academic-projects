#let fa(n) = str(n).replace("0", "۰").replace("1", "۱").replace("2", "۲").replace("3", "۳").replace("4", "۴").replace("5", "۵").replace("6", "۶").replace("7", "۷").replace("8", "۸").replace("9", "۹")

#set text(font: ("Vazirmatn", "Noto Sans"), lang: "fa", dir: rtl, size: 10.8pt)
#set align(right)
#set par(justify: false, leading: 0.82em, spacing: 1.05em)
#set page(
  paper: "a4",
  margin: (top: 2.6cm, bottom: 2.3cm, x: 2.3cm),
  numbering: (..n) => fa(n.pos().first()),
  header: context {
    set text(size: 8pt, fill: luma(130))
    align(center)[پاسخ تمرین: تحلیل رسمی امنیت پروتکل پیام‌رسان Signal]
  },
)
#set heading(numbering: (..n) => n.pos().map(fa).join(".") + ".")
#show heading.where(level: 1): set text(size: 16pt, weight: "bold")
#show heading.where(level: 2): set text(size: 12.5pt, weight: "bold")
#show heading.where(level: 3): set text(size: 11pt, weight: "bold")
#show heading: set block(above: 1.3em, below: 0.6em)
#set figure(supplement: [شکل], numbering: n => fa(n), gap: 0.6em)
#show figure.caption: set text(size: 9pt, fill: luma(80))
#show figure.caption: set par(justify: true, leading: 0.5em)
#set table(stroke: 0.5pt + luma(170), inset: (x: 6pt, y: 4.5pt))
#show table: set text(size: 9.4pt)
#show table.cell: set par(leading: 0.55em)

// ---------- جلد ----------
#page(
  margin: 0cm,
  header: none,
  footer: none,
)[
  #set text(fill: rgb("#12324f"))
  #v(4.6cm)
  #pad(x: 2.4cm)[
    #text(size: 10pt, fill: rgb("#5b6b7c"))[درس امنیت شبکهٔ پیشرفته]
    #v(0.5cm)
    #text(size: 26pt, weight: "bold")[پاسخ تمرین خودآموز]
    #v(0.35cm)
    #text(size: 19pt, weight: "bold")[تحلیل رسمی امنیت پروتکل پیام‌رسان Signal]
    #v(1.1cm)
    #line(length: 6.2cm, stroke: 0.8pt + rgb("#12324f"))
    #v(0.9cm)
    #text(size: 10.5pt, fill: luma(60))[
      بر پایهٔ مقالهٔ «A Formal Security Analysis of the Signal Messaging Protocol»\
      و اسلایدهای «Signal/WhatsApp Secure Messaging»
    ]
  ]
  #v(1fr)
  #pad(x: 2.4cm, bottom: 2.2cm)[
    #text(size: 9.5pt, fill: luma(90))[ده پرسش، ده پاسخ]
    #h(1fr)
    #text(size: 9.5pt, fill: luma(90))[آذر ۱۴۰۵]
  ]
]

// ---------- پیشگفتار ----------
#heading(level: 1, numbering: none)[پیشگفتار]

این سند پاسخ ده پرسش تمرین خودآموز درس امنیت شبکهٔ پیشرفته است. پرسش‌ها بر پایهٔ مقالهٔ کوهن-گوردون، کریمرز، داولینگ، گارت و اشتِبِیلا با عنوان «A Formal Security Analysis of the Signal Messaging Protocol» (نسخهٔ گسترده، ژوئیهٔ ۲۰۱۹) و اسلایدهای «Signal/WhatsApp Secure Messaging» تنظیم شده‌اند. هر پاسخ با ارجاع به بخش، تعریف، قضیه، شکل یا جدول مشخصی از مقاله نوشته شده است تا ادعاها قابل پیگیری باشند.

سه نکته دربارهٔ روش پاسخ‌دهی: نخست، جایگاه هر ادعا (مقاله یا اسلاید) در متن ذکر شده است. دوم، آنجا که پرسش از «مدل» می‌پرسد، میان مدل تهدید (قدرت دشمن) و مدل امنیت (تعریف برد و مزیت) تفکیک شده است؛ این دو در مقاله به‌هم تنیده‌اند اما یکی نیستند. سوم، محدودیت‌های تحلیل — از جمله مدل اوراکل تصادفی، فرض GDH، و ویژگی‌هایی که اصلاً مدل نشده‌اند — در پاسخ‌ها پنهان نشده‌اند.

#outline(title: [فهرست], depth: 1)

#pagebreak()

// ---------- پرسش‌ها ----------
#heading(level: 1)[تولید کلید رمزنگاری پیام و نقش $r k$، $c k$ و $m k$]
#include "answers/q01.typ"

#pagebreak()
#heading(level: 1)[مدل تهدید]
#include "answers/q02.typ"

#pagebreak()
#heading(level: 1)[بررسی پنج خصوصیت امنیتی در مدل مقاله]
#include "answers/q03.typ"

#pagebreak()
#heading(level: 1)[مفروضات مقاله]
#include "answers/q04.typ"

#pagebreak()
#heading(level: 1)[مدل‌سازی امنیتی: از چندتایی الگوریتم‌ها تا آزمایش دشمن]
#include "answers/q05.typ"

#pagebreak()
#heading(level: 1)[مفهوم اوراکل و نمونه‌های آن]
#include "answers/q06.typ"

#pagebreak()
#heading(level: 1)[جدول نمادها و متغیرهای مدل و تعریف‌ها]
#include "answers/q07.typ"

#pagebreak()
#heading(level: 1)[ساختار اثبات قضیه ۱]
#include "answers/q08.typ"

#pagebreak()
#heading(level: 1)[تعریف رسمی هدف امنیتی در بخش B.2]
#include "answers/q09.typ"

#pagebreak()
#heading(level: 1)[ساختار بازی‌بنیان اثبات: $A d v_i$ و بازی‌های ۰ تا ۳]
#include "answers/q10.typ"
