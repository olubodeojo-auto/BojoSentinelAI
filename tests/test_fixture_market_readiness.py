import unittest
from unittest.mock import Mock
from matchsieve.intelligence import fixture_market_readiness

class FixtureMarketReadinessTests(unittest.TestCase):
    def test_adapts_to_only_markets_discovered_for_fixture(self):
        repo=Mock()
        repo.get_fixture.return_value={"id":7,"competition":"Egyptian Premier League","home_team":"Team A","away_team":"Team B","kickoff_utc":"2026-11-30T16:00:00Z","status":"scheduled"}
        repo.observations.return_value={"home_form":[{"value":[]}]}
        result=fixture_market_readiness(repo,7,["RESULT_1X2","CORNERS_TOTAL"])
        self.assertEqual(result["markets_discovered"],2)
        self.assertEqual([m["market_code"] for m in result["markets"]],["RESULT_1X2","CORNERS_TOTAL"])
        corners=next(m for m in result["markets"] if m["market_code"]=="CORNERS_TOTAL")
        self.assertFalse(corners["answerable"])
        self.assertEqual(corners["status"],"MISSING_REQUIRED_EVIDENCE")

    def test_missing_fixture_fails_closed(self):
        repo=Mock()
        repo.get_fixture.return_value=None
        with self.assertRaisesRegex(ValueError,"not found"):
            fixture_market_readiness(repo,404,["RESULT_1X2"])

if __name__=="__main__":
    unittest.main()
