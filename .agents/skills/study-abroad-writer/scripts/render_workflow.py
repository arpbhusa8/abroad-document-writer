#!/usr/bin/env python3
"""Render the documented workflow as three offline HTML/SVG diagrams and Obsidian canvases.

Use the installed Diagram Design package's export and validation scripts. This
is a team-documentation tool, separate from applicant drafting.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import subprocess
import sys
from pathlib import Path

PAPER = "#F4F7F9"
INK = "#17324B"
MUTED = "#52677A"
TEAL = "#16796F"
AMBER = "#AB6419"
BORDER = "#CEDAE2"
WHITE = "#FFFFFF"


def escape(value):
    return html.escape(value, quote=True)


def text(x, y, value, size=20, color=INK, weight=400):
    return (f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')


def rect(x, y, w, h, fill=WHITE, stroke=BORDER, radius=16):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')


def card(x, y, w, h, tag, title, lines, accent=TEAL):
    out = [rect(x, y, w, h), rect(x+16, y+18, 5, h-36, accent, accent, 3),
           text(x+36, y+40, tag.upper(), 15, accent, 700),
           text(x+36, y+77, title, 25, INK, 700)]
    out.extend(text(x+36, y+113+i*29, line, 19, MUTED) for i,line in enumerate(lines))
    return "".join(out)


def arrow(path, color=MUTED):
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2.5" marker-end="url(#arrow)"/>'


def header(num, title, subtitle):
    return (text(60, 49, f"STUDY ABROAD WRITER  /  {num}", 16, TEAL, 700)
            + text(60, 108, title, 44, INK, 700)
            + text(60, 147, subtitle, 21, MUTED)
            + f'<line x1="60" y1="174" x2="1540" y2="174" stroke="{BORDER}" stroke-width="2"/>')


def footer(note):
    return (f'<line x1="60" y1="930" x2="1540" y2="930" stroke="{BORDER}" stroke-width="2"/>'
            + text(60, 966, note, 17, MUTED))


def system():
    arrows = [
        arrow("M 530 325 H 570"),
        arrow("M 295 410 V 460"),
        arrow("M 1030 325 H 1070"),
        arrow("M 1305 410 V 460"),
        arrow("M 800 410 V 460"),
        arrow("M 530 560 H 570"),
        arrow("M 1030 560 H 1070"),
        arrow("M 1305 650 V 785 H 1030"),
    ]
    cards = [
        card(60, 240, 470, 170, "Input", "Team + applicant", ["Actual prompt, offer and records", "Confirmed intentions and corrections"], INK),
        card(570, 240, 460, 170, "Coordinator", "SKILL.md", ["Five tasks · choose route and scope", "One case record per applicant"]),
        card(1070, 240, 470, 170, "Rules", "Country + document guides", ["Load only matching references", "Verify current primary sources"], INK),
        card(60, 460, 470, 190, "Evidence", "Evidence + case record", ["Claims, source locators and conflicts", "Timeline, funding, requirements", "Ask only for material private facts"], INK),
        card(570, 460, 460, 190, "Draft and edit", "Voice + Humanizer", ["Supported prose for each question", "Local editorial and repetition pass", "Preserve factual meaning"]),
        card(1070, 460, 470, 190, "Quality", "Verification + check.py", ["Source coverage and form constraints", "Check placeholders and coherence", "Fix defects or flag uncertainty"], AMBER),
        card(570, 700, 460, 170, "Delivery", "Native form / export.py", ["Required template, DOCX or PDF", "Inspect files and hand off"]),
    ]
    return header("01", "System architecture", "How the applicant record becomes a document the recipient can review.") + "".join(arrows+cards)+footer("Local references guide the assistant. Official sources establish rules. Responsible parties confirm facts and sign.")


def workflow():
    arrows=[arrow("M 510 330 H 570"),arrow("M 1030 330 H 1090"),arrow("M 1315 440 V 500"),arrow("M 1090 610 H 1030"),arrow("M 570 610 H 510")]
    cards=[
      card(60,220,450,220,"01 · Identify","Define the case",["Read all records and prompt","Identify reader, speaker and scope","Done: output is clear"]),
      card(570,220,460,220,"02 · Verify","Establish requirements",["Load relevant references only","Check live issuer rules and forms","Done: questions and limits recorded"]),
      card(1090,220,450,220,"03 · Reconcile","Build the case record",["Link material claims to evidence","Resolve conflicts or flag gaps","Done: source or status per claim"],AMBER),
      card(1090,500,450,220,"Decision","Is more input necessary?",["Public → research independently","Optional → omit if unsupported","Material private → ask once"],AMBER),
      card(570,500,460,220,"04 · Compose","Draft and edit locally",["Write in applicant voice","Apply voice + Humanizer references","Done: answers grounded in facts"]),
      card(60,500,450,220,"05 · Deliver","Verify and release",["Check claims, form limits and files","Fix defects; mark provisional text","Done: clean output and handoff"]),
    ]
    out = header("02", "The five-task workflow", "Each stage has a concrete completion condition; proceed whenever the evidence supports it.")+"".join(arrows+cards)
    out += rect(60,770,1480,110,"#E5F3F0","#B9DCD5",16)+text(85,808,"AUDIT WORKFLOW  •  WHEN REQUESTED",16,TEAL,700)+text(85,845,"Extract facts → draft independently → compare original → revise → record reusable improvements",21,INK,700)
    return out+footer("Pending applicant answers do not block unrelated work. An unresolved material fact prevents a final readiness claim.")


def decisions():
    arrows=[arrow("M 680 350 V 385 H 285 V 430"),arrow("M 800 350 V 430"),arrow("M 920 350 V 385 H 1315 V 430"),arrow("M 285 650 V 700"),arrow("M 800 650 V 700"),arrow("M 1315 650 V 700")]
    cards=[
      card(560,190,480,160,"Decision","What is missing?",["Read supplied information first.","Classify the gap by significance."],AMBER),
      card(60,430,450,220,"Public fact","Research independently",["Course, rule or published claim","Open and inspect primary sources","Record URL, date and passage"]),
      card(575,430,450,220,"Unsupported optional detail","Omit and continue",["Ranking, salary or optional anecdote","Use supported optional details","No clarification needed"]),
      card(1090,430,450,220,"Material private fact","Ask the applicant",["Missing prompt, dates or funds","Group questions once","Confirm intent or record"],AMBER),
      card(60,700,450,175,"Outcome","Reconcile and proceed",["Update evidence record","If unavailable, flag limitation"]),
      card(575,700,450,175,"Outcome","Draft supported content",["Continue without extra input","Preserve recipient requirements"]),
      card(1090,700,450,175,"Outcome","While awaiting answer",["Finish unaffected sections","Affected output is provisional"],AMBER),
    ]
    return header("03","When to ask for input","The decision depends on whether the missing information affects the recipient’s assessment.")+"".join(arrows+cards)+footer("Examples requiring human confirmation: private portal wording, refusal notice, unsupported personal motivation, contradictory financial records.")


def document(slug, title, body):
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><style>body{{margin:0;background:{PAPER};font-family:Arial,sans-serif}}main{{max-width:1600px;margin:auto}}svg{{width:100%;height:auto;display:block}}@media print{{main{{max-width:none}}}}</style></head>
<body><main><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" role="img" aria-labelledby="{slug}-title {slug}-desc"><title id="{slug}-title">{escape(title)}</title><desc id="{slug}-desc">Study Abroad Writer team workflow diagram with evidence and delivery decisions.</desc><defs><marker id="arrow" markerWidth="8" markerHeight="7" refX="7" refY="3.5" orient="auto"><polygon points="0 0,8 3.5,0 7" fill="{MUTED}"/></marker></defs><rect width="1600" height="1000" fill="{PAPER}"/>{body}</svg></main></body></html>'''


def make_canvas(vault, name, slug, note, related):
    path=vault/(name+".canvas")
    existing=json.loads(path.read_text()) if path.exists() else {"nodes":[],"edges":[]}
    # Keep the original editable graph as a separate linked canvas, avoiding an
    # enormous zoom-to-fit bounding box alongside the presentation.
    editable=vault/(name+" - editable.canvas")
    if not editable.exists() and existing["nodes"]:
        editable.write_text(json.dumps(existing,indent=2,ensure_ascii=False))
    def id(key):return hashlib.sha256((slug+key).encode()).hexdigest()[:16]
    nodes=[
      dict(id=id("visual"),type="file",file=f"Diagrams/{slug}.png",x=0,y=0,width=1600,height=1000),
      dict(id=id("guide"),type="text",x=0,y=1080,width=780,height=200,color="#16796F",
           text=f"## Explore the workflow\n[[{note}|Open detailed team guide]] · [[{name} - editable.canvas|Edit the underlying node map]]\n\n[HTML rendering](Diagrams/{slug}.html) · [Vector SVG](Diagrams/{slug}.svg) · [PDF](Diagrams/{slug}.pdf)"),
      dict(id=id("related"),type="text",x=820,y=1080,width=780,height=200,color="#52677A",
           text="## Related views\n"+" · ".join(f"[[{r}.canvas|{r}]]" for r in related)+"\n\n[[Start here|Return to the team home page]]"),
    ]
    assert len({n["id"] for n in nodes}) == len(nodes)
    assert (vault/nodes[0]["file"]).is_file()
    path.write_text(json.dumps({"nodes":nodes,"edges":[]},indent=2,ensure_ascii=False))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("vault",type=Path)
    p.add_argument("--design-skill",type=Path,required=True,help="Installed Diagram Design skill directory")
    args=p.parse_args()
    vault=args.vault.resolve()
    folder=vault/"Diagrams";folder.mkdir(parents=True,exist_ok=True)
    specs=[
        ("System design","system-design","System architecture",system,"Component reference",["Workflow canvas","Input decisions"]),
        ("Workflow canvas","workflow","The five-task workflow",workflow,"Workflow and input decisions",["System design","Input decisions"]),
        ("Input decisions","input-decisions","When to ask for input",decisions,"Input checklist",["Workflow canvas","System design"]),
    ]
    for name,slug,title,draw,note,related in specs:
        source=folder/(slug+".html")
        source.write_text(document(slug,title,draw()))
        for script,params in [
            ("self_check.py",["--offline",str(source)]),
            ("verify_geometry.py",[str(source)]),
            ("export_svg.py",[str(source),str(folder/(slug+".svg")),"--system-fonts"]),
            ("export_png.py",[str(source),str(folder/(slug+".png")),"2"]),
            ("export_pdf.py",[str(source),str(folder/(slug+".pdf"))]),
        ]:
            subprocess.run([sys.executable,str(args.design_skill/"scripts"/script),*params],check=True)
        make_canvas(vault,name,slug,note,related)
    print("Three rendered presentation canvases and editable node maps delivered.")


if __name__=="__main__":
    main()
