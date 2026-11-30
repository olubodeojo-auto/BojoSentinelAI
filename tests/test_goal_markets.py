import unittest

from matchsieve.goal_markets import calculate_goal_market


class GoalMarketCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.matches = [
            {"home_score": 2, "away_score": 1},
            {"home_score": 1, "away_score": 1},
            {"home_score": 0, "away_score": 2},
            {"home_score": 3, "away_score": 0},
            {"home_score": 2, "away_score": 2},
        ]

    def test_match_over_under_uses_match_level_total_goals(self):
        result = calculate_goal_market(
            self.matches, market="MATCH_GOALS", selection="OVER", line=2.5
        )
        self.assertEqual((result["hits"], result["misses"], result["sample_size"]), (3, 2, 5))
        self.assertAlmostEqual(result["observed_hit_rate"], 0.6)

    def test_btts_yes_and_no_are_complements(self):
        yes = calculate_goal_market(self.matches, market="BTTS", selection="YES")
        no = calculate_goal_market(self.matches, market="BTTS", selection="NO")
        self.assertEqual(yes["hits"] + no["hits"], 5)
        self.assertEqual(yes["hits"], 3)

    def test_team_goals_uses_selected_teams_score(self):
        home = calculate_goal_market(
            self.matches, market="TEAM_GOALS", selection="OVER", line=1.5, team_side="HOME"
        )
        away = calculate_goal_market(
            self.matches, market="TEAM_GOALS", selection="OVER", line=1.5, team_side="AWAY"
        )
        self.assertEqual(home["hits"], 3)
        self.assertEqual(away["hits"], 2)

    def test_missing_scores_are_reported_not_converted_to_zero(self):
        result = calculate_goal_market(
            self.matches + [{"home_score": None, "away_score": 1}],
            market="MATCH_GOALS", selection="UNDER", line=3.5,
        )
        self.assertEqual(result["matches_missing_or_invalid"], 1)
        self.assertEqual(result["sample_size"], 5)

    def test_rejects_out_of_scope_markets(self):
        with self.assertRaisesRegex(ValueError, "Unsupported"):
            calculate_goal_market(self.matches, market="CORNERS", selection="OVER", line=8.5)

    def test_rejects_integer_and_quarter_lines_until_settlement_is_implemented(self):
        for line in (2, 2.25, 2.75):
            with self.subTest(line=line), self.assertRaises(ValueError):
                calculate_goal_market(
                    self.matches, market="MATCH_GOALS", selection="OVER", line=line
                )

    def test_requires_team_side_for_team_goals(self):
        with self.assertRaisesRegex(ValueError, "team_side"):
            calculate_goal_market(
                self.matches, market="TEAM_GOALS", selection="OVER", line=0.5
            )


if __name__ == "__main__":
    unittest.main()
