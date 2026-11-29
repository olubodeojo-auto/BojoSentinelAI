"""Fixture-level, model-independent market evidence readiness service."""
from __future__ import annotations
from typing import Any, Iterable
from .market_registry import assess_fixture_markets

def fixture_market_readiness(repo: Any, fixture_id: int,
                             discovered_market_codes: Iterable[str]) -> dict[str, Any]:
    fixture = repo.get_fixture(int(fixture_id))
    if not fixture:
        raise ValueError(f"Fixture ID {fixture_id} was not found.")
    observations = repo.observations(int(fixture_id))
    # The observation table stores one row per captured field/value. Count
    # distinct fixture observations; do not convert absent fields to zero.
    sample_sizes = {field: len(rows) for field, rows in observations.items()}
    available_fields = set(observations)
    if fixture.get("home_score") is not None and fixture.get("away_score") is not None:
        available_fields.update(("home_score", "away_score"))
        sample_sizes["home_score"] = max(sample_sizes.get("home_score", 0), 1)
        sample_sizes["away_score"] = max(sample_sizes.get("away_score", 0), 1)
    result = assess_fixture_markets(discovered_market_codes, available_fields, sample_sizes)
    return {
        "fixture": {key: fixture.get(key) for key in
                    ("id", "competition", "season", "kickoff_utc", "home_team", "away_team", "venue", "status")},
        "observation_fields": sorted(available_fields),
        "observation_counts": sample_sizes,
        **result,
        "authority": "deterministic_evidence_readiness_not_prediction",
    }
