import unittest
from unittest.mock import Mock

from matchsieve.intelligence import fixture_market_readiness


class FixtureMarketReadinessTests(unittest.TestCase):
    def test_assesses_only_three_market_families_and_flags_other_markets(self):
        repo = Mock()
        repo.get_fixture.return_value = {
            "id": 7,
            "competition": "Test League",
            "home_team": "Home FC",
            "away_team": "Away FC",
            "kickoff_utc": "2026-11-30T16:00:00Z",
            "status": "scheduled",
        }
        repo.observations.return_value = {
            "home_score": [{"value": 1}],
            "away_score": [{"value": 0}],
        }
        result = fixture_market_readiness(
            repo, 7, ["MATCH_GOALS", "BTTS", "TEAM_GOALS", "CORNERS_TOTAL"]
        )
        self.assertEqual(result["markets_discovered"], 4)
        self.assertEqual(result["in_scope_markets"], 3)
        self.assertEqual(result["out_of_scope_markets"], 1)
        corners = next(m for m in result["markets"] if m["market_code"] == "CORNERS_TOTAL")
        self.assertEqual(corners["status"], "OUT_OF_SCOPE")

    def test_missing_fixture_fails_closed(self):
        repo = Mock()
        repo.get_fixture.return_value = None
        with self.assertRaisesRegex(ValueError, "not found"):
            fixture_market_readiness(repo, 404, ["MATCH_GOALS"])


if __name__ == "__main__":
    unittest.main()
