"""Local extraction aid. No remote OCR or hard-coded case paths."""

from io import BytesIO
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import subprocess, json, hashlib


def ocr(image):
    from PIL import ImageOps

    buf = BytesIO()
    ImageOps.exif_transpose(image).convert("RGB").save(buf, "PNG")
    result = subprocess.run(
        ["tesseract", "stdin", "stdout", "-l", "eng"],
        input=buf.getvalue(),
        capture_output=True,
        timeout=90,
        check=True,
    )
    return (
        "[English OCR. Compare with the original.]\n" + result.stdout.decode().strip()
    )


def extract(path):
    ext = path.suffix.lower()
    if ext == ".pdf":
        from contextlib import closing
        import pypdfium2 as pdfium

        with pdfium.PdfDocument(path) as pdf:
            for i in range(len(pdf)):
                with closing(pdf[i]) as page:
                    text = page.get_textpage().get_text_bounded().strip()
                    if len(text) < 50:
                        scale = min(3, 3500 / max(page.get_size()))
                        text += "\n" + ocr(page.render(scale=scale).to_pil())
                yield f"Page {i + 1}", text
    elif ext == ".docx":
        with ZipFile(path) as z:
            w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            for name in ["word/document.xml"] + sorted(
                k
                for k in z.namelist()
                if k.startswith(("word/header", "word/footer")) and k.endswith(".xml")
            ):
                root = ET.fromstring(z.read(name))
                for i, p in enumerate(root.iter(w + "p"), 1):
                    text = "".join(t.text or "" for t in p.iter(w + "t")).strip()
                    if text:
                        yield f"{name} paragraph {i}", text
            for name in z.namelist():
                if name.startswith("word/media/"):
                    yield name, "[Embedded media. Inspect in Word.]"
    elif ext in (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"):
        from PIL import Image

        with Image.open(path) as img:
            for i in range(getattr(img, "n_frames", 1)):
                img.seek(i)
                yield f"Image {i + 1}", ocr(img)
    elif ext in (".md", ".txt", ".csv"):
        yield "Text", path.read_text(encoding="utf-8-sig")
    else:
        yield "Manual", "[Unsupported file. Review original.]"


def inputs(folder):
    for path in sorted((folder / "input").rglob("*")):
        if path.is_symlink():
            raise ValueError("Remove symbolic links from case inputs.")
        if path.is_file() and path.name != ".DS_Store":
            with path.open("rb") as f:
                yield (
                    str(path.relative_to(folder)),
                    hashlib.file_digest(f, "sha256").hexdigest(),
                )


def read(folder):
    out = folder / "working"
    out.mkdir(exist_ok=True)
    manifest = dict(inputs(folder))
    index = out / "index.json"
    previous = json.loads(index.read_text()) if index.exists() else None
    if previous is not None and previous != manifest:
        case = folder / "case.json"
        c = json.loads(case.read_text())
        c["checks"] = dict.fromkeys(c["checks"], False)
        for source in c["sources"].values():
            source["checked"] = False
        tmp = folder / "case.json.new"
        tmp.write_text(json.dumps(c, ensure_ascii=False, indent=2))
        tmp.replace(case)
        print("Inputs changed. Review checks and source confirmations reset.")
    from .pages import capture

    seen = set()
    for name, digest in manifest.items():
        if digest in seen:
            continue
        seen.add(digest)
        if previous and previous.get(name) == digest and (out / (digest + ".txt")).exists():
            continue
        if (folder / name).suffix.lower() in (".doc", ".docx", ".pdf"):
            try:
                capture(folder, name, digest)
            except Exception as exc:
                print(
                    f"{name}: no screenshots ({type(exc).__name__}). Check selected local text, tables and original images."
                )
        dest = out / (digest + ".txt")
        if dest.exists():
            continue
        blocks = []
        try:
            for label, txt in extract(folder / name):
                blocks.append(f"--- {label} ---\n{txt}")
        except Exception as e:
            blocks.append(
                f"[Review original manually. Extraction failed with {type(e).__name__}.]"
            )
        dest.write_text("\n\n".join(blocks) or "[No text. Review original.]")
    if previous != manifest:
        index.write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(
        f"{len(manifest)} files, {len(seen)} unique. Use find for excerpts or pages for images."
    )


def excerpts(folder, query, limit=1200):
    """Bound the combined response, not just the size of individual matches."""
    import re

    out = folder / "working"
    manifest = json.loads((out / "index.json").read_text())
    if manifest != dict(inputs(folder)):
        raise ValueError("Inputs changed. Run read first.")
    terms = [t.strip() for t in query.split("|") if t.strip()]
    if not terms:
        raise ValueError("Provide keywords separated by |.")
    pattern = re.compile("|".join(map(re.escape, terms)), re.I)
    seen = set()
    hits = []
    remaining = min(4000, max(1, limit))
    for name, digest in manifest.items():
        if digest in seen:
            continue
        seen.add(digest)
        data = (out / (digest + ".txt")).read_text()
        blocks = re.split(r"^--- (.*?) ---\n", data, flags=re.M)
        for label, block in zip(blocks[1::2], blocks[2::2]):
            text = " ".join(block.split())
            match = pattern.search(text)
            if match:
                start = max(0, match.start() - 60)
                item = f"{name} [{label}] {text[start : start + 210]}"
                hits.append(item[:remaining])
                remaining -= len(item) + 1
                if remaining <= 0:
                    return "\n".join(hits)
    return (
        "\n".join(hits)
        or "No indexed match. Check image pages before concluding a fact is absent."
    )
