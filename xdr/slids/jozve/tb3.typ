#let fa-num(n) = {
  let d = ("۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹")
  str(n).clusters().map(c => d.at(int(c))).join()
}
#let L(b) = text(dir: ltr, lang: "en", b)
#let C(b) = raw(b)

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

// ---------- جعبه‌ها ----------
#let box-tip(body) = block(
  width: 100%, inset: (x: 0.7em, y: 0.5em), radius: 2pt,
  stroke: (left: 2.2pt + rgb("#c9a227")), fill: rgb("#fdf8e6"),
  text(size: 9.6pt, body),
)
#let box-warn(body) = block(
  width: 100%, inset: (x: 0.7em, y: 0.5em), radius: 2pt,
  stroke: (left: 2.2pt + rgb("#b3261e")), fill: rgb("#fbeceb"),
  text(size: 9.6pt, body),
)
#let box-q(body) = block(
  width: 100%, inset: (x: 0.7em, y: 0.5em), radius: 2pt,
  stroke: (left: 2.2pt + rgb("#1a5fb4")), fill: rgb("#eaf1fb"),
  text(size: 9.6pt, body),
)
#let src(body) = block(
  width: 100%, inset: (x: 0.6em, y: 0.35em),
  stroke: (left: 1.6pt + rgb("#999")),
  text(size: 8.8pt, fill: rgb("#444"), body),
)
#let lbl(t) = text(size: 8.6pt, fill: rgb("#555"), weight: "bold")[#t]

#let figurex(path, w, cap) = figure(
  image(path, width: w), caption: cap,
)


- ناظر مرجع: قابل تأیید.
- دوم
