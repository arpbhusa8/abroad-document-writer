# /// script
# requires-python = ">=3.10"
# dependencies = ["python-docx==1.2.0", "typst==0.15.2"]
# ///
"""Typeset a plain SOP or letter locally. Use one paragraph per line."""
import argparse
import json
import re
from io import BytesIO
from pathlib import Path

import typst
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Mm, Pt, RGBColor

from check import issues, read_text


def parse(text):
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        for marker, kind in [("# ", "title"), ("## ", "heading"), ("> ", "left")]:
            if line.startswith(marker):
                yield kind, line[len(marker):].strip()
                break
        else:
            yield "body", line


def inline_parts(content):
    position = 0
    for match in re.finditer(r"\[([^\]\n]+)\]\((https?://[^\s()]+)\)", content):
        if match.start() > position:
            yield {"text": content[position:match.start()], "url": None}
        yield {"text": match[1], "url": match[2]}
        position = match.end()
    if position < len(content):
        yield {"text": content[position:], "url": None}


def word(blocks):
    doc = Document()
    doc.core_properties.author = ""
    doc.core_properties.comments = ""
    page = doc.sections[0]
    page.page_width, page.page_height = Mm(210), Mm(297)
    page.left_margin = page.right_margin = page.top_margin = page.bottom_margin = Mm(25)
    for i, (kind, content) in enumerate(blocks):
        p = doc.add_paragraph()
        p.alignment = {"title": WD_ALIGN_PARAGRAPH.CENTER,
                       "body": WD_ALIGN_PARAGRAPH.JUSTIFY}.get(kind, WD_ALIGN_PARAGRAPH.LEFT)
        fmt = p.paragraph_format
        fmt.line_spacing = 1.15
        fmt.space_after = Pt(0 if kind == "left" and i + 1 < len(blocks)
                             and blocks[i+1][0] == "left" else 8)
        fmt.widow_control = True
        fmt.keep_with_next = kind in ("title", "heading", "left") and i + 1 < len(blocks)
        for part in inline_parts(content):
            run = p.add_run(part["text"])
            run.bold = kind in ("title", "heading")
            run.font.name = "Times New Roman"
            run.font.size = Pt(14 if kind == "title" else 12)
            if part["url"]:
                run.font.color.rgb = RGBColor.from_string("0563C1")
                run.underline = True
                link = OxmlElement("w:hyperlink")
                link.set(qn("r:id"), p.part.relate_to(part["url"], RT.HYPERLINK, is_external=True))
                link.append(run._r)
                p._p.append(link)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()


def pdf(blocks):
    # Pass the content as data. No applicant text is evaluated as markup.
    template = b'''
#set page(paper: "a4", margin: 25mm)
#set text(font: ("Times New Roman", "Liberation Serif", "Libertinus Serif"), size: 12pt, lang: "en")
#set par(leading: 0.65em, justify: true)
#let lines = json(bytes(sys.inputs.at("lines")))
#let inline(parts) = {
  for part in parts {
    if part.url == none {
      text(part.text)
    } else {
      link(part.url, underline(text(fill: rgb("#0563C1"), part.text)))
    }
  }
}
#for (i, item) in lines.enumerate() {
  let (kind, parts) = item
  let value = inline(parts)
  let tight = kind == "left" and i+1 < lines.len() and lines.at(i+1).first() == "left"
  block(spacing: 0pt, sticky: kind != "body", width: 100%)[
    #if kind == "title" {
      align(center, text(size: 14pt, weight: "bold", value))
    } else if kind == "heading" {
      align(left, strong(value))
    } else if kind == "left" {
      align(left, value)
    } else {
      text(value)
    }
  ]
  v(if tight { 4pt } else { 10pt }, weak: true)
}
'''
    return typst.compile(template, sys_inputs={"lines": json.dumps([(kind, list(inline_parts(content))) for kind, content in blocks])})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    writers = {".docx": word, ".pdf": pdf}
    writer = writers.get(args.output.suffix.lower())
    if not writer:
        parser.error("Use .docx or .pdf")
    blocks = list(parse(read_text(args.source)))
    errors = list(issues("\n".join("".join(part["text"] for part in inline_parts(content)) for _, content in blocks)))
    if errors:
        parser.error(", ".join(errors))
    if args.output.exists():
        parser.error("Output exists. Choose a new filename.")
    data = writer(blocks)
    with args.output.open("xb") as output:
        output.write(data)


if __name__ == "__main__":
    main()
