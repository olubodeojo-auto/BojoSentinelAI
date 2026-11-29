"""Market-to-evidence dependency registry for MatchSieve.

This module is deterministic and model-independent. It does not infer that a
market exists at a bookmaker; it describes evidence requirements when that
market is explicitly discovered or requested.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Iterable

@dataclass(frozen=True)
class MarketSpec:
    code: str
    label: str
    family: str
    required_fields: tuple[str, ...]
    useful_fields: tuple[str, ...] = ()
    minimum_history: int = 8
    unit: str = "match"
    notes: str = ""

# Field names are canonical MatchSieve observation names. A missing field is
# unknown, never zero. Providers may supply only a subset of these markets.
SPECS: tuple[MarketSpec, ...] = (
    MarketSpec("RESULT_1X2","Match result","result",("home_score","away_score"),("home_form","away_form","venue_split","h2h","lineups"),8),
    MarketSpec("DOUBLE_CHANCE","Double chance","result",("home_score","away_score"),("home_form","away_form","venue_split","h2h"),8),
    MarketSpec("DRAW_NO_BET","Draw no bet","result",("home_score","away_score"),("home_form","away_form","venue_split","h2h"),8),
    MarketSpec("OVER_UNDER_MATCH_GOALS","Match goals O/U","goals",("home_score","away_score"),("xg","xga","shots_on_target","lineups","venue_split"),10),
    MarketSpec("OVER_UNDER_TEAM_GOALS","Team goals O/U","goals",("home_score","away_score"),("xg","xga","shots_on_target","venue_split"),10),
    MarketSpec("BTTS","Both teams to score","goals",("home_score","away_score"),("xg","xga","shots_on_target","venue_split"),10),
    MarketSpec("EXACT_SCORE","Correct score","goals",("home_score","away_score"),("xg","xga","lineups","venue_split"),15,notes="Requires calibrated score-distribution modelling before probabilities are shown."),
    MarketSpec("HALF_TIME_RESULT","Half-time result","halves",("halftime_home_score","halftime_away_score"),("first_half_goals","first_half_xg","lineups"),8),
    MarketSpec("HALF_TIME_GOALS","Half-time goals O/U","halves",("halftime_home_score","halftime_away_score"),("first_half_goals","first_half_xg"),8),
    MarketSpec("SECOND_HALF_GOALS","Second-half goals O/U","halves",("second_half_home_score","second_half_away_score"),("second_half_goals","second_half_xg"),8),
    MarketSpec("CORNERS_TOTAL","Total corners","corners",("home_corners","away_corners"),("corners_for","corners_against","venue_split","match_state"),10),
    MarketSpec("CORNERS_TEAM","Team corners","corners",("home_corners","away_corners"),("corners_for","corners_against","venue_split","match_state"),10),
    MarketSpec("CORNERS_HANDICAP","Corner handicap","corners",("home_corners","away_corners"),("corners_for","corners_against","venue_split","match_state"),10),
    MarketSpec("SHOTS_TOTAL","Total shots","shots",("home_shots","away_shots"),("shots_for","shots_against","possession","match_state"),8),
    MarketSpec("SHOTS_ON_TARGET","Shots on target","shots",("home_shots_on_target","away_shots_on_target"),("sot_for","sot_against","xg","venue_split"),8),
    MarketSpec("SHOTS_OFF_TARGET","Shots off target","shots",("home_shots_off_target","away_shots_off_target"),("shots_for","shots_against"),8),
    MarketSpec("BLOCKED_SHOTS","Blocked shots","shots",("home_blocked_shots","away_blocked_shots"),("shots_faced","defensive_actions"),8),
    MarketSpec("GOALKEEPER_SAVES","Goalkeeper saves","keeper",("home_saves","away_saves"),("opponent_sot","keeper_identity","lineups","keeper_minutes"),8),
    MarketSpec("FOULS_TOTAL","Total fouls","discipline",("home_fouls","away_fouls"),("fouls_for","fouls_against","referee","match_state"),8),
    MarketSpec("FOULS_TEAM","Team fouls","discipline",("home_fouls","away_fouls"),("fouls_for","fouls_against","referee","venue_split"),8),
    MarketSpec("YELLOW_CARDS","Yellow cards","cards",("home_yellow_cards","away_yellow_cards"),("cards_for","cards_against","referee","player_roles"),8),
    MarketSpec("RED_CARDS","Red cards","cards",("home_red_cards","away_red_cards"),("cards_for","cards_against","referee"),8),
    MarketSpec("PLAYER_CARDS","Player cards","player",("player_card_events",),("player_minutes","player_role","referee","lineups"),8,"player"),
    MarketSpec("OFFSIDES","Offsides","offsides",("home_offsides","away_offsides"),("offsides_for","offsides_against","lineups","defensive_line"),8),
    MarketSpec("PLAYER_SHOTS","Player shots","player",("player_shot_events",),("player_minutes","player_role","lineups","team_shot_profile"),8,"player"),
    MarketSpec("PLAYER_SOT","Player shots on target","player",("player_sot_events",),("player_minutes","player_role","lineups","team_shot_profile"),8,"player"),
    MarketSpec("PLAYER_GOALS","Player goals","player",("player_goal_events",),("player_minutes","starting_status","penalty_role","xg"),8,"player"),
    MarketSpec("PLAYER_ASSISTS","Player assists","player",("player_assist_events",),("player_minutes","starting_status","chance_creation"),8,"player"),
    MarketSpec("PLAYER_FOULS","Player fouls","player",("player_foul_events",),("player_minutes","player_role","opponent_dribblers","referee"),8,"player"),
    MarketSpec("POSSESSION","Possession","team_style",("home_possession","away_possession"),("passes","territory","match_state"),8),
    MarketSpec("PASSING","Passing markets","team_style",("home_passes","away_passes"),("pass_accuracy","possession","pressing"),8),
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
    """Return an auditable readiness assessment for one discovered market."""
    code = market_code.strip().upper()
    spec = SPEC_BY_CODE.get(code)
    if not spec:
        return {"market_code": code, "known_market_type": False, "status": "UNMAPPED_MARKET",
                "answerable": False, "missing_required_fields": [], "available_required_fields": [],
                "next_action": "Map the discovered market to a reviewed taxonomy before analysis."}
    fields = set(available_fields)
    present = [field for field in spec.required_fields if field in fields]
    missing = [field for field in spec.required_fields if field not in fields]
    sizes = sample_sizes or {}
    relevant_n = min((int(sizes.get(field, 0)) for field in spec.required_fields), default=0)
    if not discovered:
        status = "NOT_DISCOVERED"
    elif missing:
        status = "MISSING_REQUIRED_EVIDENCE"
    elif relevant_n and relevant_n < spec.minimum_history:
        status = "INSUFFICIENT_HISTORY"
    elif relevant_n == 0:
        status = "FIELD_PRESENT_SAMPLE_UNVERIFIED"
    else:
        status = "READY_FOR_REVIEW"
    return {
        "market_code": code, "known_market_type": True, "discovered": discovered,
        "label": spec.label, "family": spec.family, "status": status,
        "answerable": status == "READY_FOR_REVIEW",
        "required_fields": list(spec.required_fields), "available_required_fields": present,
        "missing_required_fields": missing, "useful_fields": list(spec.useful_fields),
        "minimum_history": spec.minimum_history, "observed_history_minimum": relevant_n,
        "unit": spec.unit,
        "next_action": ("Proceed to quality and market-specific analysis." if status == "READY_FOR_REVIEW"
            else "Collect the missing fields or disclose the evidence gap; do not substitute zeros or unrelated statistics.")
    }

def assess_fixture_markets(discovered_markets: Iterable[str], available_fields: Iterable[str],
                           sample_sizes: dict[str, int] | None = None) -> dict[str, Any]:
    """Assess only markets actually discovered for this fixture."""
    results = [assess_market_coverage(code, available_fields, sample_sizes=sample_sizes, discovered=True)
               for code in discovered_markets]
    return {"markets_discovered": len(results), "markets": results,
            "ready": sum(bool(item.get("answerable")) for item in results),
            "not_ready": sum(not bool(item.get("answerable")) for item in results),
            "policy": "No market is assumed to exist because it exists in the taxonomy."}
