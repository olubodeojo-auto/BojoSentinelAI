"""Deterministic score-based calculators for MatchSieve 1.0 goal markets.

The functions consume match-level score records only. They do not fetch data,
infer bookmaker availability, estimate probabilities or make recommendations.
"""
from __future__ import annotations

from typing import Any, Iterable


SUPPORTED_MARKETS = {"MATCH_GOALS", "BTTS", "TEAM_GOALS"}
SUPPORTED_SIDES = {"OVER", "UNDER", "YES", "NO"}


def _valid_score(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _normalise_matches(matches: Iterable[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    valid: list[dict[str, Any]] = []
    missing = 0
    for row in matches:
        if not isinstance(row, dict) or not _valid_score(row.get("home_score")) or not _valid_score(row.get("away_score")):
            missing += 1
            continue
        valid.append(row)
    return valid, missing


def calculate_goal_market(
    matches: Iterable[dict[str, Any]],
    *,
    market: str,
    selection: str,
    line: float | None = None,
    team_side: str | None = None,
) -> dict[str, Any]:
    """Calculate an observed hit rate for one supported goal-market selection.

    MATCH_GOALS: selection OVER/UNDER plus a half-goal line (e.g. 2.5).
    BTTS: selection YES/NO; no line is accepted.
    TEAM_GOALS: selection OVER/UNDER, half-goal line and team_side HOME/AWAY.

    Integer and quarter-goal lines are rejected for now to avoid silently
    mishandling pushes or Asian quarter-line settlement.
    """
    market = market.strip().upper()
    selection = selection.strip().upper()
    if market not in SUPPORTED_MARKETS:
        raise ValueError(f"Unsupported MatchSieve 1.0 market: {market}")
    if selection not in SUPPORTED_SIDES:
        raise ValueError("Selection must be OVER, UNDER, YES or NO")

    if market == "BTTS":
        if selection not in {"YES", "NO"} or line is not None or team_side is not None:
            raise ValueError("BTTS accepts YES/NO only; line and team_side must be omitted")
    else:
        if selection not in {"OVER", "UNDER"}:
            raise ValueError(f"{market} accepts OVER/UNDER only")
        if line is None or not isinstance(line, (int, float)) or isinstance(line, bool):
            raise ValueError("A numeric half-goal line is required")
        numeric_line = float(line)
        if numeric_line <= 0 or not (numeric_line * 2).is_integer() or numeric_line.is_integer():
            raise ValueError("Only positive half-goal lines are supported in this version")
        if market == "TEAM_GOALS":
            if team_side not in {"HOME", "AWAY"}:
                raise ValueError("TEAM_GOALS requires team_side HOME or AWAY")
        elif team_side is not None:
            raise ValueError("team_side is only valid for TEAM_GOALS")

    valid, missing = _normalise_matches(matches)
    outcomes: list[bool] = []
    for row in valid:
        home = row["home_score"]
        away = row["away_score"]
        if market == "MATCH_GOALS":
            value = home + away
        elif market == "BTTS":
            value = home > 0 and away > 0
        else:
            value = home if team_side == "HOME" else away

        if market == "BTTS":
            hit = bool(value) if selection == "YES" else not bool(value)
        elif selection == "OVER":
            hit = value > numeric_line
        else:
            hit = value < numeric_line
        outcomes.append(hit)

    n = len(outcomes)
    hits = sum(outcomes)
    return {
        "market": market,
        "selection": selection,
        "line": float(line) if line is not None else None,
        "team_side": team_side,
        "matches_received": len(valid) + missing,
        "matches_scored": n,
        "matches_missing_or_invalid": missing,
        "hits": hits,
        "misses": n - hits,
        "sample_size": n,
        "observed_hit_rate": (hits / n) if n else None,
        "status": "CALCULATED_OBSERVED_RATE" if n else "NO_VALID_SCORE_DATA",
        "interpretation": "Historical frequency only; not a forecast or probability of the next match.",
    }
