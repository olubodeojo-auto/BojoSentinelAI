# MatchSieve 1.0 focused-scope implementation status

Branch: `data-qqr-plus-independent-core`  
Date: 2026-11-29

## Scope decision

Active markets are exactly:
1. Over/Under Match Goals
2. Both Teams To Score (BTTS)
3. Home/Away Team Goals

1X2, Double Chance, Corners, other match statistics and player props are outside the 1.0 build. Their permitted raw data may remain archived, but the product must not claim supported analysis for them.

## Work present on this branch

- A narrowed deterministic market registry for the three approved market families.
- A fixture-level readiness helper using the existing repository observation interface.
- Unit tests for the three-family scope, shared score dependencies, out-of-scope handling and evidence gaps.
- This architecture and implementation status document.

## Not yet complete

- The registry/readiness helper is not yet integrated into webserver, API, CLI, QQR report or customer question routes.
- Existing analytics contains some match-goals and BTTS calculations, but Team Goals is not yet a complete, tested market workflow.
- The current clipboard importer guarantees result-history sections (home form, away form and H2H), not a complete all-source ingestion pipeline.
- Exact-line calculations, source reconciliation, provenance display and abstention need end-to-end golden tests across all three families.
- The full test suite has not yet been executed as part of this scope reset.
- No production deployment or main-branch change has been made.

## Completion rule

Do not call MatchSieve 1.0 complete until all three market families run end-to-end from imported, source-attributed match histories through deterministic calculation, QQR, API/customer answer and reproducible evidence trace, with passing regression tests.
