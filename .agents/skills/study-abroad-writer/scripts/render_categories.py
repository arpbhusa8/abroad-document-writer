#!/usr/bin/env python3
"""Render and index the nineteen audited document workflows in an Obsidian vault."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import textwrap

from render_workflow import AMBER, BORDER, INK, MUTED, TEAL, arrow, document, footer, header, rect, text

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "references" / "category-workflows.json"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def stages(category):
    country = category["country"]
    country_file = f"countries/{country}.md" if country != "applicable destination" else "countries.md → applicable destination"
    return [
        ("01 · Identify", "Required inputs", category["inputs"], "SKILL.md — identify request, reader and scope", INK),
        ("02 · Verify", "Rules and references", [category["rules"]], f"references/{country_file}\nreferences/documents/{category['document']}.md\nCurrent primary issuer and programme sources", TEAL),
        ("03 · Reconcile", "Evidence + clarification", [category["reconcile"]], "references/evidence.md\nreferences/case-record.md\nAsk for material private gaps; resolve public facts independently.", AMBER),
        ("04 · Compose", "Draft and edit", [category["draft"]], "references/voice.md\nreferences/humanizer.md (eligible English prose)\nMatching document guide", TEAL),
        ("05 · Verify", "Quality and format", [category["check"]], "references/delivery.md\nscripts/check.py where field limits apply\nCheck each material claim against the record.", AMBER),
        ("06 · Deliver", "Final deliverable", [category["output"]], "Native form / required template / scripts/export.py for simple documents\nInspect each output; unresolved items stay provisional.", TEAL),
    ]


def wrap_lines(values, width=39):
    lines=[]
    for value in values:
        lines.extend(textwrap.wrap(value,width=width,break_long_words=False,break_on_hyphens=False))
    return lines


def stage_card(x,y,stage):
    tag,title,body,component,accent=stage
    lines=wrap_lines(body)
    # Include the actual component invocation in the visual; the native map
    # carries the full file paths and conditional detail.
    summary = {
        "01 · Identify":"SKILL.md",
        "02 · Verify":"Country + document guides",
        "03 · Reconcile":"Evidence + case record",
        "04 · Compose":"Voice + Humanizer",
        "05 · Verify":"Delivery + check.py if applicable",
        "06 · Deliver":"Native form / export.py",
    }[tag]
    if len(lines)>9:
        raise ValueError((title,lines))
    result=[rect(x,y,450,320),rect(x+15,y+18,5,284,accent,accent,3),
            text(x+33,y+36,tag.upper(),15,accent,700),
            text(x+33,y+69,title,23,INK,700),
            text(x+33,y+95,summary,16,accent,700)]
    for i,line in enumerate(lines):
        result.append(text(x+33,y+127+i*20,line,17,MUTED))
    return "".join(result)


def diagram(category,number):
    stage_items=stages(category)
    positions=[(60,200),(575,200),(1090,200),(1090,570),(575,570),(60,570)]
    arrows=[arrow("M 510 360 H 575"),arrow("M 1025 360 H 1090"),
            arrow("M 1315 520 V 570"),arrow("M 1090 730 H 1025"),arrow("M 575 730 H 510")]
    return (header(f"{number:02d} / 19",category["name"],"Required inputs · component invocation · verification · recipient-ready output")
            +"".join(arrows)
            +"".join(stage_card(x,y,s) for (x,y),s in zip(positions,stage_items))
            +footer("Verify current issuer requirements. Ask only for material unresolved facts. Continue unaffected work and flag provisional outputs."))


def make_canvas(vault, category, number):
    folder=vault/"Category workflows"
    folder.mkdir(exist_ok=True)
    name=category["name"]
    key=slug(name)
    def id(label):return hashlib.sha256((key+label).encode()).hexdigest()[:16]
    nodes=[dict(id=id("visual"),type="file",file=f"Diagrams/categories/{key}.png",x=0,y=0,width=1600,height=1000),
           dict(id=id("navigation"),type="text",x=0,y=1060,width=1600,height=160,color=TEAL,
                text=f"## {number:02d} / 19 · {name}\n[[Category workflows index|All document workflows]] · [[Start here|Team home]] · [[Input decisions.canvas|Clarification decisions]] · [[Component reference]]\n[HTML rendering](../Diagrams/categories/{key}.html) · [Vector SVG](../Diagrams/categories/{key}.svg) · [PDF](../Diagrams/categories/{key}.pdf)\nThe detailed editable stages are immediately below.")]
    # All six editable workflow stages fit a compact serpentine map.
    positions=[(0,1320),(555,1320),(1110,1320),(1110,1750),(555,1750),(0,1750)]
    for i,((x,y),stage) in enumerate(zip(positions,stages(category))):
        tag,title,body,components,accent=stage
        prose="\n".join("- "+b for b in body)
        nodes.append(dict(id=id(f"stage{i}"),type="text",x=x,y=y,width=490,height=360,color=accent,
                          text=f"## {tag} — {title}\n\n{prose}\n\n**Invoked component(s)**\n"+ "\n".join("- "+c for c in components.splitlines())))
    edges=[]
    for i in range(5):
        fs,ts=("right","left") if i<2 else ("bottom","top") if i==2 else ("left","right")
        edges.append(dict(id=id(f"edge{i}"),fromNode=id(f"stage{i}"),fromSide=fs,toNode=id(f"stage{i+1}"),toSide=ts,toEnd="arrow"))
    ids={n["id"] for n in nodes}
    assert len(ids)==len(nodes) and all(e["fromNode"] in ids and e["toNode"] in ids for e in edges)
    assert (vault/nodes[0]["file"]).is_file()
    (folder/f"{number:02d} {name}.canvas").write_text(json.dumps({"nodes":nodes,"edges":edges},indent=2,ensure_ascii=False))


def render(item,vault,design):
    number,category=item
    folder=vault/"Diagrams"/"categories"
    key=slug(category["name"])
    source=folder/(key+".html")
    source.write_text(document(key,category["name"],diagram(category,number)))
    commands=[("self_check.py",["--offline",str(source)]),
              ("verify_geometry.py",[str(source)]),
              ("export_svg.py",[str(source),str(folder/(key+".svg")),"--system-fonts"]),
              ("export_png.py",[str(source),str(folder/(key+".png")),"2"]),
              ("export_pdf.py",[str(source),str(folder/(key+".pdf"))])]
    for script,params in commands:
        result=subprocess.run([sys.executable,str(design/"scripts"/script),*params],capture_output=True,text=True)
        if result.returncode:
            raise RuntimeError(f"{category['name']} | {script}\n{result.stdout}\n{result.stderr}")
    make_canvas(vault,category,number)
    print(f"Validated {number:02d} {category['name']}",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vault",type=Path)
    parser.add_argument("--design-skill",type=Path,required=True)
    args=parser.parse_args()
    vault=args.vault.resolve()
    cats=json.loads(DATA.read_text())
    assert len(cats)==19 and len({slug(c["name"]) for c in cats})==19
    (vault/"Diagrams"/"categories").mkdir(parents=True,exist_ok=True)
    # Render with limited parallelism to keep browser memory bounded.
    with ThreadPoolExecutor(max_workers=3) as executor:
        for _ in executor.map(lambda item:render(item,vault,args.design_skill),enumerate(cats,1)):
            pass
    index=["# Category workflows","", "[[Start here]] · [[System design.canvas|System design]] · [[Input decisions.canvas|Input decision map]]","", "Choose the document type. Each view contains a rendered overview, editable stages and the exact skill components.","","| Category | Workflow | Final output |","|---|---|---|"]
    for i,c in enumerate(cats,1):
        index.append(f"| {i:02d} {c['name']} | [[Category workflows/{i:02d} {c['name']}.canvas|Open canvas]] | {c['output']} |")
    (vault/"Category workflows index.md").write_text("\n".join(index)+"\n")
    home=vault/"Start here.md"
    s=home.read_text()
    if "[[Category workflows index" not in s:
        s=s.replace("## How to start a case","## Document categories\n\n[[Category workflows index|Open all 19 category workflows]]\n\n## How to start a case")
        home.write_text(s)
    print("All 19 category canvases and index created.")

if __name__=="__main__":
    main()
