#!/usr/bin/env python3
"""Build the publication-grade Typst source and PDF from book.md via Pandoc AST.

Requirements: pandoc (>= 3.1) and typst (>= 0.13) on PATH.
Usage: python3 tools/build_pdf.py
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent
SRC_MD = REPO_ROOT / "book.md"
TYP_DIR = REPO_ROOT / "typst"
PDF_OUT = REPO_ROOT / "pdf" / "controllable-complexity.pdf"

PANDOC_CANDIDATES = ["pandoc", "/Users/zhuyongjie/.zcode/preinstalled-tools/production/bin/pandoc"]


def find_tool(name: str, candidates: list[str]) -> str:
    for cand in candidates:
        try:
            subprocess.run([cand, "--version"], check=True, capture_output=True)
            return cand
        except (OSError, subprocess.CalledProcessError):
            continue
    raise SystemExit(f"{name} not found")


def inline_plain(nodes) -> str:
    out = []
    for n in nodes:
        t = n["t"]
        if t == "Str":
            out.append(n["c"])
        elif t in ("Space", "SoftBreak", "LineBreak"):
            out.append(" ")
        elif t in ("Strong", "Emph", "Underline", "Strikeout"):
            out.append(inline_plain(n["c"]))
        elif t == "Code":
            out.append(n["c"][1])
        elif t == "Link":
            out.append(inline_plain(n["c"][1]))
        elif t == "Image":
            out.append(inline_plain(n["c"][1]))
    return "".join(out)


def clean_id(text: str) -> str:
    s = re.sub(r"\s+", "-", text.strip())
    s = re.sub(r"[^\w\u4e00-\u9fff-]", "", s)
    return s


def blockquote_kind(qblocks) -> str:
    first = ""
    if qblocks and qblocks[0]["type"] == "para":
        first = qblocks[0]["text"]
    if first.startswith("【行业样本 S") or first.startswith("行业样本"):
        return "sample"
    return "bridge"


def parse_blocks(blocks, out):
    i = 0
    while i < len(blocks):
        b = blocks[i]
        t = b["t"]
        c = b.get("c")
        if t == "Header":
            level, _, inlines = c
            text = inline_plain(inlines)
            out.append({"type": "header", "level": level, "text": text, "id": clean_id(text)})
        elif t == "Para":
            if len(c) == 1 and c[0]["t"] == "Image":
                img = c[0]["c"]
                out.append({"type": "figure", "src": img[2][0], "alt": inline_plain(img[1])})
                i += 1
                continue
            text = inline_plain(c)
            is_caption = text.startswith("表 ") and all(
                getattr(x, "get", lambda *_: None)("t") == "Strong" for x in c
            )
            if is_caption and i + 1 < len(blocks) and blocks[i + 1]["t"] == "Table":
                out.append({"type": "caption", "text": text, "raw_inlines": c})
            elif text in ("本机实际输出", "**本机实际输出**"):
                out.append({"type": "output_label", "text": "本机实际输出"})
            else:
                out.append({"type": "para", "text": text, "raw_inlines": c})
        elif t == "Plain":
            out.append({"type": "para", "text": inline_plain(c), "raw_inlines": c})
        elif t == "BulletList":
            items = []
            for item in c:
                sub = []
                parse_blocks(item, sub)
                items.append(sub)
            out.append({"type": "list", "ordered": False, "items": items})
        elif t == "OrderedList":
            items = []
            for item in c[1]:
                sub = []
                parse_blocks(item, sub)
                items.append(sub)
            out.append({"type": "list", "ordered": True, "items": items})
        elif t == "BlockQuote":
            sub = []
            parse_blocks(c, sub)
            out.append({"type": "quote", "kind": blockquote_kind(sub), "blocks": sub})
        elif t == "CodeBlock":
            lang = c[0][1][0] if c[0][1] else ""
            out.append({"type": "code", "lang": lang or "text", "code": c[1]})
        elif t == "Table":
            colspecs = c[2]
            ncol = len(colspecs)
            head_rows = c[3][1]
            headers = []
            if head_rows:
                for cell in head_rows[0][1]:
                    csub = []
                    parse_blocks(cell[4], csub)
                    headers.append(csub)
            rows = []
            for body in c[4]:
                for row in body[3]:
                    r = []
                    for cell in row[1]:
                        csub = []
                        parse_blocks(cell[4], csub)
                        r.append(csub)
                    rows.append(r)
            out.append({"type": "table", "ncol": ncol, "headers": headers, "rows": rows})
        elif t == "HorizontalRule":
            out.append({"type": "hr"})
        i += 1


def parse_ast_blocks(blocks):
    out = []
    parse_blocks(blocks, out)
    return out


PART_RE = re.compile(r"^第([一二三四五])部[\s　]*(.*)$")
CH_RE = re.compile(r"^第\s*(\d+)\s*章[\s　]+(.*)$")
APP_RE = re.compile(r"^附录\s*([A-D])[\s　]+(.*)$")


def slice_parsed_pages(parsed):
    slices = []
    part_group = None
    started = False
    front_aliases = {"关于本书：复杂度治理的四个 Level": "about", "前言": "preface"}
    p_cur = None
    for b in parsed:
        if b["type"] == "hr":
            continue
        if not started:
            if b["type"] == "header" and b["level"] == 2 and b["text"] == "关于本书：复杂度治理的四个 Level":
                started = True
            else:
                continue
        if b["type"] == "header" and b["level"] == 1:
            h = b["text"]
            m = PART_RE.match(h)
            if m:
                part_id = {"一": "part1", "二": "part2", "三": "part3", "四": "part4", "五": "part5"}[m.group(1)]
                part_group = {"kind": "part", "partId": part_id, "title": h, "subtitle": ""}
                slices.append(part_group)
                p_cur = None
                continue
            part_group = None
            if h.startswith("结语"):
                slug = "epilogue"
            elif h.startswith("致谢"):
                slug = "acknowledgement"
            else:
                mapp = APP_RE.match(h)
                slug = f"appendix-{mapp.group(1).lower()}" if mapp else "appendix-x"
            slices.append({"kind": "back", "slug": slug, "title": h, "blocks": [], "partId": "back"})
            p_cur = slices[-1]
            continue
        if b["type"] == "header" and b["level"] == 2:
            h = b["text"]
            if h == "目录":
                p_cur = None
                continue
            if h in front_aliases:
                slices.append({"kind": "front", "slug": front_aliases[h], "title": h, "blocks": [], "partId": "front"})
                p_cur = slices[-1]
                continue
            mc = CH_RE.match(h)
            if mc:
                chap_no = int(mc.group(1))
                pid = part_group["partId"] if part_group else "main"
                slices.append({"kind": "chapter", "slug": f"ch{chap_no:02d}", "title": h, "blocks": [], "partId": pid})
                p_cur = slices[-1]
                continue
            if p_cur is None:
                slices.append({"kind": "back", "slug": f"sec-{clean_id(h)}", "title": h, "blocks": [], "partId": "back"})
                p_cur = slices[-1]
                continue
        if p_cur is None:
            if b["type"] == "para" and part_group is not None and not part_group.get("subtitle"):
                part_group["subtitle"] = b["text"]
            continue
        p_cur["blocks"].append(b)
    return slices


def escape_typ_markup(s: str) -> str:
    out = []
    for ch in s:
        if ch in "\\[]#$_*@<>":
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def typ_escape_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def typ_str(s: str) -> str:
    return typ_escape_str(s)


def clean_join_typ(nodes) -> str:
    segs = []
    for n in nodes:
        t = n["t"]
        if t == "Str":
            segs.append("[" + escape_typ_markup(n["c"]) + "]")
        elif t in ("Space", "SoftBreak"):
            segs.append("[ ]")
        elif t == "LineBreak":
            segs.append("[\\ ]")
        elif t == "Strong":
            segs.append(f"strong([{clean_join_typ(n['c'])}])")
        elif t == "Emph":
            segs.append(f"emph([{clean_join_typ(n['c'])}])")
        elif t == "Code":
            segs.append(f"raw({typ_escape_str(n['c'][1])})")
        elif t == "Link":
            url = typ_escape_str(n["c"][2][0])
            segs.append(f"link({url})[{clean_join_typ(n['c'][1])}]")
    if not segs:
        return "[]"
    return f"#({' + '.join(segs)})"


def clean_label(hid: str) -> str:
    import hashlib

    ascii_part = re.sub(r"[^a-zA-Z0-9_-]", "", hid)
    digest = hashlib.sha1(hid.encode("utf-8")).hexdigest()[:8]
    return f"lbl-{ascii_part[:32]}-{digest}" if ascii_part else f"lbl-{digest}"


def part_english(pid: str) -> str:
    return {
        "part1": "PART I · PROBLEMS",
        "part2": "PART II · SPECIFICATIONS",
        "part3": "PART III · STRUCTURE",
        "part4": "PART IV · ENGINEERING",
        "part5": "PART V · HUMAN AGENCY",
    }.get(pid, "")


def part_chinese_for_slug(slug: str) -> str:
    m = re.match(r"ch(\d+)", slug)
    if not m:
        return ""
    n = int(m.group(1))
    if n <= 4:
        return "第一部　问题"
    if n <= 8:
        return "第二部　规格"
    if n <= 13:
        return "第三部　结构"
    if n <= 18:
        return "第四部　工程"
    return "第五部　主体"


def typ_blocks_with_inlines(blocks, slug_scope="") -> str:
    parts = []
    for b in blocks:
        t = b["type"]
        if t == "header":
            is_aux = b["text"] in ("本章要点", "延伸阅读")
            parts.append(f"=== {escape_typ_markup(b['text'])}\n")
            if not is_aux and slug_scope:
                sec_key = f"sec-{clean_label(slug_scope + '|' + b['text'])}"
                parts.append(f"#label({typ_str(sec_key)})")
            parts.append("\n\n")
        elif t in ("para", "caption", "output_label"):
            raw = b.get("raw_inlines")
            content = clean_join_typ(raw) if raw is not None else f"[{escape_typ_markup(b.get('text', ''))}]"
            if t == "para":
                parts.append(f"{content}\n\n")
            elif t == "caption":
                parts.append(f"#table-caption[{escape_typ_markup(b['text'])}]\n")
            else:
                parts.append("#output-label[本机实际输出]\n")
        elif t == "list":
            for item in b["items"]:
                marker = "+" if b["ordered"] else "-"
                body = typ_blocks_with_inlines(item, slug_scope).strip()
                parts.append(f"{marker} {body.replace(chr(10) * 2, ' ')}\n")
            parts.append("\n")
        elif t == "quote":
            inner = typ_blocks_with_inlines(b["blocks"], slug_scope).strip()
            box = "sample-box" if b["kind"] == "sample" else "bridge-box"
            parts.append(f"#{box}[\n{inner}\n]\n\n")
        elif t == "code":
            lang = b["lang"] if b["lang"] in ("python", "text") else "text"
            parts.append(f"```{lang}\n{b['code']}\n```\n\n")
        elif t == "figure":
            src = b["src"]
            alt = b["alt"]
            parts.append(f"#book-figure({typ_str('../' + src)}, {typ_str(alt)})\n\n")
        elif t == "table":
            ncol = b["ncol"]
            head_cells = [f"[{typ_blocks_with_inlines(h, slug_scope).strip()}]" for h in b["headers"]]
            row_lines = [
                "    " + ", ".join(f"[{typ_blocks_with_inlines(cell, slug_scope).strip()}]" for cell in row) + ","
                for row in b["rows"]
            ]
            head_str = ("    table.header(" + ", ".join(head_cells) + "),\n") if head_cells else ""
            parts.append(f"#book-table(\n  columns: {ncol},\n{head_str}" + "\n".join(row_lines) + "\n)\n\n")
        elif t == "hr":
            parts.append("\n")
    return "".join(parts)


TYP_FRONT_MATTER = r'''
#page(header: none, footer: none, fill: rgb("#0f172a"))[
  #set text(fill: rgb("#f8fafc"), font: ("PingFang SC",))
  #align(center)[
    #v(1.3cm)
    #rect(width: 54mm, height: 1.2pt, fill: rgb("#38bdf8"), stroke: none)
    #v(1.1cm)
    #text(size: 13pt, tracking: 0.42em, fill: rgb("#93c5fd"))[软 件 工 程 的 方 法 、 机 制 与 品 位]
    #v(1.5cm)
    #text(size: 44pt, weight: "bold", tracking: 0.08em)[可控的复杂性]
    #v(1.1cm)
    #text(size: 14pt, font: ("Songti SC",), fill: rgb("#cbd5e1"))[从需求到架构，从门禁到品位]
    #v(2.2cm)
    #grid(
      columns: (3.2cm, 3.2cm, 3.2cm, 3.2cm),
      align: center,
      text(size: 9.5pt, fill: rgb("#94a3b8"))[L1　生成级],
      text(size: 9.5pt, fill: rgb("#94a3b8"))[L2　判定级],
      text(size: 9.5pt, fill: rgb("#93c5fd"))[L3　体系级],
      text(size: 9.5pt, fill: rgb("#93c5fd"))[L4　标准级],
    )
    #v(2.6cm)
    #text(size: 10.5pt, fill: rgb("#64748b"))[2026 年 12 月 · 第二版]
  ]
]
#page(header: none, footer: none, fill: white)[]

#page(header: none, footer: none)[
  #v(6.8cm)
  #text(font: ("PingFang SC",), size: 22pt, weight: "bold")[可控的复杂性]
  #v(0.35cm)
  #text(font: ("PingFang SC",), size: 12pt, fill: rgb("#334155"))[软件工程的方法、机制与品位]
  #v(2.6cm)
  #line(length: 100%, stroke: 0.5pt + rgb("#cbd5e1"))
  #v(0.45cm)
  #set text(font: ("PingFang SC",), size: 9pt, fill: rgb("#475569"))
  #set par(leading: 1.35em)
  图书题名　可控的复杂性：软件工程的方法、机制与品位 \
  版本版次　2026 年 12 月 · 在线公开版（V2 定稿） \
  篇幅规模　五部二十一章 · 结语与致谢 · 附录四篇（约 8.0 万汉字） \
  发布载体　SuperIot 门户在线书苑（在线阅读与 PDF 同源排版） \
  内容说明　书中样本分两类：S 编号样本来自企业级 IoT 平台的匿名开发记录（见附录 C），\
  公开事故与著作取自公开报告、论文与开源项目。文中不涉界面截图与产品图示。
]
#page(header: none, footer: none, fill: white)[]

'''


def emit_toc_data(slices):
    out = ["#let toc-entries = (\n"]
    for s in slices:
        if s["kind"] == "part":
            out.append(f'  (level: 1, text: {typ_str(s["title"])}, key: {typ_str("toc-" + s["partId"])}),\n')
            continue
        slug = s["slug"]
        lvl = 1 if s["kind"] in ("front", "back") else 2
        out.append(f'  (level: {lvl}, text: {typ_str(s["title"])}, key: {typ_str("toc-" + slug)}),\n')
        for b in s["blocks"]:
            if b["type"] == "header" and b["text"] not in ("本章要点", "延伸阅读"):
                key = f"sec-{clean_label(slug + '|' + b['text'])}"
                out.append(f'  (level: 3, text: {typ_str(b["text"])}, key: {typ_str(key)}),\n')
    out.append(")\n")
    (TYP_DIR / "toc-data.typ").write_text("".join(out), encoding="utf-8")


def emit_typst_from_slices(slices):
    lines = ['#import "template.typ": *\n', "#show: book-doc\n\n", TYP_FRONT_MATTER]
    lines.append('#set page(numbering: "i")\n#counter(page).update(1)\n#toc-page(title: [目　录])\n')
    last_part = None
    first_content = True
    prev_kind = None
    for s in slices:
        if s["kind"] == "part":
            if s["partId"] != last_part:
                sub = s.get("subtitle") or ""
                lines.append(
                    f'\n#part-title-page({typ_str(s["title"])}, {typ_str(sub)}, {typ_str(part_english(s["partId"]))}, {typ_str("toc-" + s["partId"])})\n'
                )
                last_part = s["partId"]
            prev_kind = "part"
            continue
        title = s["title"]
        slug = s["slug"]
        if first_content:
            lines.append('\n#set page(numbering: "1")\n#counter(page).update(1)\n')
            first_content = False
        if prev_kind != "part":
            lines.append("\n#pagebreak(weak: true)\n")
        prev_kind = s["kind"]
        lbl = "toc-" + slug
        if s["kind"] == "chapter":
            m = CH_RE.match(title)
            chap_label = f"第 {m.group(1)} 章" if m else title
            chap_title = m.group(2) if m else title
            lines.append(
                f"#chapter-heading({typ_str(chap_label)}, {typ_str(chap_title)}, {typ_str(part_chinese_for_slug(slug))}, {typ_str(lbl)})\n"
            )
        else:
            running = title.split("：")[0].split("　")[0]
            lines.append(f"#special-heading({typ_str(title)}, {typ_str(lbl)}, {typ_str(running)})\n")
        lines.append(typ_blocks_with_inlines(s["blocks"], slug) + "\n")
    (TYP_DIR / "main.typ").write_text("".join(lines), encoding="utf-8")
    emit_toc_data(slices)


def main():
    pandoc = find_tool("pandoc", PANDOC_CANDIDATES)
    typst = find_tool("typst", ["typst", "/opt/homebrew/bin/typst"])
    ast = json.loads(
        subprocess.run([pandoc, "-f", "gfm", "-t", "json", str(SRC_MD)], check=True, capture_output=True, text=True).stdout
    )
    parsed = parse_ast_blocks(ast["blocks"])
    slices = slice_parsed_pages(parsed)
    emit_typst_from_slices(slices)
    PDF_OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [typst, "compile", "--root", "..", "main.typ", str(PDF_OUT), "--pdf-standard", "1.7"],
        cwd=str(TYP_DIR),
        check=True,
    )
    print(f"Built {TYP_DIR / 'main.typ'} and {PDF_OUT}")


if __name__ == "__main__":
    main()
