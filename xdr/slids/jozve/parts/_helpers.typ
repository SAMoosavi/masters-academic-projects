#let fa-num(n) = {
  let d = ("۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹")
  str(n).clusters().map(c => d.at(int(c))).join()
}
#let L(b) = text(dir: ltr, lang: "en", b)
#let C(b) = raw(b)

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
