"""Local page selection and screenshots. No document text is printed."""

from pathlib import Path
from contextlib import closing
import shutil, subprocess, tempfile


def word_pdf(path, target):
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        work = Path(tmp)
        if shutil.which("soffice"):
            run = subprocess.run(
                [
                    "soffice",
                    "-env:UserInstallation=" + (work / "profile").as_uri(),
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    tmp,
                    str(path),
                ],
                capture_output=True,
                timeout=90,
            )
            result = work / (path.stem + ".pdf")
            if not run.returncode and result.exists():
                result.replace(target)
                return
        if not shutil.which("qlmanage"):
            raise ValueError("Install LibreOffice for Word screenshots.")
        subprocess.run(
            ["qlmanage", "-p", "-o", tmp, str(path)],
            capture_output=True,
            timeout=60,
            check=True,
        )
        html = next(work.glob("*.qlpreview/Preview.html"), None)
        if not html:
            raise ValueError("Word preview unavailable. Inspect original.")
        from playwright.sync_api import sync_playwright

        brave = Path("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=str(brave) if brave.exists() else None
            )
            page = browser.new_page(java_script_enabled=False, offline=True)
            # Quick Look adds a page-height wrapper plus padding before scaling.
            # Override only the temporary preview, with JavaScript still disabled.
            preview = html.with_name("Print.html")
            css = b"<style>@media print {body>div:only-child{min-height:0!important}}</style>"
            with preview.open("xb") as output:
                output.write(html.read_bytes().replace(b"</head>", css + b"</head>", 1))
            page.goto(preview.as_uri())
            page.pdf(path=target, format="A4", print_background=True, scale=1.2)
            browser.close()
        print("Quick Look preview. Page numbers may differ from Word.")


def capture(folder, name, digest, pages=None, query=None, region=None):
    if region:
        left, top, right, bottom = region
        if not (0 <= left < right <= 100 and 0 <= top < bottom <= 100):
            raise ValueError("Use left top right bottom percentages between 0 and 100.")
    suffix = "-" + "-".join(map(str, region)) if region else ""
    path = folder / name
    out = folder / "working" / "pages" / digest
    out.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() in (".doc", ".docx"):
        pdf = out / "word-preview.pdf"
        if not pdf.exists():
            word_pdf(path, pdf)
        path = pdf
    if path.suffix.lower() != ".pdf":
        raise ValueError("Select a PDF or Word document.")
    import pypdfium2 as pdfium

    with pdfium.PdfDocument(path) as doc:
        selected = list(dict.fromkeys(pages or []))
        hits = []
        if not selected:
            terms = (
                (
                    query
                    or "tuition|scholarship|fees|intake|conditions|requirements|word limit|questions|total income"
                )
                .lower()
                .split("|")
            )
            for idx in range(len(doc)):
                with closing(doc[idx]) as page:
                    text = page.get_textpage().get_text_bounded().lower()
                    score = sum(term.strip() in text for term in terms if term.strip())
                    if score:
                        hits.append((-score, idx + 1))
            selected = [] if query else [1]
            for _, num in sorted(hits):
                if num not in selected:
                    selected.append(num)
                if len(selected) >= 3:
                    break
        if any(n < 1 or n > len(doc) for n in selected):
            raise ValueError("Page out of range.")
        print(f"{name} | {len(doc)} pages | selected {selected}")
        for n in selected:
            image = out / f"p{n}{suffix}.png"
            if not image.exists():
                with closing(doc[n - 1]) as page:
                    width, height = page.get_size()
                    crop = (0, 0, 0, 0)
                    if region:
                        crop = (
                            width * left / 100,
                            height * (100 - bottom) / 100,
                            width * (100 - right) / 100,
                            height * top / 100,
                        )
                    page.render(
                        scale=1584 / max(width, height), crop=crop
                    ).to_pil().save(image)
            if pages or query:
                print(image)
        return [out / f"p{n}{suffix}.png" for n in selected]
