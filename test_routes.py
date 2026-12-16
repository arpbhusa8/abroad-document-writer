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
    def test_intake_rule_for_every_document_type(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
            for kind in KINDS:
                with self.subTest(kind=kind):
                    country = {"gs": "AU", "ucas": "UK"}.get(kind, "US")
                    plan(Path(tmp), case(country, kind))
                    text = (Path(tmp) / "working/skills.md").read_text()
                    intro = text.split("## 1.", 1)[0]
                    self.assertIn("Request missing compulsory documents together once", intro)
                    self.assertIn("proceed without questions", intro)
                    self.assertIn("Respect recipient authorship rules", intro)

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

    def test_auto_groups_shared_needs(self):
        c = case("US", "sop", "cover")
        for d in c["documents"]:
            d["needs"] = [dict(stage="preparation", item="Course", reason="Two offers")]
        self.assertFalse(review_rules(c))
        c["auto"] = True
        self.assertEqual(review_rules(c), ["Course (D1 sop — Two offers, D2 cover — Two offers)"])
        c["documents"][0]["needs"][0]["stage"] = "unknown"
        with self.assertRaises(ValueError):
            review_rules(c)

    def test_commonapp(self):
        c = case("US", "commonapp")
        self.assertIn("commonapp", resolve(c))
        self.assertNotIn("voice", resolve(c))
        doc = c["documents"][0]
        for count in (249, 250, 650, 651):
            doc["parts"] = [{"answer": "word " * count}]
            self.assertEqual(bool(review_rules(c)), count in (249, 651))
        doc["parts"] = [{"answer": "word " * 300, "heading": "Question"}]
        self.assertTrue(review_rules(c))
        doc["parts"][0]["heading"] = ""
        c["assistance"] = "editing permitted"
        self.assertIn("student original", review_rules(c)[0])

    def test_ucas(self):
        c = case("UK", "ucas")
        self.assertNotIn("voice", resolve(c))
        p = c["documents"][0]["parts"]
        p.extend([{"answer": "x" * 350} for _ in range(3)])
        self.assertFalse(review_rules(c))
        p[0]["answer"] = "x" * 3301
        self.assertTrue(review_rules(c))

    def test_every_skill(self):
        seen = {"router"}
        with (
            tempfile.TemporaryDirectory() as temp,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            for k in KINDS:
                for code in (
                    ["uk"]
                    if k == "ucas"
                    else ["au"]
                    if k == "gs"
                    else ["au", "ca", "de", "kr", "nz", "us", "uk", "other"]
                ):
                    seen.update(plan(Path(temp), case(code, k)))
            seen.update(
                plan(
                    Path(temp),
                    case(
                        "au", "gs", "sop", "cover", "proposal", "partner", flags=FLAGS
                    ),
                )
            )
            self.assertEqual(
                {"sop-" + k for k in seen},
                {p.parent.name for p in SKILLS.glob("sop-*/SKILL.md")},
            )
            for k in seen:
                self.assertIn(
                    "name: sop-" + k + "\n",
                    (SKILLS / ("sop-" + k) / "SKILL.md").read_text(),
                )
