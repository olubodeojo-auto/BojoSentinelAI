import unittest
from matchsieve.market_registry import assess_fixture_markets, assess_market_coverage, list_market_specs

class MarketRegistryTests(unittest.TestCase):
    def test_catalog_contains_distinct_market_codes(self):
        specs=list_market_specs()
        codes=[item["code"] for item in specs]
        self.assertEqual(len(codes),len(set(codes)))
        self.assertGreaterEqual(len(codes),20)

    def test_missing_competition_stats_are_not_treated_as_zero(self):
        result=assess_market_coverage("CORNERS_TOTAL",{"home_score","away_score"})
        self.assertEqual(result["status"],"MISSING_REQUIRED_EVIDENCE")
        self.assertFalse(result["answerable"])
        self.assertIn("home_corners",result["missing_required_fields"])

    def test_fixture_only_assesses_discovered_markets(self):
        result=assess_fixture_markets(["RESULT_1X2","CORNERS_TOTAL"],{"home_score","away_score"})
        self.assertEqual(result["markets_discovered"],2)
        self.assertEqual(result["not_ready"],2)
        self.assertIn("No market is assumed",result["policy"])

    def test_unknown_market_is_preserved_for_mapping(self):
        result=assess_market_coverage("SPECIAL_MARKET_999",set())
        self.assertEqual(result["status"],"UNMAPPED_MARKET")
        self.assertFalse(result["answerable"])

    def test_sample_size_is_explicit(self):
        result=assess_market_coverage("RESULT_1X2",{"home_score","away_score"},sample_sizes={"home_score":4,"away_score":4})
        self.assertEqual(result["status"],"INSUFFICIENT_HISTORY")

if __name__ == "__main__":
    unittest.main()
