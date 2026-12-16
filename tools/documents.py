"""Build Word documents once for review and clean export."""

from .routes import FIELDS
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor


def paper(title):
    doc = Document()
    doc.core_properties.title = title
    doc.core_properties.author = ""
    doc.core_properties.comments = ""
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.left_margin = sec.right_margin = Mm(23)
    sec.top_margin = sec.bottom_margin = Mm(22)
    normal = doc.styles["Normal"]
    normal.font.name = "Cambria"
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.13
    normal.paragraph_format.widow_control = True
    for style, size, col in [("Title", 20, "18364B"), ("Heading 1", 12, "116762")]:
        h = doc.styles[style]
        h.font.name = "Calibri"
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.color.rgb = RGBColor.from_string(col)
        h.paragraph_format.keep_with_next = True
        h.paragraph_format.space_before = Pt(8)
        h.paragraph_format.space_after = Pt(4)
    foot = sec.footer.paragraphs[0]
    foot.alignment = 2
    foot.style = doc.styles["Footer"]
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    foot._p.append(field)
    doc.add_heading(title, 0)
    return doc


def link(p, url):
    target = OxmlElement("w:hyperlink")
    target.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    r = p.add_run(url)
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor.from_string("165A89")
    r.underline = True
    target.append(r._r)
    p._p.append(target)


def export(c, folder, out, status, ready=None):
    # Save the clean copy before attaching the review banner. Demo copies stay marked.
    clean = ready if folder.name != "DEMO" else None

    def save(doc, name):
        if clean is not None:
            doc.save(clean / name)
        if status:
            run = doc.sections[0].header.paragraphs[0].add_run(status)
            run.bold = True
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor.from_string("A24117")
        doc.save(out / name)
        if ready is not None and clean is None:
            doc.save(ready / name)

    plain = out if not status else clean
    refs = {}
    for i, d in enumerate(c["documents"], 1):
        doc = paper(d["title"])
        text = []
        for j, p in enumerate(d["parts"], 1):
            if p["heading"]:
                doc.add_heading(p["heading"], 1)
            for para in p["answer"].strip().splitlines():
                if para.strip():
                    doc.add_paragraph(para.strip())
            text.append(p["answer"].strip())
            for sid in p["sources"]:
                s = c["sources"][sid]
                if s["type"] != "public":
                    continue
                canonical = s["where"].strip().rstrip("/")
                entry = refs.setdefault(canonical, {"source": s, "claims": {}})
                use = f"{d['title']} · {p['heading'] or 'paragraph ' + str(j)}"
                uses = entry["claims"].setdefault(s["fact"], [])
                if use not in uses:
                    uses.append(use)
        stem = str(i) + "-" + d["kind"]
        save(doc, stem + ".docx")
        if plain is not None and d["kind"] in FIELDS | {"commonapp"}:
            for j, t in enumerate(text, 1):
                (plain / f"{stem}-{j}.txt").write_text(t)
    if refs:
        doc = paper("Supporting links")
        for n, entry in enumerate(refs.values(), 1):
            s = entry["source"]
            doc.add_heading(f"Source {n}    /    Checked {s['date']}", 1)
            for fact, uses in entry["claims"].items():
                doc.add_paragraph(fact).paragraph_format.keep_with_next = True
                for use in uses:
                    r = doc.add_paragraph().add_run(use)
                    r.font.size = Pt(10)
                    r.font.color.rgb = RGBColor.from_string("455962")
            source_link = doc.add_paragraph()
            link(source_link, s["where"])
            if s.get("image"):
                source_link.paragraph_format.keep_with_next = True
                shape = doc.add_picture(
                    str(folder / "public" / s["image"]), width=Mm(150)
                )
                if shape.height > Mm(180):
                    shape.width = int(shape.width * Mm(180) / shape.height)
                    shape.height = Mm(180)
        save(doc, "Supporting links.docx")
