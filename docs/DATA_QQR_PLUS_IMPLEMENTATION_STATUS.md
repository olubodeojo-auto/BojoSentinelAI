# MatchSieve 1.0 focused-scope implementation status

Branch: `data-qqr-plus-independent-core`  
Updated: 2026-11-29

## Scope

Only three active market families:
- `MATCH_GOALS`: Over/Under match goals.
- `BTTS`: Yes/No.
- `TEAM_GOALS`: Home/Away team goals Over/Under.

1X2 and Double Chance are Phase 2. Corners and other match statistics and player props are deferred. Permitted source data may remain archived but is not supported by the 1.0 analysis pipeline.

## Wiring authored on this branch

- Replaced the broad market catalogue with the three-family contract.
- Added request validation for selection, half-goal line and team side.
- Connected the deterministic calculator to the analytics evidence builder.
- Connected analytics to report generation and persisted request/calculation details.
- Connected the web API market catalogue, research request and mobile report serialization.
- Updated the local web UI to select one of the three families and provide the required selection/line/team side.
- Updated CLI research options and the QQR research agent's active-market allowlist.
- Added integration/API regression tests for the three-family scope and research path.
- Kept legacy goal-market request aliases as compatibility inputs; they resolve into one of the three families and are not shown as separate market families.

## Important implementation limits

- Calculator accepts positive half-goal lines only. Whole-number and quarter-goal settlement is rejected rather than guessed.
- Match-goal and BTTS evidence is calculated separately on the home team's recent-match sample and away team's recent-match sample; samples are not pooled.
- Team-goal calculation uses the selected team's goals-for perspective.
- Hit rates are observed historical frequencies, not probabilities or predictions.
- Existing manual clipboard import remains the source path for 35-row home form, away form and H2H sections; provider permission and coverage are not implied.
- Score-conflict reconciliation/exclusion still needs to be integrated into historical calculation queries.
- Customer natural-language question routing is not yet connected to these report parameters.
- The full test suite has not been executed in this environment. New and updated tests are authored, not yet verified as passing.
- No production deployment or main-branch change has been made.

## Completion criteria

Do not call 1.0 complete until the suite passes, the web/CLI/API/report/mobile round trip is verified, score conflicts are handled, gold-standard real-source fixtures pass, and customer questions use the same deterministic calculation path with transparent abstention.
