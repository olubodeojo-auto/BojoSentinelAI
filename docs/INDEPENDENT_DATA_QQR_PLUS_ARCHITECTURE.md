# MatchSieve 1.0 — Focused Independent Core

Status: active implementation scope, 2026-11-29  
Branch: `data-qqr-plus-independent-core`

## Locked market scope

The only supported MatchSieve 1.0 market families are:
1. Over/Under Match Goals (`MATCH_GOALS`)
2. Both Teams To Score Yes/No (`BTTS`)
3. Home/Away Team Goals Over/Under (`TEAM_GOALS`)

1X2 and Double Chance are Phase 2. Corners and other match statistics are later-phase work after reliable match-level statistics exist. Player props are later-phase work after appearances, minutes, lineups and event records are dependable. Historical source captures may be retained, but unsupported markets must be rejected by the 1.0 research path.

## Shared data foundation

The three families share canonical completed-match score records:
- fixture, competition, season, kickoff and venue;
- home and away team identities;
- full-time home and away scores;
- source snapshot, capture time, source reference and payload hash;
- conflict and verification metadata.

The system derives total goals, each team's goals for/against, BTTS, clean sheets, failed-to-score and exact half-goal-line outcomes from those records. Home-team recent history and away-team recent history remain separate samples. H2H remains separate context and is never silently pooled into form.

## Implemented request path

The local research path is:
1. Web UI or CLI submits fixture, market family, selection, line and (for team goals) home/away side.
2. API/CLI validates the request against the three-family market contract.
3. Reporting calls the deterministic analytics evidence builder.
4. The evidence builder reads pasted home/away/H2H histories or repository match results.
5. The same deterministic goal-market calculator produces historical hits, misses, sample size, and observed hit rate for each relevant team sample.
6. The report persists structured request parameters, calculation outputs, source provenance, missing information and Markdown.
7. Saved report history/mobile report serializers return the same calculation evidence.
8. Optional local AI commentary may explain the structured evidence; it does not calculate or override it.

The calculator deliberately rejects whole-number and quarter-goal lines in this version. Those require explicit push/Asian settlement treatment. It accepts positive half-goal lines such as 0.5, 1.5, 2.5 and 3.5.

## Evidence and abstention rules

- Only match-level score rows feed the calculations.
- Missing or invalid scores are excluded and counted, never converted to zero.
- Home and away samples are reported separately; they are not merged into an artificial combined sample.
- A hit rate is a historical frequency, not a calibrated probability or forecast.
- H2H is contextual and kept separate.
- The report remains a draft for human review; source quality, current team news, lineup status and actual market availability still need review.
- No forced selections or guaranteed-outcome claims.

## Out of scope

- 1X2 and Double Chance: Phase 2.
- Corners and other match-level statistics: later phase.
- Player props: later phase.

Do not remove archived records solely because their statistics relate to deferred markets. Do not advertise or answer deferred markets as supported.

## Release gates still outstanding

- Run the full unit and API regression suite in a real checkout/CI environment.
- Verify the web UI parameter controls and all three API requests end-to-end.
- Add gold-standard fixtures from real, permitted source captures and reconcile source conflicts.
- Integrate explicit score-conflict exclusion/reconciliation into every historical calculation.
- Validate exact supported half-goal lines and edge cases against independently computed expected results.
- Verify the report/mobile-history round trip.
- Test customer question answering against the deterministic calculation path.
- Confirm LLM-off mode and source provenance/abstention under sparse or contradictory data.

This feature branch is not a production release. No production branch or live deployment is changed by this work.
