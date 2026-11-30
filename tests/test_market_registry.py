import unittest

from matchsieve.market_registry import (
    SPECS,
    assess_fixture_markets,
    assess_market_coverage,
    list_market_specs,
)


class MarketRegistryTests(unittest.TestCase):
    def test_active_catalog_contains_exactly_three_market_families(self):
        codes = [item["code"] for item in list_market_specs()]
        self.assertEqual(codes, ["MATCH_GOALS", "BTTS", "TEAM_GOALS"])
        self.assertEqual(len(SPECS), 3)

    def test_all_three_markets_share_match_score_dependencies(self):
        for spec in SPECS:
            self.assertEqual(spec.required_fields, ("home_score", "away_score"))

    def test_corners_and_result_markets_are_out_of_scope(self):
        for code in ("CORNERS_TOTAL", "RESULT_1X2", "DOUBLE_CHANCE"):
            result = assess_market_coverage(code, {"home_score", "away_score"})
            self.assertEqual(result["status"], "OUT_OF_SCOPE")
            self.assertFalse(result["in_scope"])
            self.assertFalse(result["answerable"])

    def test_missing_scores_are_not_treated_as_zero(self):
        result = assess_market_coverage("MATCH_GOALS", set())
        self.assertEqual(result["status"], "MISSING_REQUIRED_EVIDENCE")
        self.assertEqual(
            result["missing_required_fields"], ["home_score", "away_score"]
        )

    def test_present_fields_without_history_do_not_pass_readiness(self):
        result = assess_market_coverage(
            "BTTS", {"home_score", "away_score"}
        )
        self.assertEqual(result["status"], "HISTORY_NOT_VERIFIED")
        self.assertFalse(result["answerable"])

    def test_history_below_minimum_is_not_ready(self):
        result = assess_market_coverage(
            "TEAM_GOALS",
            {"home_score", "away_score"},
            sample_sizes={"home_score": 6, "away_score": 6},
        )
        self.assertEqual(result["status"], "INSUFFICIENT_HISTORY")
        self.assertEqual(result["observed_history_minimum"], 6)

    def test_only_discovered_markets_are_assessed(self):
        result = assess_fixture_markets(
            ["MATCH_GOALS", "BTTS", "CORNERS_TOTAL"],
            {"home_score", "away_score"},
            {"home_score": 12, "away_score": 12},
        )
        self.assertEqual(result["markets_discovered"], 3)
        self.assertEqual(result["in_scope_markets"], 2)
        self.assertEqual(result["out_of_scope_markets"], 1)


if __name__ == "__main__":
    unittest.main()
