from __future__ import annotations
from statistics import mean
from typing import Any
from .repository import Repository

LEGACY_MARKETS={
    "UNDER_4_5":{"label":"Under 4.5 Goals","question":"How often do recent results stay below five total goals?","metric":"total goals <= 4; specifically inspect five-or-more-goal results"},
    "UNDER_3_5":{"label":"Under 3.5 Goals","question":"How often do recent results finish with three or fewer total goals?","metric":"total goals <= 3"},
    "OVER_2_5":{"label":"Over 2.5 Goals","question":"How often do recent results produce at least three total goals?","metric":"total goals >= 3"},
    "BTTS":{"label":"Both Teams To Score","question":"How often have both teams scored in the same match?","metric":"both teams score at least once"},
    "DOUBLE_CHANCE":{"label":"Double Chance","question":"Review result distribution and home/away context without forcing a selection.","metric":"W/D/L distribution in recent results"},
    "RESULT_1X2":{"label":"Match Result (1X2)","question":"Review recent result distribution and context.","metric":"W/D/L distribution in recent results"},
    "RESEARCH_BRIEF":{"label":"General Research Brief","question":"What is known, what supports each side, and what is missing?","metric":"balanced contextual evidence"},
}



# MatchSieve 1.0 exposes exactly these three market families.
MARKETS = {
    "MATCH_GOALS": {"label": "Over/Under Match Goals", "question": "How often do recent matches clear or stay below the requested total-goals line?", "metric": "match total goals", "selections": ["OVER", "UNDER"], "requires_line": True},
    "BTTS": {"label": "Both Teams To Score", "question": "How often have both teams scored in the same match?", "metric": "both teams score", "selections": ["YES", "NO"], "requires_line": False},
    "TEAM_GOALS": {"label": "Home/Away Team Goals", "question": "How often does the selected team score above or below its requested team-goals line?", "metric": "selected team's goals", "selections": ["OVER", "UNDER"], "requires_line": True, "team_sides": ["HOME", "AWAY"]},
}

LEGACY_MARKET_REQUESTS = {
    "UNDER_4_5": ("MATCH_GOALS", "UNDER", 4.5, None),
    "UNDER_3_5": ("MATCH_GOALS", "UNDER", 3.5, None),
    "OVER_2_5": ("MATCH_GOALS", "OVER", 2.5, None),
}


def resolve_market_request(market_code, selection=None, line=None, team_side=None):
    code = str(market_code or "").strip().upper()
    if code in LEGACY_MARKET_REQUESTS:
        family, default_selection, default_line, default_side = LEGACY_MARKET_REQUESTS[code]
        code = family
        selection = selection or default_selection
        line = line if line is not None else default_line
        team_side = team_side or default_side
    if code not in MARKETS:
        raise ValueError("Unsupported MatchSieve 1.0 market. Choose MATCH_GOALS, BTTS or TEAM_GOALS.")
    selection = str(selection or ("YES" if code == "BTTS" else "")).strip().upper()
    if selection not in MARKETS[code]["selections"]:
        raise ValueError(f"{code} selection must be one of: {', '.join(MARKETS[code]['selections'])}")
    if code == "BTTS":
        if line is not None or team_side is not None:
            raise ValueError("BTTS uses YES/NO and does not accept a line or team side.")
    else:
        if line is None or isinstance(line, bool):
            raise ValueError(f"{code} requires a positive half-goal line such as 1.5 or 2.5.")
        try:
            line = float(line)
        except (TypeError, ValueError) as exc:
            raise ValueError("Goal line must be numeric.") from exc
        if line <= 0 or not (line * 2).is_integer() or line.is_integer():
            raise ValueError("Only positive half-goal lines are supported; whole and quarter lines are not supported yet.")
        if code == "TEAM_GOALS":
            team_side = str(team_side or "").strip().upper()
            if team_side not in {"HOME", "AWAY"}:
                raise ValueError("TEAM_GOALS requires team_side HOME or AWAY.")
        elif team_side is not None:
            raise ValueError("team_side is only valid for TEAM_GOALS.")
    return {"market_code": code, "selection": selection, "line": line, "team_side": team_side}


def _calculator_rows(summary):
    return [{"home_score": int(row["goals_for"]), "away_score": int(row["goals_against"])}
            for row in summary.get("matches", [])
            if row.get("goals_for") is not None and row.get("goals_against") is not None]


def build_evidence(repo, fixture_id, market_code, sample_size=10, *, selection=None, line=None, team_side=None):
    from .goal_markets import calculate_goal_market

    request = resolve_market_request(market_code, selection, line, team_side)
    family = request["market_code"]
    # Reuse the existing, source-attributed history loader. The legacy market
    # only selects the contextual signal branch; all displayed calculations
    # below are made by the shared deterministic calculator.
    context_code = "BTTS" if family == "BTTS" or family == "TEAM_GOALS" else (
        "UNDER_4_5" if request["selection"] == "UNDER" else "OVER_2_5"
    )
    evidence = _build_legacy_evidence(repo, fixture_id, context_code, sample_size)
    home, away = evidence["home_form"], evidence["away_form"]
    analysis, supporting, counter = {}, [], []
    for summary, side in ((home, "HOME"), (away, "AWAY")):
        if family == "TEAM_GOALS" and side != request["team_side"]:
            continue
        rows = _calculator_rows(summary)
        if family == "BTTS":
            calc = calculate_goal_market(rows, market="BTTS", selection=request["selection"])
        elif family == "TEAM_GOALS":
            calc = calculate_goal_market(rows, market="TEAM_GOALS", selection=request["selection"],
                                         line=request["line"], team_side="HOME")
        else:
            calc = calculate_goal_market(rows, market="MATCH_GOALS", selection=request["selection"],
                                         line=request["line"])
        analysis[side.lower()] = {"label": f"{summary['team']} recent matches", **calc}
        if calc["sample_size"]:
            supporting.append(f"{summary['team']}: {calc['hits']}/{calc['sample_size']} recent matches met the requested {request['selection']} criteria.")
            counter.append(f"{summary['team']}: {calc['misses']}/{calc['sample_size']} recent matches did not meet the requested criteria.")
        else:
            evidence["missing_information"].append(f"No valid score history is available for {summary['team']} for this calculation.")
    if family == "TEAM_GOALS":
        analysis["selected_team"] = analysis.pop(request["team_side"].lower(), {})
    if family == "MATCH_GOALS" and request["selection"] == "UNDER" and request["line"] == 4.5:
        for summary in (home, away):
            if summary["five_plus_goals_count"]:
                counter.append(f"{summary['team']}: {summary['five_plus_goals_count']} of {summary['sample_size']} available prior matches had 5+ total goals.")
    evidence["market_code"] = family
    evidence["market_request"] = request
    evidence["market_analysis"] = analysis
    evidence["market"] = {
        **MARKETS[family], "family": family, **request,
        "label": (
            f"{'Home' if request['team_side'] == 'HOME' else 'Away'} team goals {request['selection']} {request['line']}"
            if family == "TEAM_GOALS" else
            f"Match goals {request['selection']} {request['line']}" if family == "MATCH_GOALS" else
            f"BTTS {request['selection']}"
        ),
    }
    evidence["supporting_signals"] = supporting or ["No market-specific supporting calculation could be produced from valid stored score records."]
    evidence["counter_signals"] = counter or ["No market-specific counter-calculation could be produced from valid stored score records."]
    evidence["method_note"] = (
        "Market hit counts are historical frequencies calculated from match-level scores, not calibrated forecasts or probabilities. "
        "Home-team and away-team histories remain separate samples; H2H is separate context and is not pooled into form. "
        "Missing or invalid score rows are excluded, never converted to zero. Current team news, source quality and actual market availability still require human review."
    )
    return evidence



def _summary(results: list[dict[str, Any]], team: str) -> dict[str, Any]:
    if not results:
        return {"team":team,"sample_size":0,"matches":[],"goals_for_avg":None,"goals_against_avg":None,"total_goals_avg":None,
                "under_4_5_count":0,"five_plus_goals_count":0,"over_2_5_count":0,"btts_count":0,"clean_sheets":0,"wdl":{"W":0,"D":0,"L":0}}
    wdl={"W":0,"D":0,"L":0}
    for r in results:
        gf,ga=int(r['goals_for']),int(r['goals_against'])
        wdl["W" if gf>ga else "D" if gf==ga else "L"]+=1
    n=len(results)
    return {"team":team,"sample_size":n,"matches":[{k:r.get(k) for k in ("kickoff_utc","home_team","away_team","home_score","away_score","total_goals","goals_for","goals_against")} for r in results],
            "goals_for_avg":round(mean([r['goals_for'] for r in results]),2),
            "goals_against_avg":round(mean([r['goals_against'] for r in results]),2),
            "total_goals_avg":round(mean([r['total_goals'] for r in results]),2),
            "under_4_5_count":sum(r['total_goals']<=4 for r in results),
            "five_plus_goals_count":sum(r['total_goals']>=5 for r in results),
            "over_2_5_count":sum(r['total_goals']>=3 for r in results),
            "btts_count":sum(r['btts'] for r in results),
            "clean_sheets":sum(r['clean_sheet'] for r in results),"wdl":wdl}



def _summary_from_section(records: list[dict[str, Any]], team: str) -> dict[str, Any]:
    prepared: list[dict[str, Any]] = []
    for row in records:
        home_score, away_score = int(row["home_score"]), int(row["away_score"])
        if str(row["home_team"]).casefold() == team.casefold():
            goals_for, goals_against = home_score, away_score
        elif str(row["away_team"]).casefold() == team.casefold():
            goals_for, goals_against = away_score, home_score
        else:
            continue
        total = home_score + away_score
        prepared.append({
            "kickoff_utc": row["date"], "home_team": row["home_team"], "away_team": row["away_team"],
            "home_score": home_score, "away_score": away_score, "goals_for": goals_for,
            "goals_against": goals_against, "total_goals": total,
            "btts": int(home_score > 0 and away_score > 0),
            "clean_sheet": int(goals_against == 0),
        })
    prepared.sort(key=lambda item: item["kickoff_utc"], reverse=True)
    return _summary(prepared, team)


def _h2h_from_section(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{
        "kickoff_utc": row["date"], "home_team": row["home_team"], "away_team": row["away_team"],
        "competition": row["competition"], "home_score": row["home_score"], "away_score": row["away_score"],
    } for row in records]

def _build_legacy_evidence(repo: Repository, fixture_id: int, market_code: str, sample_size: int=10) -> dict[str, Any]:
    if market_code not in LEGACY_MARKETS: raise ValueError(f"Unknown legacy context market {market_code}.")
    fixture=repo.get_fixture(fixture_id)
    if not fixture: raise ValueError(f"Fixture ID {fixture_id} not found")
    kickoff=fixture['kickoff_utc']
    observations=repo.observations(fixture_id)
    pasted_rows = observations.get("pasted_match_history", [])
    pasted = pasted_rows[0].get("value") if pasted_rows else None
    pasted_sections = (pasted or {}).get("sections", {}) if isinstance(pasted, dict) else {}
    if pasted_sections:
        home_records = pasted_sections.get("home_form", [])
        away_records = pasted_sections.get("away_form", [])
        h2h_records = pasted_sections.get("h2h", [])
        home = _summary_from_section(home_records, fixture["home_team"])
        away = _summary_from_section(away_records, fixture["away_team"])
        h2h = _h2h_from_section(h2h_records)
        sample_size = 35
        history_coverage = (pasted or {}).get("coverage", {})
    else:
        home=_summary(repo.recent_team_results(fixture['home_team'],kickoff,sample_size),fixture['home_team'])
        away=_summary(repo.recent_team_results(fixture['away_team'],kickoff,sample_size),fixture['away_team'])
        h2h=repo.h2h_results(fixture['home_team'],fixture['away_team'],kickoff,10)
        history_coverage = {}
    missing=[]
    if home['sample_size']<5: missing.append(f"Only {home['sample_size']} prior completed match(es) found for {fixture['home_team']}; five-match form comparison is incomplete.")
    if away['sample_size']<5: missing.append(f"Only {away['sample_size']} prior completed match(es) found for {fixture['away_team']}; five-match form comparison is incomplete.")
    if history_coverage:
        for section_key, section_label in (("home_form", "home-team form"), ("away_form", "away-team form"), ("h2h", "head-to-head")):
            section_count = int(history_coverage.get(section_key, {}).get("records_found", 0))
            if section_count < 35:
                missing.append(f"Only {section_count} of up to 35 {section_label} records were captured; the available sample is incomplete.")
    for wanted,label in (("injuries","current injury information"),("suspensions","current suspension information"),("lineups","confirmed line-ups")):
        if wanted not in observations: missing.append(f"{label.capitalize()} not captured for this fixture.")
    source_count=0
    import sqlite3
    from .db import connect
    conn=connect(repo.db_path)
    try:
        source_count=int(conn.execute("SELECT COUNT(*) FROM source_snapshots WHERE fixture_id=?",(fixture_id,)).fetchone()[0])
        snap=conn.execute("SELECT source_key,source_ref,source_url,captured_at,quality_label FROM source_snapshots WHERE fixture_id=? ORDER BY captured_at DESC",(fixture_id,)).fetchall()
        sources=[dict(x) for x in snap]
    finally: conn.close()
    if not sources: missing.append("No source snapshot is linked to this fixture.")
    if home['sample_size']>=5 and away['sample_size']>=5 and sources:
        status="READY_FOR_REVIEW"
    else: status="LIMITED_EVIDENCE"
    market=LEGACY_MARKETS[market_code]
    supportive=[]; counter=[]
    if market_code.startswith("UNDER_"):
        threshold=4 if market_code=="UNDER_4_5" else 3
        for summary in (home,away):
            n=summary['sample_size']
            if n:
                below=sum(m['total_goals']<=threshold for m in summary['matches'])
                above=sum(m['total_goals']>threshold for m in summary['matches'])
                supportive.append(f"{summary['team']}: {below}/{n} available prior matches finished at {threshold} or fewer total goals.")
                counter.append(f"{summary['team']}: {above}/{n} available prior matches exceeded {threshold} total goals.")
        if market_code=="UNDER_4_5":
            for summary in (home,away):
                if summary['five_plus_goals_count']:
                    counter.append(f"{summary['team']}: {summary['five_plus_goals_count']} of {summary['sample_size']} available prior matches had 5+ total goals.")
    elif market_code=="OVER_2_5":
        for summary in (home,away):
            if summary['sample_size']:
                supportive.append(f"{summary['team']}: {summary['over_2_5_count']}/{summary['sample_size']} available prior matches had 3+ total goals.")
                counter.append(f"{summary['team']}: {summary['sample_size']-summary['over_2_5_count']}/{summary['sample_size']} available prior matches had 0–2 total goals.")
    elif market_code=="BTTS":
        for summary in (home,away):
            if summary['sample_size']:
                supportive.append(f"{summary['team']}: both teams scored in {summary['btts_count']}/{summary['sample_size']} available prior matches.")
                counter.append(f"{summary['team']}: at least one team failed to score in {summary['sample_size']-summary['btts_count']}/{summary['sample_size']} available prior matches.")
    elif market_code in ("DOUBLE_CHANCE","RESULT_1X2"):
        for summary in (home,away):
            supportive.append(f"{summary['team']} W/D/L in available sample: {summary['wdl']['W']}/{summary['wdl']['D']}/{summary['wdl']['L']} from {summary['sample_size']} matches.")
        counter.append("Recent W/D/L counts do not account by themselves for opponent strength, lineup changes or current match context.")
    else:
        supportive.append("Use recent form, goals, H2H and verified contextual observations together; do not treat any one indicator as decisive.")
        counter.append("The current archive cannot establish a forecast when key context or sample sizes are missing.")
    return {"fixture":fixture,"market_code":market_code,"market":market,"status":status,"generated_at":__import__('matchsieve.normalise',fromlist=['utc_now']).utc_now(),
            "home_form":home,"away_form":away,"h2h":h2h,"history_coverage":history_coverage,"supporting_signals":supportive,"counter_signals":counter,
            "missing_information":missing,"observations":observations,"sources":sources,"source_snapshot_count":source_count,
            "method_note":"Counts describe only records currently stored in the local archive. They are not probabilities, predictions, or a guarantee of future outcomes."}
