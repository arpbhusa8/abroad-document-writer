# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright","Pillow"]
# ///
"""Regenerate the scenario walkthrough from the actual skill router."""

from pathlib import Path
from html import escape
from io import BytesIO
from playwright.sync_api import sync_playwright
from PIL import Image
from routes import resolve

guide = Path(__file__).resolve().parents[1] / "Guide"
cases = [
    (
        "Australia",
        "GS, long SOP and partner letter",
        "gs sop partner",
        "onshore",
        "Compare the two travel plans, sponsor amounts and previous Australian study.",
    ),
    (
        "Australia",
        "Provider questionnaire",
        "form",
        "pathway funding",
        "Keep college and degree fees separate. Use the provider’s actual field limits.",
    ),
    (
        "New Zealand",
        "Study plan and funding questions",
        "sop form",
        "funding",
        "Reconcile each year of study costs with the funds available in that year.",
    ),
    (
        "UK",
        "MRes statement and research proposal",
        "sop proposal",
        "research",
        "Develop the proposal first. Check the question, population and methods against the SOP.",
    ),
    (
        "Canada",
        "Revised letter after a refusal",
        "sop",
        "revision refusal gap",
        "Compare the previous decision with the new evidence and check the study gap.",
    ),
    (
        "South Korea",
        "Study plan and cover letter",
        "sop cover",
        "",
        "Match semester, programme and sponsor details. Check the actual enclosures.",
    ),
    (
        "Germany",
        "Motivation letter",
        "motivation",
        "",
        "Check the degree track, module choices and thesis interests against the applicant’s record.",
    ),
    (
        "US",
        "Doctoral letter and research statement",
        "motivation research",
        "",
        "Separate past contributions from proposed work. Compare both accounts of the research.",
    ),
    (
        "UK",
        "UCAS personal statement",
        "ucas",
        "",
        "Give feedback on the student’s own three answers. Keep coaching outside the submission.",
    ),
]


def panel(n, region, title, groups, caption, heads):
    num = f"{n:02}"
    slug = "scenario-" + num
    a = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" role="img" aria-labelledby="{slug}-title {slug}-desc"><title id="{slug}-title">{escape(title)}</title><desc id="{slug}-desc">{escape(caption)}</desc>',
        '<rect width="1280" height="720" fill="#f4f7fb"/>',
    ]

    def txt(x, y, t, cls="label"):
        a.append(f'<text x="{x}" y="{y}" class="{cls}">{escape(t)}</text>')

    txt(48, 56, "NEP.SOP    /    " + region.upper(), "mono")
    txt(1108, 56, num + "  /  10", "mono")
    txt(48, 124, title, "title")
    txt(
        48,
        164,
        "Read each column from top to bottom. The arrows show when the next group takes over."
        if n < 10
        else "The case ID keeps the student’s documents together across all requested outputs.",
        "body",
    )
    for j in range(3):
        x = 308 + 308 * j
        a.append(
            f'<path d="M{x} 376 h36 m-8 -6 l8 6 -8 6" stroke="#3d4f72" fill="none" stroke-width="2"/>'
        )
    for j, (head, items) in enumerate(zip(heads, groups)):
        x = 48 + j * 308
        a.append(
            f'<g class="step s{j}"><rect x="{x}" y="224" width="260" height="304" rx="8" class="panel"/>'
        )
        txt(x + 20, 268, f"0{j + 1}   {head}", "label")
        a.append(
            f'<line x1="{x + 20}" y1="292" x2="{x + 240}" y2="292" stroke="#b7c3d4"/>'
        )
        for k, name in enumerate(items):
            txt(x + 20, 322 + (26 if len(items) > 6 else 34) * k, name, "skill")
        a.append("</g>")
    txt(48, 600, "CHECK BEFORE RELEASE" if n < 10 else "MANUAL STEP", "mono")
    txt(48, 640, caption, "body")
    for j in range(10):
        a.append(
            f'<rect x="{48 + 120 * j}" y="680" width="104" height="4" fill="{("#1b4f9c" if j < n else "#b7c3d4")}"/>'
        )
    return "".join(a) + "</svg>"


def panels():
    for n, (region, title, docs, flags, caption) in enumerate(cases, 1):
        names = resolve(
            dict(
                destination=region,
                documents=[dict(kind=k) for k in docs.split()],
                flags=flags.split(),
            )
        )
        groups = [["sop-router"], [], [], []]
        stage = 0
        for name in names:
            if name == "source-research":
                stage = 1
            if name == "voice" or name.endswith("-link") or name == "bundle-check":
                stage = 2
            if name in ("review", "evidence"):
                stage = 3
            groups[stage].append("sop-" + name)
        if not groups[2]:
            groups[2] = ["Student original", "Feedback only"]
        if "voice" in names:
            groups[2][1:1] = ["+ Humanizer", "+ Rephrasy", "+ StealthHumanizer", "+ aigc-reduce"]
        groups[3].append("Final for approval" if "ucas" not in docs else "Student text only")
        assert max(map(len, groups)) <= 8
        yield panel(
            n,
            region,
            title,
            groups,
            caption,
            [
                "Route",
                "Research & write" if "ucas" not in docs else "Research & coach",
                "Edit & compare" if "ucas" not in docs else "Authorship",
                "Verify",
            ],
        )
    yield panel(
        10,
        "Client folders",
        "Where each version goes",
        [
            ["Clients", "  SOP UK", "    Client name", "      Inputs"],
            [
                "Review passed",
                "Plagiarism and AI Check",
                "  To upload",
                "    Revision ID",
                "      Draft.docx",
            ],
            [
                "Upload manually",
                "Plagiarism and AI Check",
                "  Reports",
                "    Revision ID",
                "      Report.pdf",
            ],
            [
                "Confirm approvals",
                "and payment or waiver",
                "Output",
                "  Revision ID",
                "    Approved.docx",
            ],
        ],
        "Save the returned report under the matching revision. Recheck the draft if the source files change.",
        ["Collect", "Prepare", "Turnitin", "Release"],
    )


html = (
    """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nep.sop scenario maps</title><style>
body{margin:0;background:#e8eef5;color:#1a2744;font-family:Geist,system-ui,sans-serif}main{max-width:1280px;margin:auto}h1{font-size:24px;margin:24px}
section{overflow-x:auto;margin-bottom:24px}svg{display:block;width:100%;min-width:1280px}
text{fill:#1a2744;font:600 18px Geist,system-ui,sans-serif;white-space:pre}
.title{font-size:40px}.mono,.skill{font:500 14px 'Geist Mono',Menlo,monospace;fill:#3d4f72}.mono{letter-spacing:2px;fill:#1b4f9c}.body{font-weight:400}.panel{stroke:#3d4f72;fill:#f4f7fb;stroke-width:1.5}
.live .panel{stroke:#1b4f9c;fill:#1b4f9c}.live text{fill:white}
@media print{svg{min-width:0}section{overflow:visible;break-after:page}}
</style></head><body><main><h1>Skill routes by application</h1>"""
    + "".join("<section>" + s + "</section>" for s in panels())
    + "</main></body></html>"
)
path = guide / "scenarios.html"
path.write_text(html)
with sync_playwright() as pw:
    brave = Path("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser")
    browser = pw.chromium.launch(executable_path=str(brave) if brave.exists() else None)
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    page.goto(path.as_uri())
    frames = []
    times = []
    for svg in page.locator("svg").all():
        assert svg.evaluate(
            """s=>Array.from(s.querySelectorAll('.step text')).every(t=>t.getBBox().x+t.getBBox().width<=t.parentElement.querySelector('rect').getBBox().x+252)"""
        )
        for k in [0, 1, 2, 3, -1]:
            svg.evaluate(
                """(s,k)=>s.querySelectorAll('.step').forEach((g,i)=>g.classList.toggle('live',i===k))""",
                k,
            )
            image = Image.open(BytesIO(svg.screenshot())).convert("RGB")
            frames.append(image.quantize(colors=128))
            times.append(1450 if k == -1 else 1000)
    frames[0].save(
        guide / "scenarios.gif",
        save_all=True,
        append_images=frames[1:],
        duration=times,
        loop=0,
        disposal=1,
    )
    browser.close()
