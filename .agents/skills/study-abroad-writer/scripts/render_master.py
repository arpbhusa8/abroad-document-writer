#!/usr/bin/env python3
"""Render the master routing poster and connected, editable Obsidian canvas."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from render_workflow import PAPER, INK, MUTED, TEAL, AMBER, BORDER, WHITE, escape, text, rect, arrow

ROOT=Path(__file__).resolve().parents[1]
CATEGORIES=json.loads((ROOT/"references/category-workflows.json").read_text())
GROUPS=[
    ("AUSTRALIA", "Select the Australian document and speaker", "#16796F", [
      (1,"Student GS","Current primary student GS form"),
      (10,"Course-change GS","Transfer / further onshore study"),
      (8,"Dependent SOP","Family statement requested"),
      (9,"Dependent GS","Actual student or spouse GS field"),
      (11,"Research proposal","Australian research-degree proposal"),
    ]),
    ("COUNTRY-SPECIFIC STUDY DOCUMENTS","Match the destination and actual recipient", "#426681",[
      (2,"New Zealand SOP","INZ study plan / SOP"),
      (3,"UK SOP","Admission / applicable study statement"),
      (12,"UK research proposal","Research outline or proposal"),
      (4,"USA SOP","Academic admission statement"),
      (5,"Canada SOP","Study plan / letter of explanation"),
      (6,"Germany SOP","University motivation / visa statement"),
      (7,"South Korea SOP","School study plan / long SOP"),
      (19,"Japan SOP","School / COE reason for study"),
    ]),
    ("CROSS-COUNTRY DOCUMENT TYPES","Use when separately required or requested", "#AB6419",[
      (13,"Visa cover letter","Mission-specific cover letter"),
      (14,"Supporting evidence","Claim-to-exhibit / source index"),
      (15,"Relationship statement","Partner narrative or album"),
      (16,"Refusal explanation","Decision grounds and evidence"),
      (17,"Financial sponsorship","Sponsor undertaking or narrative"),
      (18,"Scholarship motivation","Award-specific criteria and essay"),
    ]),
]
# Each lane is a country or document-type group. Country labels remain on
# individual leaves for the multi-country lane.
WIDTH,HEIGHT=2400,1580
LANES=[(60,690),(810,780),(1650,690)]
START_Y=520
ROW_H=104
GAP=13


def draw_poster():
    fragments=[
        rect(0,0,WIDTH,HEIGHT,PAPER,PAPER,0),
        text(60,54,"STUDY ABROAD WRITER  /  MASTER ROUTING MAP",19,TEAL,700),
        text(60,118,"Choose the workflow from the actual request",52,INK,700),
        text(60,164,"Identify the audience and document type, then match the destination, stage and speaker.",26,MUTED),
    ]
    # Ordered top-level decision gates.
    steps=[(60,"1 · Read request","Document and recipient"),
           (650,"2 · Establish route","Destination, stage, speaker"),
           (1240,"3 · Classify output","Primary or supporting document"),
           (1830,"4 · Load matching guide","Shared case record and checks")]
    for i,(x,title,sub) in enumerate(steps):
        fragments += [rect(x,220,510,112,WHITE,BORDER,15),text(x+22,255,title,23,INK,700),text(x+22,292,sub,19,MUTED)]
        if i<3:fragments.append(arrow(f"M {x+510} 276 H {x+590}"))
    fragments += [rect(60,375,2280,97,"#E5F3F0","#B9DCD5",12),
        text(82,410,"ROUTING RULE",18,TEAL,700),
        text(82,442,"Choose the actual requested output. For bundles, select several workflows and reuse one evidence record. If unclear, resolve material private gaps first.",22,INK)]
    for (x,w),(label,subtitle,color,entries) in zip(LANES,GROUPS):
        fragments += [rect(x,START_Y,w,1000,"#FFFFFF",BORDER,16),
            rect(x+16,START_Y+16,w-32,84,"#EEF4F7",BORDER,10),
            text(x+32,START_Y+49,label,20,color,700),
            text(x+32,START_Y+79,subtitle,18,MUTED)]
        for i,(num,name,trigger) in enumerate(entries):
            y=START_Y+118+i*(ROW_H+GAP)
            # Decrease row height for 8-item lane to fit within the group.
            if len(entries)==8:y=START_Y+118+i*107
            h=91 if len(entries)==8 else ROW_H
            fragments += [rect(x+16,y,w-32,h,WHITE,BORDER,10),
                rect(x+25,y+12,5,h-24,color,color,2),
                text(x+43,y+34,f"{num:02d}  {name}",22,INK,700),
                text(x+43,y+67,trigger,18,MUTED)]
        if len(entries)<8:
            y=START_Y+118+len(entries)*(ROW_H+GAP)+24
            if label=="AUSTRALIA":
                fragments += [rect(x+16,y,w-32,180,"#FDF3E5","#E2C89D",12),
                    text(x+36,y+35,"Family eligibility gate",22,AMBER,700),
                    text(x+36,y+70,"Verify current pathway and exemption.",19,INK),
                    text(x+36,y+101,"Student GS with a spouse retains student voice.",19,MUTED),
                    text(x+36,y+132,"Do not reuse historical routes as current.",19,MUTED)]
            else:
                fragments += [rect(x+16,y,w-32,130,"#FDF3E5","#E2C89D",12),
                    text(x+36,y+36,"Supporting document decision",21,AMBER,700),
                    text(x+36,y+69,"A topic mentioned in an SOP stays within it",19,MUTED),
                    text(x+36,y+97,"unless a separate output is required.",19,MUTED)]
    return "".join(fragments)


def html_document():
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Master routing map</title><style>body{{margin:0;background:{PAPER};font-family:Arial,sans-serif}}svg{{width:100%;height:auto;display:block}}</style></head><body><main><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="master-title master-desc"><title id="master-title">Master routing map</title><desc id="master-desc">Decision gates and nineteen workflows grouped into Australia, other destination-specific documents, and cross-country supporting documents.</desc><defs><marker id="arrow" markerWidth="8" markerHeight="7" refX="7" refY="3.5" orient="auto"><polygon points="0 0,8 3.5,0 7" fill="{MUTED}"/></marker></defs>{draw_poster()}</svg></main></body></html>'''


def make_canvas(vault):
    def id(k):return hashlib.sha256(("master-router"+k).encode()).hexdigest()[:16]
    nodes=[];edges=[]
    def node(key,typ,x,y,w,h,**kwargs):
        nodes.append(dict(id=id(key),type=typ,x=x,y=y,width=w,height=h,**kwargs))
    def edge(a,b,fs="bottom",ts="top",label=""):
        edges.append(dict(id=id("edge"+a+b),fromNode=id(a),fromSide=fs,toNode=id(b),toSide=ts,toEnd="arrow",label=label))
    # Overview is a rendered, separately zoomable file directly above the
    # clickable routing graph. The editable graph also has all 19 leaves.
    node("poster","file",0,0,2400,1580,file="Diagrams/master-routing.png")
    node("toolbar","text",0,1650,2400,130,color=TEAL,text="## Master workflow navigation\n[[Start here|Team home]] · [[Category workflows index|Category index]] · [[Component reference]] · [[Routing rules|Routing rules and examples]] · [[Input decisions.canvas|Input decisions]] · [SVG](Diagrams/master-routing.svg) · [PDF](Diagrams/master-routing.pdf) · [HTML](Diagrams/master-routing.html)\nScroll down to the connected native Canvas map.")
    top=1900
    node("request","text",0,top,520,150,color="#426681",text="## 1 · Read request\nActual prompt, recipient, speaker and scope. Is the user asking to draft, review, format or audit?")
    node("route","text",630,top,520,150,color=TEAL,text="## 2 · Establish route\nDestination, current visa/admission pathway, stage and institution. Read relevant country guide.")
    node("classify","text",1260,top,520,150,color=AMBER,text="## 3 · Classify output\nCountry-specific SOP/GS, research proposal or named supporting document. Use recipient's actual instructions.")
    node("clarify","text",1890,top,510,150,color="#A65F58",text="## Unclear or unsupported?\nRead evidence and research public facts first; ask only material private gaps. [[Input decisions.canvas]]")
    edge("request","route","right","left")
    edge("route","classify","right","left")
    edge("classify","clarify","right","left","If unclear")
    # Group membership provides an explicit visual hierarchy, with one branch
    # from classification to each family and connections to every leaf.
    gy=2230;gw=760;gx_list=[0,820,1640]
    for gi,(x,(label,subtitle,color,entries)) in enumerate(zip(gx_list,GROUPS)):
        group=f"G{gi}"
        node(group,"group",x,gy,gw,1170,label=label,color=color)
        head=f"head{gi}"
        node(head,"text",x+35,gy+50,690,120,color=color,text=f"## {label}\n{subtitle}.")
        edge("classify",head,"bottom","top")
        # Split seven/eight leaves into a compact two-column native grid;
        # every leaf is contained in a country/type group and linked to hub.
        for i,(num,name,trigger) in enumerate(entries):
            row,col=divmod(i,2)
            leaf=f"L{num}"
            xx=x+35+col*350;yy=gy+250+row*210
            original=CATEGORIES[num-1]["name"]
            target=f"Category workflows/{num:02d} {original}.canvas"
            assert (vault/target).is_file(),target
            node(leaf,"text",xx,yy,330,160,color=color,text=f"### {num:02d} · {name}\n{trigger}\n\n[[{target}|Open workflow ↗]]")
            # All category leaves are direct alternatives selected from their
            # group hub. Use outer anchors so adjacent leaf cards do not imply
            # a required sequence.
            side = "left" if col == 0 else "right"
            edge(head,leaf,side,side,"")
        if gi==0:
            node("eligibility","text",x+35,gy+910,690,220,color=AMBER,text="## Family eligibility\nConfirm current family visa rules and actual route; historical examples do not establish today's eligibility. A student's GS with a spouse remains the student's GS. [[Input checklist]]")
        elif gi==2:
            node("bundle","text",x+35,gy+910,690,220,color=AMBER,text="## Supporting output rule\nUse separately when requested or mandatory. If funding, relationship or refusal is only a topic in an SOP, incorporate verified facts in that primary output. For bundles share one record and select each required workflow.")
    node("shared","text",0,gy+1230,2400,200,color=TEAL,text="## Shared execution after selecting a workflow\n**Task 2 — verify requirements:** relevant country + document reference and live primary source. **Task 3 — reconcile:** evidence.md + case-record.md. **Task 4 — draft:** voice.md + local Humanizer. **Task 5 — verify/deliver:** delivery.md + check.py if applicable + native form / export.py.\n\nFor review, format or audit follow the requested scope. For other countries or document types use the matching general reference. [[Workflow canvas.canvas|Open the five-task workflow]].")
    # All 19 leaves are direct alternatives from their group hub.
    # Verify IDs and endpoints independently of group containment.
    ids={n["id"] for n in nodes}
    assert len(ids)==len(nodes)
    assert len({e["id"] for e in edges})==len(edges)
    assert all(e["fromNode"] in ids and e["toNode"] in ids for e in edges)
    assert sum("Open workflow" in n.get("text","") for n in nodes)==19
    (vault/"Master workflow router.canvas").write_text(json.dumps({"nodes":nodes,"edges":edges},indent=2,ensure_ascii=False))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("vault",type=Path)
    p.add_argument("--design-skill",type=Path,required=True)
    args=p.parse_args()
    v=args.vault.resolve();folder=v/"Diagrams";folder.mkdir(exist_ok=True)
    source=folder/"master-routing.html";source.write_text(html_document())
    for script,params in [
        ("self_check.py",["--offline",str(source)]),
        ("verify_geometry.py",[str(source)]),
        ("export_svg.py",[str(source),str(folder/"master-routing.svg"),"--system-fonts"]),
        ("export_png.py",[str(source),str(folder/"master-routing.png"),"2"]),
        ("export_pdf.py",[str(source),str(folder/"master-routing.pdf")]),
    ]:subprocess.run([sys.executable,str(args.design_skill/"scripts"/script),*params],check=True)
    make_canvas(v)
    routing=(ROOT/"references/routing.md").read_text()
    (v/"Routing rules.md").write_text(routing+"\n[[Master workflow router.canvas|Back to master canvas]]\n")
    for path in [v/"Start here.md",v/"Category workflows index.md"]:
        s=path.read_text()
        if "[[Master workflow router.canvas" not in s:
            lines=s.splitlines()
            lines.insert(2,"[[Master workflow router.canvas|Open master routing canvas — choose the correct document workflow]]\n")
            path.write_text("\n".join(lines)+"\n")
    print("Master route canvas with 19 workflow links created.")

if __name__=="__main__":
    main()
