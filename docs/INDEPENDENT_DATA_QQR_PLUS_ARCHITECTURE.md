# MatchSieve 1.0 — Focused Independent Core

Status: active build scope, 2026-11-29  
Branch: `data-qqr-plus-independent-core`  
Base: `main`

## 1. Locked market scope

MatchSieve 1.0 will build and validate only these three related market families:

| Market | Active decision | Shared data foundation |
|---|---|---|
| Over/Under Goals | Build now | Match-level home and away scores |
| BTTS | Build now | Same match-level home and away scores |
| Team Goals | Build now | Same scores, interpreted from each team's perspective |

All other markets are out of scope for the 1.0 analysis and customer-answering pipeline:
- 1X2 and Double Chance: Phase 2, after outcome-probability modelling and evaluation.
- Corners and other match statistics: later phase, only when reliable match-level histories and coverage are available.
- Player props: later phase, after player appearances, minutes, lineups and event records are dependable.

This is a scope reduction, not a data-destruction instruction. Preserve permitted historical source captures and unknown fields. Do not build, advertise or answer out-of-scope markets as if they were supported.

## 2. Product rule

The deterministic MatchSieve Core is the authority. AI is optional and may help interpret a question or phrase a verified answer. AI must not invent source facts, market availability, calculations, sample sizes or evidence quality. Core ingestion, calculations, QQR and answer policies must work with the LLM switched off.

## 3. Shared data foundation

The first complete data path is based on completed match results:
- fixture identity, competition, season, kickoff and venue;
- home team, away team, home score and away score;
- source identity, source reference/URL, capture timestamp and raw payload hash;
- result status and data-quality state.

From those scores, MatchSieve can deterministically derive:
- total match goals;
- goals scored and conceded by each team;
- BTTS Yes/No;
- clean sheets and failed-to-score;
- exact Over/Under line outcomes;
- home/away venue splits;
- recent form and head-to-head summaries.

Averages do not replace match-level records. An exact line hit rate must show its numerator, denominator, date window, sample and missing records. Missing values are not zero.

## 4. Build sequence

1. Audit and stabilize fixture/result ingestion and source provenance.
2. Normalize and validate score records; reject malformed or ambiguous records.
3. Build one shared score-history query layer for home form, away form, venue splits and H2H without mixing scopes.
4. Build deterministic calculators for match-goal lines, BTTS and team-goal lines.
5. Add sample-size, freshness, source-quality, conflict and abstention gates.
6. Integrate the same calculators into QQR reports, API, CLI and customer question answering.
7. Add golden fixtures and regression tests for every supported line and edge case.
8. Run the customer question benchmark against the actual working system; report measured outcomes, not desk estimates.

## 5. Market discovery

Discover the actual markets offered for the fixture and source/bookmaker. Store the exact market label, period, line, selection, price, bookmaker, status, source and captured-at time where permitted. A taxonomy is not proof that a bookmaker offers a market. Out-of-scope markets may be archived but must be flagged as out of scope for 1.0.

## 6. QQR requirements

For every supported market, the research output must show:
- the exact market and line being assessed;
- supporting evidence and counter-evidence;
- home and away team samples separately;
- H2H as a separate context, not silently mixed into team form;
- sample sizes, source provenance, capture time and missingness;
- relevant venue splits and team news when verified;
- limitations, uncertainty and a clear abstention when evidence is insufficient.

No forced selections. No guaranteed-win, risk-free or fixed-profit claims.

## 7. Existing implementation boundaries

The repository already has a SQLite archive, source snapshots, field observations, fixture/result retrieval, a manual clipboard importer for home history, away history and H2H, and an analytics module with some goals and BTTS calculations. Those pieces are foundations, not proof that the full three-market pipeline is complete.

The market registry/readiness service is an additive component until it is integrated into the actual research, reporting and customer-answer paths. Do not describe it as fully wired or production-ready. Supabase and Cloudflare infrastructure are not assumed to be configured by this branch.

## 8. Release gates

MatchSieve 1.0 is not complete until:
- score imports are validated, idempotent and source-attributed;
- home, away, venue and H2H histories remain correctly separated;
- all three market families calculate exact lines from match-level records;
- every displayed number has reproducible inputs and sample size;
- missing, stale, conflicting and insufficient data are visible;
- the QQR and customer answer paths use the same deterministic calculations;
- model-off mode works;
- golden tests and the full regression suite pass;
- out-of-scope markets are explicitly declined rather than guessed.
