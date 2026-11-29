# Independent Data QQR Plus Core — Architecture and Build Contract

Status: implementation branch proposal, 2026-11-29  
Branch: `data-qqr-plus-independent-core`  
Base: `main`  
Scope: make MatchSieve's research, ingestion, knowledge and answer path independent of any LLM.

## 1. Product rule

MatchSieve Core is the authority. Models are optional interpreters and copy assistants. The system must ingest, normalize, validate, calculate, query, report and explain without a model. A model may phrase a response, but may not create missing facts, invent a market, upgrade evidence quality or override deterministic calculations.

## 2. Competition-adaptive market discovery

Never assume that a fixture has 55 markets. Discover the market catalogue for the actual fixture and bookmaker/source, then persist the exact market identity, period, line, selection, price, bookmaker, captured-at timestamp, source and status. The count is a result, not a target. Markets may be absent, suspended, unavailable or inaccessible.

The dependency registry maps a discovered market to required and useful evidence fields. It does not assert that the market is offered. A fixture with only 1X2, double chance and goals markets gets only those workflows. A fixture with corners but no fouls gets corners research and no fabricated foul research. An unmapped market is preserved as discovered and flagged for taxonomy review.

## 3. Data layers

1. **Immutable source captures**: exact permitted pasted text, uploaded files, provider responses, URL, source label, capture time, content hash, parser version and operator. Retain original bytes/text; never overwrite a prior capture.
2. **Canonical facts**: fixture identity, team, competition, season, result, event/stat observation, player appearance, lineup, referee and odds observation. Every fact links to one or more source-capture IDs.
3. **Derived evidence**: rolling form, venue splits, H2H, hit rates, averages, distributions, xG summaries and model outputs. Store formula/version, input observation IDs, sample size and generated time.
4. **Research artefacts**: Data QQR Plus dossier, standard QQR report, source reconciliation and quality decisions, all versioned.
5. **Answer traces**: question intent, query plan, records used, calculation IDs, answer, citations, abstention reason and software version.

SQLite remains the current local source of truth. The existing `knowledge-base/*.md` indexes are navigation artefacts, not the fact store. A future Cloudflare deployment can place immutable source/document objects in R2, searchable metadata and canonical rows in D1, background ingestion in Queues/Workflows, and a Worker API in front. AI Search/vector retrieval may retrieve explanatory documents, never serve as the numeric source of truth.

## 4. Import workflow

Manual clipboard import must support separate sections for:
- fixture header and competition/kickoff/venue;
- home team last matches;
- away team last matches;
- head-to-head;
- team statistics;
- match statistics;
- player statistics and player props;
- lineups, injuries and suspensions;
- referee profile;
- bookmaker market catalogue and prices, only where use is permitted.

Every parser returns structured rows, unparsed lines, warnings, conflicts, confidence and coverage. Human review is required for ambiguous mappings. Do not discard unknown columns: preserve them as raw source fields and attach the capture to the fixture. Distinguish a missing field, explicit zero, not applicable, unavailable, not collected and parser failure.

The existing importer currently parses result histories and persists a bundle. It is a useful foundation, not proof that all event/stat/player tables above are implemented. Extend it with additive typed observations and regression fixtures rather than replacing it.

## 5. Source and evidence quality

Each observation must include: fixture/team/player scope, field, value, unit, period, source ID, source URL/reference, captured time, source event time if known, parser/version, quality state, and conflict group. Reconcile multiple sources without averaging incompatible windows. Retain competing values and explain the scope difference.

Quality states: `verified`, `corroborated`, `single_source`, `unverified`, `conflicted`, `stale`, `rejected`. Synthetic timestamps and synthetic/demo records cannot become verified. Zero is valid only when explicitly observed.

## 6. Query engine: not an LLM-first design

Route questions into deterministic intents:
- fixture facts and match status;
- result/form/H2H;
- threshold hit-rate and distributions;
- exact market/line/selection;
- team/player/referee statistics;
- odds snapshot and movement;
- source conflict and freshness;
- QQR report explanation;
- comparisons and custom aggregations.

The router extracts entities and parameters; SQL/repository functions retrieve exact facts; calculators compute derived values; a policy gate checks sample size, provenance, freshness and scope; a response renderer formats the answer. A model can optionally paraphrase only the verified answer packet. Unsupported requests return an explicit gap and collection instruction.

## 7. Exact-line calculation rule

Averages cannot answer “how often did this team have 5+ corners?” A line hit rate requires match-level observations for the relevant metric, scope and sample window. For a line L, calculate over/under counts from the exact observation set; state numerator, denominator, push treatment, missing matches and date window. Never infer event totals from season averages or team averages.

## 8. QQR workflow

1. Resolve fixture and cutoff.
2. Discover actual markets.
3. Preserve exact market rows and prices.
4. Map each market to evidence dependencies.
5. Collect available match-level history and context.
6. Parse and retain raw capture.
7. Normalize to canonical schema.
8. Run data-quality, duplicate and conflict checks.
9. Calculate market-specific evidence and distributions.
10. Apply the Master QQR research protocol: supporting evidence, counter-evidence, sample size, home/away, H2H, team news, uncertainty, odds/implied probability only where verified.
11. Apply abstention gate.
12. Produce Data QQR Plus dossier and concise standard QQR report.
13. Save both plus answerable-question coverage.
14. Keep a reproducible trace of every displayed number.

## 9. Competition profiles

Competition profiles are learned from actual archive coverage, not hard-coded assumptions. Track field availability by competition, season, source and date. Report coverage such as “corners: 14/20 matches; fouls: 0/20; cards: 20/20.” A league without corners data must not inherit another league's corners patterns unless a clearly labelled cross-league prior is explicitly used and validated.

## 10. Acceptance gates

- Market count and exact rows reconcile to the source capture.
- Every discovered market is mapped or explicitly unmapped.
- Every market gets a dependency and coverage assessment.
- Every fact shown to a user has source and capture timestamp.
- Every calculated value has a formula/version and sample size.
- No missing value is represented as zero.
- Exact line hit rates use match-level observations only.
- Duplicate imports are idempotent; changed source captures remain archived.
- Conflicts are visible and not silently averaged.
- Paste import supports all approved sections and reports unparsed content.
- The same query returns the same calculation from the same versioned evidence.
- Model-off mode passes all core tests.
- Customer question benchmark has unique prompts, expected intent, required fields, answer policy and golden expected outcome.
- Unsupported questions abstain accurately.

## 11. Important existing implementation gaps to close

The current main branch contains SQLite, provenance snapshots, field observations, paste history import, indexes and provider adapters. The documented paste importer currently guarantees result histories (home, away, H2H), not a complete all-statistics/player/odds ingestion system. The current analytics module has a small market set focused on goals/result, while the legacy QQR agent has a different smaller market allowlist. This split must be removed by routing all market research through one canonical registry.

The current README also says Supabase has no migrated schema and the local SQLite archive is the initial workflow. Do not silently switch databases or claim Cloudflare infrastructure is provisioned. Cloudflare is a target deployment architecture, not an existing configured service.

## 12. RPS analogy

Carry forward the architectural lesson, not the trading logic: core responsibility belongs to the deterministic product engine; the external AI companion is optional and isolated. MatchSieve must not depend on an LLM connection for core research, just as RPS's execution path must not depend on LYNX-RPS being available.
