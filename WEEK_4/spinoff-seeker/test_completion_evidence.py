"""Tests for completion_evidence using made-up text only. No network, no real filings."""
import unittest
from datetime import datetime, timedelta

from completion_evidence import DATE, completed_distribution_evidence, parent_from_completion

FILING = "https://example.test/edgar/data/500/000050026000001/new8k.htm"
OWN, OTHER = "500", "900"


def read(text, filer=OWN, filed=None, candidate="500"):
    if filed is None:  # default: filed three days after the first date in the text
        first = DATE.search(text)
        filed = (datetime.strptime(first.group(0), "%B %d, %Y").date() + timedelta(days=3)).isoformat() if first else "2026-12-01"
    return completed_distribution_evidence(text, FILING, "Item 1.01", candidate_cik=candidate,
                                           filer_cik=filer, filed=filed)


class DistributionDateLabelTests(unittest.TestCase):
    def test_labeled_distribution_date_is_completed(self):
        found = read("On January 2, 2026 (the “Distribution Date”), after the close of trading on an exchange, "
                     "the previously-announced separation (the “Separation”) of Newco Inc. from Oldco Inc. was completed.")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["date"], "2026-01-02")
        self.assertEqual(found[0]["status"], "completed")
        self.assertEqual(found[0]["filing"], FILING)
        self.assertEqual(found[0]["section"], "Item 1.01")
        self.assertTrue(found[0]["candidate_link_verified"])

    def test_label_with_became_effective(self):
        found = read("On July 1, 2026 (the “Distribution Date”), at 12:01 a.m. New York City time, the "
                     "previously-announced separation of Newco Inc. from Oldco Inc. became effective.")
        self.assertEqual([item["date"] for item in found], ["2026-07-01"])

    def test_straight_quotes_also_match(self):
        found = read('On March 3, 2026 (the "Distribution Date"), the previously announced separation of Newco was completed.')
        self.assertEqual(len(found), 1)


class CompletedSpinoffTests(unittest.TestCase):
    def test_completed_its_spin_off(self):
        found = read("On June 1, 2026, Newco Holding Company, Inc. completed its spin-off from Oldco Corporation "
                     "into a new, publicly traded company (the “Spin-Off”).")
        self.assertEqual([item["date"] for item in found], ["2026-06-01"])

    def test_effective_time_sentence(self):
        found = read("At 12:03 a.m., New York City time, on October 1, 2026 (the “Effective Time”), Oldco completed "
                     "its previously announced separation into two independent, publicly traded companies.")
        self.assertEqual([item["date"] for item in found], ["2026-10-01"])


class RejectedTextTests(unittest.TestCase):
    def test_expected_wording_is_not_completed(self):
        for sentence in (
            "The Distribution is expected to be completed on October 1, 2026.",
            "The spin-off will be completed on October 1, 2026.",
            "On July 30, 2026, we announced the spin-off is currently expected to be consummated on October 1, 2026.",
            "The separation is subject to conditions and may be completed on October 1, 2026.",
        ):
            self.assertEqual(read(sentence), [], sentence)

    def test_two_dates_in_one_sentence_are_ambiguous(self):
        self.assertEqual(read("On January 2, 2026 (the “Distribution Date”), the separation that was announced on "
                              "September 1, 2025 was completed."), [])

    def test_no_date_means_no_evidence(self):
        self.assertEqual(read("The separation was completed."), [])

    def test_negated_or_terminated_is_not_evidence(self):
        self.assertEqual(read("On January 2, 2026 the spin-off was not completed."), [])
        self.assertEqual(read("On January 2, 2026 the board terminated the spin-off, which was completed in part."), [])

    def test_future_date_after_filing_is_rejected(self):
        self.assertEqual(read("On December 1, 2026 (the “Distribution Date”), the separation was completed.",
                              filed="2026-02-10"), [])

    def test_unrelated_completion_is_not_a_distribution(self):
        self.assertEqual(read("On March 3, 2026, the company completed an acquisition of a supplier."), [])

    def test_missing_filing_or_section_raises(self):
        with self.assertRaises(ValueError):
            completed_distribution_evidence("x", "", "Item 1.01", candidate_cik="1", filer_cik="1", filed="2026-01-01")
        with self.assertRaises(ValueError):
            completed_distribution_evidence("x", FILING, "", candidate_cik="1", filer_cik="1", filed="2026-01-01")


class LinkTests(unittest.TestCase):
    TEXT = "On January 2, 2026 (the “Distribution Date”), the separation of Newco Inc. from Oldco Inc. was completed."

    def test_filing_under_another_cik_is_not_linked(self):
        found = read(self.TEXT, filer=OTHER)
        self.assertEqual(len(found), 1)
        self.assertFalse(found[0]["candidate_link_verified"])

    def test_leading_zeros_in_ciks_are_ignored(self):
        found = read(self.TEXT, filer="0000000500", candidate="500")
        self.assertTrue(found[0]["candidate_link_verified"])

    def test_repeated_sentences_are_returned_once(self):
        found = read(self.TEXT + " " + self.TEXT)
        self.assertEqual(len(found), 1)


class ParentTests(unittest.TestCase):
    def test_from_pattern(self):
        self.assertEqual(parent_from_completion(
            "the previously-announced separation of Newco Inc. from Oldco Inc. became effective."), "Oldco Inc.")

    def test_spin_off_from_pattern(self):
        self.assertEqual(parent_from_completion(
            "Newco Holding Company, Inc. completed its spin-off from Oldco Corporation, a Delaware corporation, into a new company."),
            "Oldco Corporation")

    def test_completed_its_separation_pattern(self):
        self.assertEqual(parent_from_completion(
            "Oldco, Inc. (“Oldco”) completed its previously announced separation into two independent companies."),
            "Oldco, Inc.")

    def test_no_parent_returns_none(self):
        self.assertIsNone(parent_from_completion("The separation was completed."))


class RealWorldShapeTests(unittest.TestCase):
    """Shapes seen in real 8-Ks, rewritten with made-up names."""

    def test_record_date_is_not_a_distribution_date(self):
        self.assertEqual(read("The Separation was effected through a pro rata distribution of all of the outstanding "
                              "shares of Newco to holders of Oldco common stock as of the close of business on "
                              "November 24, 2026 (the “Record Date”), which was completed.", filed="2026-12-01"), [])
        self.assertEqual(read("The distribution was completed to holders of record on November 24, 2026."), [])

    def test_old_history_date_is_rejected(self):
        self.assertEqual(read("On June 1, 2019, Oldco became independent through the completed separation of its business.",
                              filed="2026-12-01"), [])

    def test_date_must_be_within_ten_days_before_filing(self):
        text = "On November 20, 2026 (the “Distribution Date”), the separation of Newco from Oldco was completed."
        self.assertEqual(len(read(text, filed="2026-11-30")), 1)
        self.assertEqual(read(text, filed="2026-12-01"), [])

    def test_parent_name_stops_before_sentence_words(self):
        self.assertEqual(parent_from_completion(
            "Completion of Separation of Newco from Oldco On January 2, 2026 (the “Distribution Date”), x."), "Oldco")

    def test_very_long_unbroken_text_is_rejected(self):
        blob = ("Contacts: Media Investor Relations " * 40) + "the separation of Newco from Oldco was completed on March 5, 2026."
        self.assertEqual(read(blob, filed="2026-03-06"), [])

    def test_parent_with_completed_the_distribution(self):
        self.assertEqual(parent_from_completion(
            "On April 1, 2026 (the “Distribution Date”), Aptiv PLC (“Aptiv”) completed the previously announced "
            "distribution of all of the ordinary shares of Newco Limited to holders."), "Aptiv PLC")

    def test_parent_with_effected_the_distribution(self):
        self.assertEqual(parent_from_completion(
            "On October 26, 2026, Oldco, Inc. effected the distribution of all shares of Newco Corp."), "Oldco, Inc.")

    def test_parent_with_long_formerly_parenthetical(self):
        self.assertEqual(parent_from_completion(
            "On October 26, 2026, Oldco Corp. (formerly Old Holdings Corp. and referred herein as “Old Co”) effected "
            "the distribution of all shares of Newco Corp."), "Oldco Corp.")


if __name__ == "__main__":
    unittest.main()
