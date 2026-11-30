"""The deliberately narrow MatchSieve 1.0 market registry.

Only three market families are in active scope:
- MATCH_GOALS: match total goals, Over and Under lines
- BTTS: both teams to score, Yes and No
- TEAM_GOALS: home/away team total goals, Over and Under lines

This registry describes evidence requirements. It does not imply a bookmaker
offers a market, nor does readiness alone constitute a prediction.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Iterable


@dataclass(frozen=True)
class MarketSpec:
    code: str
    label: str
    required_fields: tuple[str, ...]
    useful_fields: tuple[str, ...]
    minimum_history: int = 10
    notes: str = ""


SPECS: tuple[MarketSpec, ...] = (
    MarketSpec(
        "MATCH_GOALS",
        "Over/Under Match Goals",
        ("home_score", "away_score"),
        ("home_form", "away_form", "venue_split", "h2h", "xg", "lineups"),
        notes="Evaluate exact total-goals lines from match-level score records.",
    ),
    MarketSpec(
        "BTTS",
        "Both Teams To Score",
        ("home_score", "away_score"),
        ("home_form", "away_form", "venue_split", "h2h", "xg", "lineups"),
        notes="Evaluate Yes/No from whether each team scored in each match.",
    ),
    MarketSpec(
        "TEAM_GOALS",
        "Home/Away Team Goals",
        ("home_score", "away_score"),
        ("home_form", "away_form", "venue_split", "h2h", "xg", "lineups"),
        notes="Evaluate the selected team's goals for, using venue-aware match history.",
    ),
)

SPEC_BY_CODE = {spec.code: spec for spec in SPECS}


def list_market_specs() -> list[dict[str, Any]]:
    return [asdict(spec) for spec in SPECS]


def assess_market_coverage(
    market_code: str,
    available_fields: Iterable[str],
    *,
    sample_sizes: dict[str, int] | None = None,
    discovered: bool = True,
) -> dict[str, Any]:
    """Return an evidence-readiness assessment for one discovered in-scope market."""
    code = market_code.strip().upper()
    spec = SPEC_BY_CODE.get(code)
    if spec is None:
        return {
            "market_code": code,
            "in_scope": False,
            "known_market_type": False,
            "status": "OUT_OF_SCOPE",
            "answerable": False,
            "next_action": "Preserve the source record, but do not run MatchSieve 1.0 market analysis for it.",
        }

    fields = set(available_fields)
    present = [field for field in spec.required_fields if field in fields]
    missing = [field for field in spec.required_fields if field not in fields]
    sizes = sample_sizes or {}
    observed_n = min(
        (int(sizes.get(field, 0)) for field in spec.required_fields),
        default=0,
    )

    if not discovered:
        status = "NOT_DISCOVERED"
    elif missing:
        status = "MISSING_REQUIRED_EVIDENCE"
    elif observed_n == 0:
        status = "HISTORY_NOT_VERIFIED"
    elif observed_n < spec.minimum_history:
        status = "INSUFFICIENT_HISTORY"
    else:
        status = "READY_FOR_QUALITY_REVIEW"

    return {
        "market_code": code,
        "in_scope": True,
        "known_market_type": True,
        "discovered": discovered,
        "label": spec.label,
        "status": status,
        "answerable": False,
        "required_fields": list(spec.required_fields),
        "available_required_fields": present,
        "missing_required_fields": missing,
        "useful_fields": list(spec.useful_fields),
        "minimum_history": spec.minimum_history,
        "observed_history_minimum": observed_n,
        "next_action": (
            "Run source-quality checks before analysis."
            if status == "READY_FOR_QUALITY_REVIEW"
            else "Collect and verify the missing match-level history; never replace missing values with zero."
        ),
    }


def assess_fixture_markets(
    discovered_markets: Iterable[str],
    available_fields: Iterable[str],
    sample_sizes: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Assess only discovered markets, and explicitly flag out-of-scope markets."""
    results = [
        assess_market_coverage(code, available_fields, sample_sizes=sample_sizes)
        for code in discovered_markets
    ]
    return {
        "markets_discovered": len(results),
        "markets": results,
        "in_scope_markets": sum(bool(item.get("in_scope")) for item in results),
        "out_of_scope_markets": sum(not bool(item.get("in_scope")) for item in results),
        "policy": "Only Match Goals, BTTS and Team Goals are active MatchSieve 1.0 markets.",
    }
