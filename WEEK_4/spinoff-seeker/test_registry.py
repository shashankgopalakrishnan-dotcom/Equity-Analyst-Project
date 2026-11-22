import unittest
import json
import tempfile
from pathlib import Path
from registry import Candidate, Evidence, Fact, save_registry


class RegistryTests(unittest.TestCase):
    def test_facts_retain_filing_section_and_missing_values(self):
        record = Candidate("123", "Example")
        record.add_fact("parent", Fact("Parent", Evidence("filing-1", "Cover")))
        data = record.as_record()
        self.assertEqual(data["facts"]["parent"], {"value": "Parent", "filing": "filing-1", "section": "Cover"})
        self.assertIsNone(data["facts"]["distribution_date"])
        self.assertIsNone(data["facts"]["ratio"])

    def test_no_unsourced_or_unknown_fact(self):
        with self.assertRaises(ValueError): Evidence("", "Cover")
        with self.assertRaises(ValueError): Evidence("filing", "")
        with self.assertRaises(ValueError): Fact(None, Evidence("filing", "Cover"))
        with self.assertRaises(TypeError): Candidate("1", "X").add_fact("parent", "guess")

    def test_each_exclusion_requires_a_filing_and_can_be_overridden(self):
        for reason in ("no information statement", "fund", "already-existing shares"):
            with self.subTest(reason=reason):
                candidate = Candidate("1", "X", exclusion=Fact(reason, Evidence("form-10", "Exhibits")))
                data = candidate.as_record()
                self.assertEqual(data["disposition"], "dropped")
                self.assertEqual(data["drop_reason"]["filing"], "form-10")
                candidate.later_distribution = Fact("distribution established", Evidence("later-filing", "Item 2"))
                self.assertEqual(candidate.disposition(), ("retained", None))
                self.assertEqual(candidate.as_record()["later_distribution_evidence"]["filing"], "later-filing")

    def test_unproven_candidate_is_unresolved(self):
        self.assertEqual(Candidate("1", "X").disposition(), ("unresolved", None))

    def test_save_registry_preserves_evidence_and_nulls(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "registry.json"
            candidate = Candidate("1", "X")
            candidate.add_fact("parent", Fact("P", Evidence("filing", "cover")))
            save_registry(path, [candidate])
            stored = json.loads(path.read_text())
            self.assertEqual(stored[0]["facts"]["parent"]["section"], "cover")
            self.assertIsNone(stored[0]["facts"]["distribution_date"])


if __name__ == "__main__": unittest.main()
