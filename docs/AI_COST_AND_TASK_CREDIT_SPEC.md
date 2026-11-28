# MatchSieve / NinetyIQ — AI cost, task-credit and agent-control specification

**Status:** Initial engineering policy proposal; not production billing configuration.  
**Date:** 2026-11-28  
**Customer brand:** NinetyIQ (working name; clearance pending).  
**Research engine:** MatchSieve. **Private methodology:** QQR.

## 1. Revenue is not AI budget

At 1,000 customers paying $7.99, gross receipts are $7,990 for the subscription period. That is before payment processing, refunds, taxes, data licences, hosting, support, marketing and margin.

| AI cost allocation | Total AI budget for 1,000 x $7.99 | Per subscriber |
|---:|---:|---:|
| 1% of gross | $79.90 | $0.0799 |
| 2% | $159.80 | $0.1598 |
| 3% | $239.70 | $0.2397 |
| 5% | $399.50 | $0.3995 |
| 10% | $799.00 | $0.7990 |

**Initial policy:** target 2% of collected subscription revenue for included AI inference; alert at 2.5%; stop included paid-model inference at 3% pending review. This is not the whole business cost budget. A few agent calls costing more than $3, as the founder experienced with RPS/LYNX, makes a simple per-message or calls-per-day limit inadequate.

Retrieved RPS context confirms LYNX-RPS used OpenAI gpt-5.5 with max_calls_per_day=80 and min_seconds_between_calls=120 on 2026-10-04; an earlier first-test hard cap of $1 was proposed. That history illustrates why request count must not be mistaken for dollar-cost control.

## 2. Do not sell raw tokens or count chat messages

Customer-facing unit: **AI task balance**. Backend accounting: integer USD micro-cost plus provider usage telemetry. One chat turn may fan out into multiple model/tool calls; reasoning tokens and tool calls can be billable.

Record for each task:
- task class: lookup, quick_explain, compare, deep_agent;
- provider, model and route version;
- estimated and reserved cost in microdollars;
- actual cost, input/output/reasoning tokens where supplied;
- tool calls, agent steps and elapsed time;
- customer, subscription and request IDs;
- reserved/completed/failed/refunded/blocked state and timestamps.

Before an expensive task, show the task category and estimated balance deduction. Let the user choose whether to run it. Direct lookup and deterministic calculation remain available without AI.

## 3. Routing: let the agent do useful work, but not every job needs an LLM

1. **Deterministic route, zero LLM cost:** approved signal lookup, odds snapshot, fixture status, archive result, plan status, usage balance and staking arithmetic.
2. **Cache/template route, zero LLM cost:** FAQ, stored risk notes, known field explanations, withdrawal reason.
3. **Small model:** short explanation grounded in a few approved records; strict context and output limits.
4. **Deep agent, explicit user choice:** compare several approved signals or reconcile conflicting evidence. Show estimated cost first. Initial pilot: maximum 3 agent steps, fixed tool allowlist, one bounded retry/fallback, strict time/context/output limits.
5. Do not allow open-web autonomous browsing, arbitrary ingestion or generation of new signals in the initial customer platform. Expand after knowledge-base governance is built.

## 4. Duration plus a USD inference wallet

Proposed pass prices (hypotheses):
- 7 days: $7.99
- 15 days: $14.99
- 30 days: $24.99

Proposed included backend inference wallets for the first controlled test:
- 7-day: $0.10
- 15-day: $0.18
- 30-day: $0.30

These are provider-cost budgets, not raw token counts. At 1,000 7-day customers the included AI ceiling is $100, about 1.25% of $7,990 gross. This is deliberately small until actual tasks are benchmarked. If the AI cannot fit within the budget, restrict the expensive agent tasks or change price; do not promise unlimited AI.

Daily guardrail: at most 25% of a pass wallet can be consumed in one UTC day. This does not reset into extra free credits; it prevents one burst from emptying the entire wallet. Wallet expires with the pass; no rollover or automatic top-up initially.

The customer UI should show balance and estimated task cost, not provider token units. A provider/model price change must not silently alter an already displayed task estimate.

## 5. Atomic reservation and settlement

Before calling a model:
1. Authenticate and verify active pass.
2. Route task; estimate worst-case cost from current provider rates, max input, output and reasoning allowance.
3. Check wallet, daily cap, per-task cap, concurrency and global provider budget.
4. Atomically reserve the estimated maximum.
5. Run only within fixed tool/step/time/token bounds.
6. Read actual provider usage and charge; settle actual cost and release unused reserve.
7. If usage is unavailable, settle conservatively against the reserved maximum and flag for reconciliation.
8. Log all retries, tools and failed calls.
9. Return deterministic fallback on provider failure; no indefinite agent loop.

Per-user concurrency 1 initially. No automatic retries except one bounded transient retry. Hard global daily/monthly budgets by provider/model. Alerts at 50%, 75%, 90%, 100%; at cap, stop paid inference and preserve deterministic lookups.

## 6. Provider strategy

Use a provider-neutral adapter and Cloudflare AI Gateway for routing and observability. Benchmark Workers AI, OpenAI API and Gemini on the same 20–30 representative MatchSieve tasks. Compare actual total task cost, answer correctness, evidence fidelity, latency, tool-call count and failure behaviour. Do not choose the model from token price alone.

- Workers AI: promising low-cost routine generation; model and Neuron usage vary.
- OpenAI: reserve for cases where measured quality justifies cost; do not use a reasoning/frontier model for a simple lookup.
- Gemini: benchmark as another option; do not rely on an uncommitted free tier for production.
- Keys remain server-side.
- AI Gateway unified billing has a 5% fee on prepaid credits; include it in unit economics.

## 7. Cost replay before release

Build 30 representative tasks: 10 direct lookups (expected zero LLM), 8 short explanations, 6 comparisons, 4 deep-agent tasks, 2 adversarial prompts. Capture p50/p95 cost, token counts, tool calls, latency and evidence correctness. Simulate 1,000 subscribers with realistic usage and worst-case caps.

Acceptance:
- Direct lookups call no LLM.
- Every LLM task reserves and settles cost.
- No unbounded loops or retries.
- Per-user and global budgets are enforced.
- No invented or rejected signal can be presented as approved.
- Budget exhaustion leaves stored research usable.
- All cost is attributable to a customer and task.

## 8. Current reference pricing facts checked 2026-11-28

OpenAI bills input, cached input, output and reasoning tokens differently; reasoning tokens count even when not visible. Cloudflare Workers AI is $0.011 per 1,000 Neurons above the 10,000-Neuron/day included allocation on Workers Paid. Cloudflare AI Gateway Unified Billing routes Workers AI and third-party providers and adds a 5% fee to prepaid credits. AI Gateway budgets can be scoped by user, model or provider, but application-level reservations remain necessary.

Sources:
- https://platform.openai.com/pricing/
- https://help.openai.com/en/articles/4936856-understanding-and-counting-tokens
- https://developers.cloudflare.com/workers-ai/platform/pricing/
- https://developers.cloudflare.com/ai-gateway/features/unified-billing/
- https://developers.cloudflare.com/billing/manage/spend-management/
