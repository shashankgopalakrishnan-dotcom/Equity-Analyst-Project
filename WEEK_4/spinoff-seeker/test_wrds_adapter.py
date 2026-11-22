import unittest
from wrds_adapter import select_link, valid_observation


class WrdsAdapterTests(unittest.TestCase):
    def test_date_valid_mapping_and_ambiguity(self):
        links = [{"ticker": "AAA", "permno": 10, "sdate": "2025-01-01", "edate": "2025-12-31", "score": 0},
                 {"ticker": "OLD", "permno": 10, "sdate": "2020-01-01", "edate": "2024-12-31", "score": 0}]
        self.assertEqual(select_link(links, 10, "2025-03-01")["ticker"], "AAA")
        links.append({"ticker": "BBB", "permno": 10, "sdate": "2025-01-01", "edate": "2025-12-31", "score": 0})
        self.assertIsNone(select_link(links, 10, "2025-03-01"))

    def test_bad_link_quality_is_not_assumed_good(self):
        links = [{"ticker": "AAA", "permno": 10, "sdate": "2025-01-01", "edate": "2025-12-31", "score": 4}]
        self.assertIsNone(select_link(links, 10, "2025-03-01"))

    def test_observations_cannot_come_from_the_future(self):
        self.assertTrue(valid_observation("2025-03-01", "2025-03-02"))
        self.assertFalse(valid_observation("2025-03-03", "2025-03-02"))
        self.assertFalse(valid_observation(None, "2025-03-02"))


if __name__ == "__main__": unittest.main()
