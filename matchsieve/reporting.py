from __future__ import annotations
import re
from pathlib import Path
from typing import Any
from .analytics import MARKETS, build_evidence, resolve_market_request
from .config import ROOT, OLLAMA_ENABLED
from .repository import Repository
from .normalise import utc_now


def fmt_sample(team: dict[str, Any]) -> str:
    if not team["sample_size"]:
        return f"### {team['team']}\nNo completed historical matches are currently stored before this fixture."
    return (
        f"### {team['team']} — last {team['sample_size']} available completed matches\n"
        f"- Average goals scored: {team['goals_for_avg']}\n"
        f"- Average goals conceded: {team['goals_against_avg']}\n"
        f"- Average total goals per match: {team['total_goals_avg']}\n"
        f"- Under 4.5: {team['under_4_5_count']}/{team['sample_size']}\n"
        f"- Matches with 5+ total goals: {team['five_plus_goals_count']}/{team['sample_size']}\n"
        f"- Both teams scored: {team['btts_count']}/{team['sample_size']}\n"
        f"- Clean sheets: {team['clean_sheets']}/{team['sample_size']}\n"
        f"- W/D/L context: {team['wdl']['W']}/{team['wdl']['D']}/{team['wdl']['L']}\n"
    )


def report_to_markdown(e: dict[str, Any], narrative: str | None = None) -> str:
    fixture, market = e["fixture"], e["market"]
    lines = [
        f"# {fixture['home_team']} vs {fixture['away_team']}", "",
        f"**Competition:** {fixture['competition']}  ",
        f"**Kickoff (stored UTC):** {fixture['kickoff_utc']}  ",
        f"**Market requested:** {market['label']}  ",
        f"**Research status:** `{e['status']}`  ",
        f"**Generated:** {e['generated_at']}  ",
        "**Publication status:** Draft — not published", "",
        "> Evidence-led research, not a guaranteed outcome or instruction to place a bet. Figures reflect records stored in the local archive.", "",
        "## The market question", market["question"], "",
        "## Deterministic market calculation",
        f"- Market family: {market.get('family', e.get('market_code', 'unknown'))}",
        f"- Selection: {market.get('selection', 'not supplied')}",
        f"- Line: {market.get('line') if market.get('line') is not None else 'Not applicable'}",
        f"- Team side: {market.get('team_side') or 'Not applicable'}",
    ]
    for result in (e.get("market_analysis") or {}).values():
        if not isinstance(result, dict) or "hits" not in result:
            continue
        rate = result.get("observed_hit_rate")
        lines += [
            "", f"### {result.get('label', 'Historical sample')}",
            f"- Historical hits: {result['hits']}/{result['sample_size']}",
            f"- Historical misses: {result['misses']}/{result['sample_size']}",
            f"- Observed historical hit rate: {rate:.1%}" if rate is not None else "- Observed historical hit rate: unavailable",
            f"- Missing/invalid score rows excluded: {result['matches_missing_or_invalid']}",
            "- This is historical frequency, not a forecast or probability of the next match.",
        ]
    lines += ["", "## Evidence from recent completed matches", fmt_sample(e["home_form"]), "", fmt_sample(e["away_form"])]
    if e.get("history_coverage"):
        lines += ["", "## Pasted history coverage"]
        for key, label in (("home_form", "Home-team form"), ("away_form", "Away-team form"), ("h2h", "Head-to-head")):
            coverage = e["history_coverage"].get(key, {})
            lines.append(f"- {label}: {coverage.get('records_found', 0)}/35 records captured; {coverage.get('status', 'unknown')}.")
    lines += ["", "## Signals that may support this market"]
    lines += [f"- {x}" for x in (e["supporting_signals"] or ["No supporting historical indicators are available."])]
    lines += ["", "## Signals against it / reasons for caution"]
    lines += [f"- {x}" for x in (e["counter_signals"] or ["No opposing signal could be computed from stored records."])]
    lines += ["", "## Head-to-head context",
              f"Stored completed H2H meetings found: {len(e['h2h'])}. H2H remains separate contextual evidence and is not pooled into team-form calculations.", ""]
    if e["h2h"]:
        for row in e["h2h"][:5]:
            lines.append(f"- {row['kickoff_utc'][:10]} — {row['home_team']} {row['home_score']}–{row['away_score']} {row['away_team']} ({row['competition']})")
    else:
        lines.append("- No prior H2H results are currently stored in the archive.")
    lines += ["", "## Missing / unverified information"]
    lines += [f"- {x}" for x in e["missing_information"]] if e["missing_information"] else [
        "- No missing items identified by the current baseline checks; this does not mean every possible source was checked."
    ]
    if narrative:
        lines += ["", "## Plain-English research commentary (AI-assisted)", narrative,
                  "", "**Review note:** Commentary must be checked against structured evidence before publication."]
    lines += ["", "## Source record"]
    if e["sources"]:
        for source in e["sources"]:
            lines.append(
                f"- Source: `{source.get('source_key')}` | Captured: {source.get('captured_at')} | "
                f"Reference: {source.get('source_ref') or 'not supplied'} | URL: {source.get('source_url') or 'not supplied'} | "
                f"Quality: {source.get('quality_label')}"
            )
            if str(source.get("source_key") or "").lower() == "sportscore":
                lines.append("  - Attribution: Powered by SportScore — https://sportscore.com/")
    else:
        lines.append("- No source snapshot attached.")
    lines += ["", "## Method and limits", e["method_note"],
              "No final recommendation is generated by default. A human must review source quality, current team news, line-up status and actual market availability before deciding whether to publish.", ""]
    return "\n".join(lines)


def generate_report(
    fixture_id: int,
    market_code: str,
    repo: Repository | None = None,
    use_ollama: bool = False,
    reports_dir: Path | None = None,
    *,
    selection: str | None = None,
    line: float | None = None,
    team_side: str | None = None,
) -> dict[str, Any]:
    repo = repo or Repository()
    market_request = resolve_market_request(market_code, selection, line, team_side)
    evidence = build_evidence(
        repo, fixture_id, market_request["market_code"],
        selection=market_request["selection"], line=market_request["line"],
        team_side=market_request["team_side"],
    )
    narrative, llm_used = None, False
    if use_ollama and OLLAMA_ENABLED:
        try:
            from .ollama_client import OllamaClient
            narrative = OllamaClient().write_commentary(evidence)
            llm_used = bool(narrative)
        except Exception as exc:
            evidence.setdefault("warnings", []).append(f"Local AI commentary skipped: {exc}")
    markdown = report_to_markdown(evidence, narrative)
    stored_request = {
        "fixture_id": fixture_id, **market_request,
        "requested_at": utc_now(), "narrative_requested": use_ollama,
    }
    family = market_request["market_code"]
    report_id = repo.save_report(fixture_id, family, evidence["status"], stored_request, evidence, markdown, llm_used)
    default_reports = (
        ROOT / "knowledge-base" / "reports"
        if repo.db_path.resolve() == __import__("matchsieve.config", fromlist=["DB_PATH"]).DB_PATH.resolve()
        else repo.db_path.parent / "reports"
    )
    outdir = Path(reports_dir or default_reports)
    outdir.mkdir(parents=True, exist_ok=True)
    fixture = evidence["fixture"]
    suffix = f"{family}_{market_request['selection']}_{market_request['line']}_{market_request['team_side']}".lower()
    slug = f"{fixture['kickoff_utc'][:10]}_{fixture['home_team']}_vs_{fixture['away_team']}_{suffix}".lower()
    safe = re.sub(r"[^a-z0-9_-]+", "-", slug).strip("-")[:150] or "fixture-report"
    filepath = outdir / f"{safe}_v{_get_version(repo, fixture_id, family)}.md"
    filepath.write_text(markdown, encoding="utf-8")
    repo.add_knowledge_document(
        f"report:{report_id}",
        f"{fixture['home_team']} vs {fixture['away_team']} — {evidence['market']['label']}",
        "research_report", markdown,
        tags=[fixture["competition"], fixture["home_team"], fixture["away_team"], family, market_request["selection"]],
        sources=evidence["sources"],
    )
    try:
        from .kb_writer import refresh_indexes
        kb_index = refresh_indexes(repo)
    except Exception as exc:
        kb_index = {"warning": str(exc)}
    return {
        "report_id": report_id, "path": str(filepath), "status": evidence["status"],
        "llm_used": llm_used, "report": evidence, "markdown": markdown, "knowledge_base": kb_index,
    }


def _get_version(repo: Repository, fixture_id: int, market: str) -> int:
    from .db import connect
    conn = connect(repo.db_path)
    try:
        return int(conn.execute(
            "SELECT MAX(report_version) FROM research_reports WHERE fixture_id=? AND market_code=?",
            (fixture_id, market),
        ).fetchone()[0] or 1)
    finally:
        conn.close()
