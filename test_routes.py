import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools.routes import FLAGS, KINDS, SKILLS, plan, resolve, review_rules


def case(destination, *kinds, flags=()):
    return {
        "destination": destination,
        "documents": [{"kind": k, "parts": []} for k in kinds],
        "flags": flags,
        "assistance": "student original",
        "sources": {},
    }


class Routes(unittest.TestCase):
    def test_destinations(self):
        for key, code in zip(
            [
                "AUS",
                "New Zealand",
                "Canada",
                "U.K.",
                "USA",
                "Germany",
                "Republic of Korea",
                "Finland",
            ],
            ["au", "nz", "ca", "uk", "us", "de", "kr", "other"],
        ):
            self.assertIn(code + "-sop", resolve(case(key, "sop")))
        self.assertEqual(resolve(case("", "sop")), ["intake"])

    def test_forms(self):
        r = resolve(case("AU", "form", flags=["pathway"]))
        self.assertIn("au-provider", r)
        self.assertIn("pathway", r)
        self.assertNotIn("au-gs", r)
        self.assertIn("nz-form", resolve(case("NZ", "form")))
        self.assertIn("au-history", resolve(dict(case("AU", "gs"), extra_gs=True)))

    def test_reject(self):
        for c in [
            case("US", "gs"),
            case("CA", "ucas"),
            case("UK", "sop", "outline"),
            case("AU", "../../test"),
        ]:
            with self.assertRaises(ValueError):
                resolve(c)

    def test_research(self):
        r = resolve(case("UK", "sop", "proposal", "research"))
        self.assertLess(r.index("research-proposal"), r.index("uk-sop"))
        self.assertIn("research-link", r)
        self.assertNotIn("family-link", r)

    def test_bundles(self):
        r = resolve(case("AU", "gs", "sop", "partner", flags=["onshore", "revision"]))
        for s in [
            "answers-link",
            "family-link",
            "evidence",
            "bundle-check",
            "au-history",
            "revision",
        ]:
            self.assertIn(s, r)
        self.assertEqual(r[-1], "review")
        self.assertEqual(len(r), len(set(r)))
        self.assertIn("cover-link", resolve(case("KR", "cover", "sop")))

    def test_shared(self):
        c = case("AU", "gs", "partner")
        for i, d in enumerate(c["documents"]):
            ref = str(i)
            c["sources"][ref] = {"value": i, "checked": True}
            d.update(shared={"tuition": ref}, parts=[{"sources": [ref]}])
        self.assertIn("conflicting", review_rules(c)[0])
        c["sources"]["1"]["value"] = 0
        self.assertFalse(review_rules(c))

    def test_ucas(self):
        c = case("UK", "ucas")
        self.assertNotIn("voice", resolve(c))
        p = c["documents"][0]["parts"]
        p.extend([{"answer": "x" * 350} for _ in range(3)])
        self.assertFalse(review_rules(c))
        p[0]["answer"] = "x" * 3301
        self.assertTrue(review_rules(c))

    def test_every_skill(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            folder = Path(temp)
            for kind in KINDS:
                for code in (["uk"] if kind == "ucas" else ["au"] if kind == "gs" else ["au", "ca", "de", "kr", "nz", "us", "uk", "jp", "other"]):
                    plan(folder, case(code, kind))
                    text = (folder / "working/skills.md").read_text()
                    self.assertIn("sop-assignment-scope" if kind == "outline" else "study-abroad-writer", text)
                    for path in text.split("`")[1::2]:
                        self.assertTrue(Path(path).exists(), path)
            plan(folder, case("au", "gs", "sop", "cover", "proposal", "partner", flags=FLAGS))
            text = (folder / "working/skills.md").read_text()
            self.assertIn("documents/research-scholarship.md", text)
            self.assertIn("documents/partner-evidence.md", text)
            self.assertEqual({"sop-router", "sop-assignment-scope"}, {p.parent.name for p in SKILLS.glob("sop-*/SKILL.md")})
