import unittest
from event_evidence import distribution_date_evidence, parent_name_evidence


class EventEvidenceTests(unittest.TestCase):
    def test_parent_name_is_a_review_candidate_with_source(self):
        text = 'Example Parent Corporation ("Parent") is furnishing this information statement in connection with the separation.'
        result = parent_name_evidence(text, "filing-a", "Cover")
        self.assertEqual(result[0]["name"], "Example Parent Corporation")
        self.assertEqual(result[0]["filing"], "filing-a")
        self.assertEqual(result[0]["status"], "needs verification")

    def test_parent_not_derived_from_unrelated_company(self):
        self.assertEqual(parent_name_evidence("Example Parent Corporation sells software.", "filing", "section"), [])
    def test_expected_date_is_not_confirmed(self):
        text = "The distribution is expected to be completed on January 2, 2026."
        evidence = distribution_date_evidence(text, "filing-a", "Cover")
        self.assertEqual(evidence[0]["date"], "2026-01-02")
        self.assertEqual(evidence[0]["status"], "expected")
        self.assertEqual(evidence[0]["filing"], "filing-a")
        self.assertIn("expected", evidence[0]["text"])

    def test_completed_distribution(self):
        text = "The distribution was completed on January 2, 2026."
        self.assertEqual(distribution_date_evidence(text, "filing-b", "Item 2.01")[0]["status"], "completed")

    def test_completed_event_remains_completed_despite_future_followup(self):
        text = "The distribution was completed on January 2, 2026 and the company will trade separately."
        self.assertEqual(distribution_date_evidence(text, "filing-b", "Item 2.01")[0]["status"], "completed")

    def test_html_wrapped_sentence_preserves_proposed_status(self):
        text = "The Distribution is expected to be completed after\nthe close of trading on Example Exchange on January 2, 2026."
        evidence = distribution_date_evidence(text, "filing", "Cover")
        self.assertEqual(evidence[0]["date"], "2026-01-02")
        self.assertEqual(evidence[0]["status"], "expected")

    def test_unrelated_and_ambiguous_statements_not_used(self):
        self.assertEqual(distribution_date_evidence("The audit was completed on January 2, 2026.", "f", "s"), [])
        self.assertEqual(distribution_date_evidence("The distribution may occur on January 2, 2026 or January 3, 2026.", "f", "s"), [])

    def test_cancelled_or_denied_completion_does_not_set_a_date(self):
        for text in ("The distribution will not be completed on January 2, 2026.",
                     "The distribution was not completed on January 2, 2026."):
            with self.subTest(text=text):
                self.assertEqual(distribution_date_evidence(text, "f", "s"), [])


if __name__ == "__main__": unittest.main()
