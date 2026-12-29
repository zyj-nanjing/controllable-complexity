// 《可控的复杂性》出版级排版模板
// 开本：B5（176mm × 250mm），图书标准开本之一；镜像内/外侧页边距；奇偶页眉分离；宋体正文 + 黑体标题。

#let song = ("Libertinus Serif", "Songti SC", "STSong")
#let hei = ("Libertinus Serif", "PingFang SC", "Hiragino Sans GB", "Heiti SC")
#let kai = ("Libertinus Serif", "Kaiti SC", "STKaiti")
#let mono = ("Menlo", "DejaVu Sans Mono")

#let accent = rgb("#1d4ed8")
#let ink = rgb("#1e293b")
#let muted = rgb("#64748b")
#let line-soft = rgb("#cbd5e1")

// 运行期当前章/当前部状态，供页眉读取
#let run-part = state("run-part", "")
#let run-title = state("run-title", "")

#let book-doc(body) = {
  set document(
    title: "可控的复杂性：软件工程的方法、机制与品位",
    author: "SuperIot 工程实践",
    description: "从需求到架构，从门禁到品位——企业级复杂系统开发的复杂度治理方法与工程样本。",
    keywords: ("软件工程", "复杂性", "规格", "架构", "门禁", "智能体", "SuperIot"),
  )
  set page(
    width: 176mm,
    height: 250mm,
    margin: (top: 23mm, bottom: 24mm, inside: 22mm, outside: 18mm),
    binding: left,
    fill: white,
    numbering: "1",
    header: context {
      let page-num = counter(page).get().first()
      if page-num > 1 {
        let part-txt = run-part.get()
        let title-txt = run-title.get()
        set text(font: hei, size: 8pt, fill: muted)
        if calc.odd(page-num) {
          align(right)[#title-txt]
        } else {
          align(left)[#part-txt]
        }
        v(-3.2mm)
        line(length: 100%, stroke: 0.4pt + line-soft)
      }
    },
    footer: context {
      let page-num = counter(page).get().first()
      set text(font: hei, size: 9pt, fill: rgb("#334155"))
      if calc.odd(page-num) {
        align(right)[#counter(page).display()]
      } else {
        align(left)[#counter(page).display()]
      }
    },
  )
  set text(font: song, size: 10.5pt, fill: ink, lang: "zh", region: "cn")
  set par(
    leading: 1.32em,
    spacing: 1.15em,
    justify: true,
    linebreaks: "optimized",
    first-line-indent: (amount: 2em, all: true),
  )
  show strong: set text(font: hei, weight: "semibold")
  show emph: set text(font: kai)
  show raw: set text(font: mono, size: 9.2pt)
  show raw.where(block: false): it => box(
    fill: rgb("#f1f5f9"),
    inset: (x: 2.5pt, y: 1pt),
    radius: 2pt,
    baseline: 15%,
    text(font: mono, size: 9pt, fill: rgb("#0f172a"), it.text),
  )

  // 章标题视觉样式（heading level 2 用于书签挂到部下）
  show heading.where(level: 2): it => {
    set par(first-line-indent: 0pt)
    block(width: 100%)[
      #text(font: hei, size: 21pt, weight: "bold", fill: rgb("#0f172a"), it.body)
    ]
  }
  // 章节内小节标题：黑体、不孤行（PDF 大纲 level 3）
  show heading.where(level: 3): it => {
    block(above: 1.9em, below: 1.05em, width: 100%, sticky: true)[
      #set par(first-line-indent: 0pt)
      #set text(font: hei, size: 13pt, weight: "bold", fill: rgb("#0f172a"))
      #it.body
    ]
  }



  show link: it => text(fill: accent, it)
  body
}

#let part-title-page(title, subtitle, en-title, part-lbl) = {
  pagebreak(weak: true, to: "odd")
  run-part.update(title)
  run-title.update("")
  page(header: none, footer: none)[
    #set par(first-line-indent: 0pt)
    #v(0pt)
    #block(height: 0pt)[#hide(heading(level: 1, outlined: true, bookmarked: true, numbering: none)[#title]) #label(part-lbl)]
    #v(4.6cm)
    #align(left)[
      #block(inset: (left: 1.4cm))[
        #text(font: mono, size: 10.5pt, tracking: 0.22em, fill: accent)[#en-title]
        #v(0.9cm)
        #line(length: 28mm, stroke: 2.2pt + accent)
        #v(1.1cm)
        #text(font: hei, size: 28pt, weight: "bold", tracking: 0.06em)[#title]
        #if subtitle != "" [
          #v(0.75cm)
          #text(font: kai, size: 13pt, fill: muted)[#subtitle]
        ]
      ]
    ]
  ]
}

#let chapter-heading(chap-label, chap-title, part-title, lbl) = {
  run-part.update(part-title)
  run-title.update(chap-label + " " + chap-title)
  set par(first-line-indent: 0pt)
  block(above: 1.0cm, below: 1.9em, width: 100%)[ 
    #text(font: mono, size: 11pt, tracking: 0.16em, fill: accent)[#chap-label]
    #v(0.35cm)
    #line(length: 18mm, stroke: 1.8pt + accent)
    #v(0.45cm)
    #let full-chap = chap-label + "　" + chap-title
    #heading(level: 2, outlined: true, bookmarked: true, numbering: none)[#full-chap] #label(lbl)
    #v(0.2cm)
    #line(length: 100%, stroke: 0.5pt + line-soft)
  ]

}

#let str-to-label(s) = label(s)

#let special-heading(title, lbl, running) = {
  run-part.update(running)
  run-title.update(running)
  set par(first-line-indent: 0pt)
  block(above: 1.0cm, below: 1.9em, width: 100%)[ 
    #heading(level: 1, outlined: true, bookmarked: true, numbering: none)[#text(font: hei, size: 21pt, weight: "bold")[#title]] #label(lbl)
    #v(0.25cm)
    #line(length: 100%, stroke: 1.2pt + accent)
  ]

}

#let sample-box(body) = {
  block(
    width: 100%,
    breakable: true,
    fill: rgb("#f0f6ff"),
    stroke: (left: 2.6pt + accent),
    inset: (left: 11pt, right: 11pt, top: 9pt, bottom: 9pt),
    radius: (right: 3pt),
  )[
    #set par(first-line-indent: 0pt, leading: 1.28em, spacing: 0.75em)
    #set text(font: song, size: 9.6pt, fill: rgb("#1e3a8a"))
    #show strong: set text(font: hei, fill: rgb("#1e3a8a"))
    #body
  ]
  v(0.35em)
}

#let bridge-box(body) = {
  block(
    width: 100%,
    breakable: true,
    fill: rgb("#f8fafc"),
    stroke: (left: 2pt + rgb("#94a3b8")),
    inset: (left: 11pt, right: 11pt, top: 8pt, bottom: 8pt),
  )[
    #set par(first-line-indent: 0pt, leading: 1.3em, spacing: 0.6em)
    #set text(font: kai, size: 10pt, fill: rgb("#475569"))
    #body
  ]
  v(0.4em)
}

#let book-figure(path, caption) = {
  block(width: 100%, breakable: false, above: 1.1em, below: 1.0em)[
    #set par(first-line-indent: 0pt)
    #align(center)[
      #image(path, width: 100%, alt: caption)
    ]
  ]
}

#let output-label(body) = {
  block(above: 0.2em, below: 0.25em, sticky: true)[
    #set par(first-line-indent: 0pt)
    #text(font: hei, size: 9pt, weight: "semibold", fill: muted)[▸ #body]
  ]
}

#let table-caption(body) = {
  block(above: 1.1em, below: 0.45em, width: 100%, breakable: false, sticky: true)[
    #set par(first-line-indent: 0pt, justify: false, leading: 1.25em)
    #set text(font: hei, size: 9.2pt, weight: "semibold", fill: rgb("#1e293b"))
    #body
  ]
}

#let book-table(columns: 3, ..cells) = {
  block(width: 100%, breakable: true, above: 0.2em, below: 1.2em)[
    #set par(first-line-indent: 0pt, leading: 1.15em, spacing: 0.35em, justify: false)
    #set text(font: hei, size: 8.4pt, fill: ink)
    #show raw: set text(font: mono, size: 7.8pt)
    #table(
      columns: (1fr,) * columns,
      align: left + top,
      inset: (x: 6pt, y: 6pt),
      stroke: (x, y) => (
        bottom: if y == 0 { 1.2pt + rgb("#1e293b") } else { 0.4pt + line-soft },
        top: if y == 0 { 1.2pt + rgb("#1e293b") } else { none },
      ),
      fill: (x, y) => if y == 0 { rgb("#eff4ff") } else if calc.even(y) { rgb("#f8fafc") } else { white },
      ..cells.pos(),
    )
  ]
}

#import "toc-data.typ": toc-entries

#let find-loc(key) = {
  let matches = query(label(key))
  if matches.len() > 0 { matches.first().location() } else { none }
}

#let toc-page(title: [目录]) = {
  pagebreak(to: "odd")
  run-part.update("目录")
  run-title.update("")
  v(0.4cm)
  text(font: hei, size: 24pt, weight: "bold")[#title]
  v(0.35cm)
  line(length: 100%, stroke: 1.2pt + accent)
  v(0.4cm)

  context {
    for item in toc-entries {
      let loc = find-loc(item.key)
      if loc != none {
        let pg = counter(page).at(loc).first()
        let lvl = item.level
        let txt = item.text
        let dots(n) = box(width: 1fr, height: 10pt, clip: true)[#text(size: 6pt, fill: rgb("#cbd5e1"))[#repeat[.]]]
        if lvl == 1 {
          block(above: 11pt, below: 5pt, width: 100%, breakable: false)[
            #set par(first-line-indent: 0pt, leading: 8pt, spacing: 0pt)
            #link(loc)[
              #grid(
                columns: (auto, 1fr, auto),
                column-gutter: 6pt,
                align: (left + bottom, bottom, right + bottom),
                [#text(font: hei, size: 11pt, weight: "bold", fill: rgb("#0f172a"), txt)],
                dots(80),
                [#text(font: hei, size: 10pt, weight: "bold", fill: accent)[#pg]],
              )
            ]
          ]
        } else if lvl == 2 {
          block(above: 6pt, below: 2.5pt, width: 100%, breakable: false, inset: (left: 1.1em))[ 
            #set par(first-line-indent: 0pt, leading: 8pt, spacing: 0pt)
            #link(loc)[
              #grid(
                columns: (auto, 1fr, auto),
                column-gutter: 5pt,
                align: (left + bottom, bottom, right + bottom),
                [#text(font: hei, size: 9.5pt, weight: "medium", fill: rgb("#1e293b"), txt)],
                dots(80),
                [#text(font: hei, size: 9pt, fill: rgb("#334155"))[#pg]],
              )
            ]
          ]
        } else {
          block(above: 2.6pt, below: 2.6pt, width: 100%, breakable: false, inset: (left: 2.4em))[ 
            #set par(first-line-indent: 0pt, leading: 7.5pt, spacing: 0pt)
            #link(loc)[
              #grid(
                columns: (auto, 1fr, auto),
                column-gutter: 5pt,
                align: (left + bottom, bottom, right + bottom),
                [#text(font: song, size: 8.5pt, fill: rgb("#475569"), txt)],
                box(width: 1fr, height: 9pt, clip: true)[#text(size: 5.5pt, fill: rgb("#dbe2ea"))[#repeat[.]]],
                [#text(font: hei, size: 8.2pt, fill: rgb("#64748b"))[#pg]],
              )
            ]
          ]
        }
      }
    }
  }
}

