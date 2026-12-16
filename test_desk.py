# /// script
# requires-python = ">=3.11"
# dependencies = ["python-docx==1.2.0","pypdfium2>=4.30,<6","Pillow>=11,<14"]
# ///
import json, unittest, io, tempfile, contextlib
from pathlib import Path
from zipfile import ZipFile
import shutil
import desk
from tools.read_files import extract
from PIL import Image


class TestDesk(unittest.TestCase):
    def setUp(self):
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.f = Path(self.enterContext(tempfile.TemporaryDirectory())) / "TEST"
        desk.new(self.f, "gs")
        self.record = self.f / "input" / "note.txt"
        self.record.write_text("Local private note.")
        self.c = json.loads((self.f / "case.json").read_text())
        self.c.update(brief="Test only", extra_gs=False, assistance="editing permitted")
        self.c["checks"] = {k: True for k in desk.CHECKS}
        self.c["sources"] = {
            "R": dict(
                type="record",
                where="input/note.txt#1",
                fact="SECRET 12,000 and 3,000",
                checked=True,
            ),
            "P": dict(
                type="public",
                where="https://example.org/course",
                fact="The course is available.",
                checked=True,
                date="2025-01-01",
            ),
        }
        self.parts = self.c["documents"][0]["parts"]
        for i, p in enumerate(self.parts):
            p.update(answer="Sample words " + chr(65 + i), sources=["R", "P"])
        desk.read(self.f)

    def run_review(self, token=None):
        (self.f / "case.json").write_text(json.dumps(self.c))
        return desk.review(self.f, token)

    def blocked(self, reason):
        with self.assertRaises(SystemExit):
            self.run_review()
        self.assertIn(reason, (self.f / "QA.txt").read_text())

    def test_filing(self):
        self.c["documents"].append(
            dict(kind="sop", title="Statement", parts=self.parts[:1])
        )
        paths = desk.homes(self.f, self.c, "Test Person")
        self.assertEqual(paths["gs"].parent.name, "GS AU")
        self.assertEqual(
            (paths["sop"] / "Inputs" / "note.txt").read_text(), self.record.read_text()
        )
        rev = self.run_review()
        check = paths["gs"] / "Plagiarism and AI Check"
        report = check / "Reports" / rev / "returned.pdf"
        report.write_bytes(b"unchanged")
        self.assertTrue((check / "To upload" / rev / "1-gs.docx").is_file())
        self.assertFalse(any((paths["gs"] / "Output").iterdir()))
        self.run_review(rev)
        self.assertEqual(report.read_bytes(), b"unchanged")
        self.assertEqual(
            [x.name for x in (paths["sop"] / "Output" / rev).iterdir()], ["2-sop.docx"]
        )
        self.assertTrue((paths["gs"] / "Output" / rev / "1-gs.docx").exists())
        self.assertFalse(any("returned" in n for n, _ in desk.inputs(self.f)))

    def test_same_name(self):
        for case in ["A1", "A2"]:
            desk.new(self.f.parent / case, "sop", "UK", client="Test Person")
        parent = self.f.parent / "Clients" / "SOP UK"
        self.assertNotEqual(
            (parent / "Test Person" / "Inputs").resolve(),
            (parent / "Test Person (A2)" / "Inputs").resolve(),
        )
        with self.assertRaises(ValueError):
            desk.new(self.f.parent / "A3", "sop", "UK", client="../wrong")

    def test_finished_files(self):
        path = desk.homes(self.f, self.c, "Fictional")["gs"]
        (self.f / "case.json").write_text(json.dumps(self.c))
        desk.snapshot(self.f, self.c)
        rev = desk.review(self.f, finish=True)
        pack = path / "Output" / "Ready for approval" / rev
        self.assertTrue((pack / "1-gs.docx").exists())
        self.assertEqual(len(list(pack.glob("*.txt"))), 4)
        self.assertFalse((self.f / "delivery").exists())
        with ZipFile(pack / "1-gs.docx") as doc:
            self.assertFalse(
                any(b"DRAFT FOR REVIEW" in doc.read(k) for k in doc.namelist())
            )
        self.assertTrue(
            json.loads((self.f / "working/edit-audit.json").read_text())[0][
                "comparisons"
            ]
        )

    def test_protected_loss(self):
        self.parts[0]["answer"] = "I received NPR 12,000."
        desk.snapshot(self.f, self.c)
        self.parts[0]["answer"] = "I received support."
        self.blocked("lost protected facts")

    def test_local_pages(self):
        pdf = self.f / "input" / "offer.pdf"
        Image.new("RGB", (360, 480), "white").save(pdf)
        desk.read(self.f)
        key = dict(desk.inputs(self.f))["input/offer.pdf"]
        png = self.f / "working" / "pages" / key / "p1.png"
        crop = desk.capture(
            self.f, "input/offer.pdf", key, [1], region=[0, 0, 100, 50]
        )[0]
        with Image.open(crop) as image:
            self.assertEqual(image.height, 792)
        before = png.stat().st_mtime_ns
        desk.read(self.f)
        self.assertEqual(png.stat().st_mtime_ns, before)
        with self.assertRaises(ValueError):
            desk.capture(self.f, "input/offer.pdf", key, [2])
        self.assertLessEqual(len(desk.excerpts(self.f, "private", 20)), 20)
        self.assertIn("Local private", desk.excerpts(self.f, "private"))
        self.record.write_text("Changed")
        with self.assertRaises(ValueError):
            desk.excerpts(self.f, "private")

    def test_preflight(self):
        self.assertIn("no drafting", desk.preflight(["sop", "unlisted"], "UK")[0])
        self.assertIn("feedback", desk.preflight(["ucas"], "UK")[0])
        self.assertFalse(desk.preflight(["sop"], "UK"))
        desk.plan(self.f, self.c)
        text = (self.f / "working/skills.md").read_text()
        self.assertLess(text.index("sop-voice"), text.index("aigc-reduce"))
        self.assertLess(text.index("aigc-reduce"), text.index("sop-review"))

    def test_auto_opt_in(self):
        folder = self.f.parent / "AUTO"
        desk.new(folder, "gs", auto=True)
        plan = folder / "working/skills.md"
        self.assertIn("## Auto mode", plan.read_text())
        self.assertNotIn("## Auto mode", (self.f / "working/skills.md").read_text())
        desk.auto_mode(folder, enabled=False)
        self.assertNotIn("## Auto mode", plan.read_text())
        self.assertNotIn("auto", json.loads((folder / "case.json").read_text()))
        desk.auto_mode(folder)
        self.assertIn("## Auto mode", plan.read_text())
        self.assertFalse((folder / "final").exists())

    def test_auto_only_preparation_blocks(self):
        doc = self.c["documents"][0]
        doc["needs"] = [
            dict(stage="optional", item="Voice sample"),
            dict(stage="submission", item="Photo"),
            dict(stage="preparation", item="Start date", reason="Offers disagree"),
        ]
        case = self.f / "case.json"
        case.write_text(json.dumps(self.c))
        desk.auto_mode(self.f)
        active = json.loads(case.read_text())
        self.assertTrue(active["auto"])
        self.assertFalse((self.f / "final").exists())
        with self.assertRaises(SystemExit):
            desk.review(self.f, finish=True)
        report = (self.f / "QA.txt").read_text()
        self.assertIn("Offers disagree", report)
        self.assertNotIn("Voice sample", report)
        self.assertNotIn("Photo", report)
        active["documents"][0]["needs"].pop()
        case.write_text(json.dumps(active))
        rev = desk.auto_mode(self.f)
        self.assertTrue((self.f / "final" / rev / "1-gs.docx").exists())
        self.assertFalse((self.f / "delivery").exists())
        self.record.write_text("Updated evidence")
        self.assertIsNone(desk.auto_mode(self.f))
        self.assertFalse(any(json.loads(case.read_text())["checks"].values()))
        self.assertEqual(len(list((self.f / "final").iterdir())), 1)

    def test_commonapp_export(self):
        folder = self.f.parent / "CA01"
        desk.new(folder, "commonapp")
        path = folder / "case.json"
        c = json.loads(path.read_text())
        self.assertEqual(c["destination"], "United States")
        c.update(brief="Personal essay, open topic", assistance="student original")
        c["checks"] = self.c["checks"]
        essay = " ".join(["practice"] * 125) + "\n\n" + " ".join(["reflection"] * 125)
        (folder / "input/original.txt").write_text(essay)
        desk.read(folder)
        c["sources"] = {"R": dict(type="record", where="input/original.txt#1",
                                 fact=essay, checked=True)}
        c["documents"][0]["parts"][0].update(answer=essay, sources=["R"])
        path.write_text(json.dumps(c))
        note = folder / "working/commonapp-feedback.md"
        note.write_text("Private coaching")
        home = desk.homes(folder, c, "Fictional")["commonapp"]
        rev = desk.review(folder, finish=True)
        pack = home / "Output" / "Ready for approval" / rev
        self.assertEqual((pack / "1-commonapp-1.txt").read_text(), essay)
        self.assertEqual(len(list(pack.iterdir())), 2)
        with ZipFile(pack / "1-commonapp.docx") as doc:
            body = doc.read("word/document.xml")
            self.assertNotIn(b"Private coaching", body)
            self.assertIn(b"reflection", body)

    def test_voice_skills(self):
        desk.plan(self.f, self.c)
        plan = (self.f / "working/skills.md").read_text().split("# Voice", 1)[1]
        steps = ["Humanizer", "humanize-ai-text", "stealth-humanizer", "aigc-reduce"]
        positions = [plan.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))
        for name in steps[1:3]:
            skill = desk.BASE / ".agents/skills" / name
            self.assertIn(f"name: {name}", (skill / "SKILL.md").read_text())

    def test_suggest(self):
        self.parts[0]["answer"] = "I utilize 12 tools."
        with self.assertRaises(ValueError):
            desk.suggest(self.f, self.c)
        desk.snapshot(self.f, self.c)
        for kind in ("commonapp", "ucas", "outline", "evidence", "funding"):
            self.c["documents"].append({"kind": kind, "parts": self.parts})
        self.assertEqual(
            desk.suggest(self.f, self.c),
            [{"part": "D1.1", "suggestion": "I use 12 tools."}],
        )
        self.assertEqual(self.parts[0]["answer"], "I utilize 12 tools.")
        for mode in ("student original", ""):
            self.c["assistance"] = mode
            self.assertEqual(desk.suggest(self.f, self.c), [])

    def test_length(self):
        self.parts[0].update(max_words=200, answer="word " * 149 + "\nmore words")
        self.blocked("got 151")
        self.parts[0]["answer"] = "word " * 150
        self.run_review()

    def test_source(self):
        self.parts[0]["answer"] = "I earned NPR 99,000."
        self.blocked("numbers absent")
        self.parts[0]["answer"] = "I earned NPR ***."
        self.blocked("unfinished")
        self.c["sources"]["R"]["checked"] = False
        self.blocked("verify R")

    def test_question(self):
        self.c["extra_gs"] = True
        self.blocked("conditional question")
        self.parts.append(
            dict(
                heading="Additional field", answer="My previous studies.", sources=["R"]
            )
        )
        self.run_review()

    def test_arithmetic(self):
        self.c["sums"] = [
            dict(label="NPR", items=[["R", 12000], ["R", 3000]], total=16000)
        ]
        self.blocked("recalculates to 15000")
        self.c["sums"][0]["total"] = 15000
        self.run_review()

    def test_release(self):
        rev = self.run_review()
        self.run_review(rev)
        directory = self.f / "delivery" / rev
        with ZipFile(directory / "Supporting links.docx") as z:
            text = z.read("word/document.xml")
            self.assertEqual(text.count(b"https://example.org/course"), 1)
            self.assertNotIn(b"SECRET", text)
        self.assertEqual(len(list(directory.glob("*.txt"))), 4)
        with self.assertRaises(FileExistsError):
            self.run_review(rev)

    def test_changes(self):
        rev = self.run_review()
        self.parts[0]["answer"] = "Updated answer"
        with self.assertRaises(ValueError):
            self.run_review(rev)
        self.record.write_text("Changed")
        self.blocked("Input changed")
        desk.read(self.f)
        updated = json.loads((self.f / "case.json").read_text())
        self.assertFalse(any(updated["checks"].values()))
        self.assertFalse(updated["sources"]["R"]["checked"])

    def test_custom(self):
        self.c["documents"][0].update(kind="form", max_chars=20)
        self.parts[1]["min_chars"] = 350
        self.blocked("min_chars")
        self.blocked("max_chars")

    def test_formats(self):
        doc = desk.Document()
        doc.add_table(1, 1).cell(0, 0).text = "A test table"
        path = self.f / "table.docx"
        doc.save(path)
        self.assertIn("A test table", [t for _, t in extract(path)])
        img = Image.new("RGB", (400, 300), "white")
        img.save(self.f / "test.png")
        img.save(self.f / "test.pdf")
        for ext in ["png", "pdf"]:
            self.assertIn("OCR", list(extract(self.f / ("test." + ext)))[0][1])

    def test_demo(self):
        demo = self.f.parent / "DEMO"
        (demo / "input").mkdir(parents=True)
        shutil.copy(desk.BASE / "Example" / "case.json", demo)
        shutil.copy(desk.BASE / "Example" / "interview.txt", demo / "input")
        desk.read(demo)
        rev = desk.review(demo)
        with self.assertRaises(ValueError):
            desk.review(demo, rev)


if __name__ == "__main__":
    unittest.main(verbosity=2)
