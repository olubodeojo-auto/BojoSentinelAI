import tempfile
import unittest
from pathlib import Path

from matchsieve.analytics import MARKETS, build_evidence
from matchsieve.db import initialize
from matchsieve.repository import Repository
from matchsieve.reporting import generate_report


class GoalMarketResearchIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="matchsieve-goals-")
        self.repo = Repository(Path(self.temp.name) / "research.sqlite3")
        initialize(self.repo.db_path)
        self.fixture_id = self.repo.add_fixture({
            "competition": "Integration League",
            "kickoff_utc": "2026-11-30T18:00:00Z",
            "home_team": "North FC",
            "away_team": "South FC",
            "status": "scheduled",
            "source_key": "manual_test",
            "source_ref": "fixture:test",
        }, source_key="manual_test", source_ref="fixture:test", raw_payload={"fixture": "test"})
        scores = [(2, 1), (1, 1), (0, 2), (3, 0), (2, 2), (1, 0)]
        for index, (home_score, away_score) in enumerate(scores):
            day = 1 + index
            self.repo.add_fixture({
                "competition": "Integration League",
                "kickoff_utc": f"2026-11-{day:02d}T15:00:00Z",
                "home_team": "North FC" if index % 2 == 0 else f"Opponent {index}",
                "away_team": f"Opponent {index}" if index % 2 == 0 else "North FC",
                "home_score": home_score if index % 2 == 0 else away_score,
                "away_score": away_score if index % 2 == 0 else home_score,
                "status": "finished",
                "source_key": "manual_test",
                "source_ref": f"result:north:{index}",
            }, source_key="manual_test", source_ref=f"result:north:{index}",
               raw_payload={"score": [home_score, away_score]})
            self.repo.add_fixture({
                "competition": "Integration League",
                "kickoff_utc": f"2026-10-{20 + day:02d}T15:00:00Z",
                "home_team": f"Opponent B{index}",
                "away_team": "South FC",
                "home_score": away_score,
                "away_score": home_score,
                "status": "finished",
                "source_key": "manual_test",
                "source_ref": f"result:south:{index}",
            }, source_key="manual_test", source_ref=f"result:south:{index}",
               raw_payload={"score": [away_score, home_score]})

    def tearDown(self):
        self.temp.cleanup()

    def test_market_catalogue_is_exactly_three_families(self):
        self.assertEqual(list(MARKETS), ["MATCH_GOALS", "BTTS", "TEAM_GOALS"])

    def test_match_goals_family_runs_through_evidence_builder(self):
        evidence = build_evidence(
            self.repo, self.fixture_id, "MATCH_GOALS", selection="OVER", line=2.5
        )
        self.assertEqual(evidence["market"]["family"], "MATCH_GOALS")
        self.assertEqual(evidence["market_analysis"]["home"]["sample_size"], 6)
        self.assertEqual(evidence["market_analysis"]["away"]["sample_size"], 6)
        self.assertEqual(evidence["market_analysis"]["home"]["matches_scored"], 6)

    def test_btts_yes_and_no_use_same_stored_scores(self):
        yes = build_evidence(self.repo, self.fixture_id, "BTTS", selection="YES")
        no = build_evidence(self.repo, self.fixture_id, "BTTS", selection="NO")
        self.assertEqual(
            yes["market_analysis"]["home"]["hits"] + no["market_analysis"]["home"]["hits"],
            6,
        )

    def test_team_goals_uses_selected_team_perspective(self):
        evidence = build_evidence(
            self.repo, self.fixture_id, "TEAM_GOALS",
            selection="OVER", line=1.5, team_side="HOME",
        )
        self.assertIn("selected_team", evidence["market_analysis"])
        self.assertEqual(evidence["market_analysis"]["selected_team"]["sample_size"], 6)

    def test_out_of_scope_market_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            build_evidence(self.repo, self.fixture_id, "CORNERS")

    def test_report_persists_market_parameters_and_calculation(self):
        result = generate_report(
            self.fixture_id, "TEAM_GOALS", self.repo,
            selection="UNDER", line=1.5, team_side="AWAY",
            reports_dir=Path(self.temp.name) / "reports",
        )
        self.assertIn("Deterministic market calculation", result["markdown"])
        self.assertEqual(result["report"]["market_request"]["team_side"], "AWAY")
        self.assertTrue(Path(result["path"]).is_file())


if __name__ == "__main__":
    unittest.main()
