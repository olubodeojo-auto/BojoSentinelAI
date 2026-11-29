# Data QQR Plus branch implementation status

Branch: `data-qqr-plus-independent-core`  
Base branch: `main`  
Date: 2026-11-29

## Delivered in this branch

- `matchsieve/market_registry.py`: model-independent market taxonomy and required/useful evidence dependencies for 27 market families/codes. It assesses discovered markets only; it never assumes every market is offered.
- `matchsieve/intelligence.py`: fixture-level readiness service that reads the existing repository fixture and observation records and applies the registry.
- `tests/test_market_registry.py` and `tests/test_fixture_market_readiness.py`: deterministic unit tests authored for adaptive market readiness, unknown market handling, missing evidence and sample-size gates.
- `docs/INDEPENDENT_DATA_QQR_PLUS_ARCHITECTURE.md`: end-to-end target architecture, data contracts, ingestion and QQR workflow, quality rules and acceptance gates.
- `evaluation/customer_question_benchmark_v1.json`: 513 exact-string-unique customer questions across 22 categories, with intent and answer policy.

## Not yet delivered / not to be represented as complete

- The new service is additive and is not yet wired into the local webserver, mobile API, UI, CLI or report-generation pipeline.
- The current SQLite schema does not yet persist a complete bookmaker market catalogue, market selections/odds snapshots, player appearances/events, lineup history, referee statistics or the full match-stat event model.
- The current clipboard importer still guarantees match-result histories (home, away and H2H); the broader clipboard sections described in the architecture are a target, not implemented functionality.
- The benchmark has been authored but has not been run against a frozen Lecce–Atalanta archive or a live customer agent. It has no measured pass/partial/abstain rates yet.
- Tests have been authored but have not been executed in this environment. No CI result is claimed.
- No Cloudflare R2, D1, Workers, Queues, AI Search or production deployment has been configured by this branch.
- No live provider collection or market scraping has been performed.

## Merge and release rule

Do not merge to `main` or deploy from this branch until:
1. the registry is integrated into the actual intake, research and API paths;
2. typed stat observations and raw capture retention are implemented with migrations;
3. the clipboard importer is extended and tested against real, permitted sample layouts;
4. market inventory and exact-line calculations have golden tests;
5. the 513-question benchmark is run against frozen fixtures and every answer is checked for provenance, correctness and abstention;
6. the full test suite passes and regression evidence is attached.

This status file intentionally distinguishes code authored from code integrated, tested, connected and deployed.
