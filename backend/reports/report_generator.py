from __future__ import annotations

from typing import Any, Dict, Iterable, List


def _safe_get(mapping: Dict[str, Any], key: str, default: Any) -> Any:
    value = mapping.get(key, default)
    return default if value in (None, "") else value


def _bullet_list(items: Iterable[str]) -> str:
    collected = [f"- {item}" for item in items if item]
    return "\n".join(collected) if collected else "- None provided."


def _recommendation_from_rating(rating: str) -> str:
    mapping = {
        "A": "Suitable for priority tracking.",
        "B": "Suitable for strategic watchlist with monitoring.",
        "C": "Watch only, not recommended for treasury exposure yet.",
        "D": "Not recommended.",
    }
    return mapping.get(rating, "Recommendation unavailable.")


def _format_metrics(metrics: List[Dict[str, Any]]) -> str:
    lines = []
    for metric in metrics:
        lines.append(
            "- {name}: {value} (as of {date}; source: {source})".format(
                name=_safe_get(metric, "metric_name", "unknown_metric"),
                value=_safe_get(metric, "value", "unknown"),
                date=_safe_get(metric, "as_of_date", "unknown"),
                source=_safe_get(metric, "source_url", "unknown"),
            )
        )
    return "\n".join(lines) if lines else "- No key metrics available."


def _format_contracts(contracts: List[Dict[str, Any]]) -> str:
    lines = []
    for item in contracts:
        lines.append(
            "- {name} ({chain}): `{address}`. Source: {source}. Note: {note}".format(
                name=_safe_get(item, "name", "unknown"),
                chain=_safe_get(item, "chain", "unknown"),
                address=_safe_get(item, "address", "unknown"),
                source=_safe_get(item, "source_url", "unknown"),
                note=_safe_get(item, "note", "n/a"),
            )
        )
    return "\n".join(lines) if lines else "- No contract references available."


def _format_data_sources(data_sources: List[Dict[str, Any]]) -> str:
    lines = []
    for item in data_sources:
        lines.append(
            "- {name}: {url} ({data_type}). Relevance: {why_relevant}".format(
                name=_safe_get(item, "name", "unknown"),
                url=_safe_get(item, "url", "unknown"),
                data_type=_safe_get(item, "data_type", "unknown"),
                why_relevant=_safe_get(item, "why_relevant", "unknown"),
            )
        )
    return "\n".join(lines) if lines else "- No data sources available."


def _format_risk_points(risk_points: List[Dict[str, Any]]) -> str:
    lines = []
    for item in risk_points:
        lines.append(
            "- {risk_type} | {risk_name}: {description} Evidence or reasoning: {reason} Source: {source}".format(
                risk_type=_safe_get(item, "risk_type", "unknown"),
                risk_name=_safe_get(item, "risk_name", "unknown"),
                description=_safe_get(item, "description", "unknown"),
                reason=_safe_get(item, "evidence_or_reasoning", "unknown"),
                source=_safe_get(item, "source_url", "unknown"),
            )
        )
    return "\n".join(lines) if lines else "- No risk points available."


def _format_evidence_summary(items: List[Dict[str, Any]]) -> str:
    lines = []
    for item in items:
        lines.append(
            "- Fact: {fact} Source: {source} Used for: {used_for}".format(
                fact=_safe_get(item, "fact", "unknown"),
                source=_safe_get(item, "source_url", "unknown"),
                used_for=_safe_get(item, "used_for", "unknown"),
            )
        )
    return "\n".join(lines) if lines else "- No evidence summary available."


def _format_scoring(dimensions: List[Dict[str, Any]], total_score: Any, rating: str, explanation: str) -> str:
    rows = []
    for item in dimensions:
        rows.append(
            "- {dimension}: score {score}, weight {weight}, weighted score {weighted_score}. Reason: {reason}".format(
                dimension=_safe_get(item, "dimension", "unknown"),
                score=_safe_get(item, "score", "unknown"),
                weight=_safe_get(item, "weight", "unknown"),
                weighted_score=_safe_get(item, "weighted_score", "unknown"),
                reason=_safe_get(item, "reason", "unknown"),
            )
        )
    rows.append(f"- Total weighted score: {total_score}")
    rows.append(f"- Final rating: {rating}")
    rows.append(f"- Rating explanation: {explanation}")
    return "\n".join(rows)


def _format_execution_trace(plan_steps: List[Dict[str, Any]]) -> str:
    lines = []
    for item in plan_steps:
        lines.append(
            "- Step {step}: {name}. Goal: {goal}. Expected output: {expected_output}".format(
                step=_safe_get(item, "step", "unknown"),
                name=_safe_get(item, "name", "unknown"),
                goal=_safe_get(item, "goal", "unknown"),
                expected_output=_safe_get(item, "expected_output", "unknown"),
            )
        )
    return "\n".join(lines) if lines else "- No execution trace available."


def generate_final_report(
    task_input: Dict[str, Any],
    project_data: Dict[str, Any],
    research_plan: Dict[str, Any],
    risk_scoring_result: Dict[str, Any],
) -> str:
    protocol_mechanism = _safe_get(project_data, "protocol_mechanism", {})
    evidence = _safe_get(project_data, "onchain_and_public_evidence", {})
    metrics = evidence.get("key_metrics", []) if isinstance(evidence, dict) else []
    contracts = evidence.get("main_contracts", []) if isinstance(evidence, dict) else []
    data_sources = evidence.get("data_sources", []) if isinstance(evidence, dict) else []
    risk_points = _safe_get(project_data, "risk_points", [])
    evidence_summary = _safe_get(project_data, "evidence_summary", [])
    demo_notes = _safe_get(project_data, "demo_notes", {})

    rating = _safe_get(risk_scoring_result, "rating", "unknown")
    total_score = _safe_get(risk_scoring_result, "total_weighted_score", "unknown")

    sections = [
        "# ProofDesk Web3 Due-Diligence Report: {target}".format(
            target=_safe_get(task_input, "research_target", _safe_get(project_data, "project_name", "Unknown"))
        ),
        "",
        "## 1. Executive Summary",
        (
            "{project} is being reviewed for DAO treasury exposure or strategic watchlist suitability. "
            "Based on the structured local evidence set and deterministic scoring workflow, the project received "
            "a rating of {rating} with a total weighted score of {score}. {recommendation}"
        ).format(
            project=_safe_get(project_data, "project_name", "The project"),
            rating=rating,
            score=total_score,
            recommendation=_recommendation_from_rating(rating),
        ),
        "",
        "## 2. Research Task and Scope",
        f"- Task ID: {_safe_get(task_input, 'task_id', 'unknown')}",
        f"- Client type: {_safe_get(task_input, 'client_type', 'unknown')}",
        f"- Research target: {_safe_get(task_input, 'research_target', 'unknown')}",
        f"- Research goal: {_safe_get(task_input, 'research_goal', 'unknown')}",
        f"- Budget: {_safe_get(task_input, 'budget', 'unknown')}",
        f"- Delivery requirement: {_safe_get(task_input, 'delivery_requirement', 'unknown')}",
        f"- Verification requirement: {_safe_get(task_input, 'verification_requirement', 'unknown')}",
        "",
        "## 3. Project Overview",
        f"- Project name: {_safe_get(project_data, 'project_name', 'unknown')}",
        f"- Category: {_safe_get(project_data, 'category', 'unknown')}",
        f"- Official website: {_safe_get(project_data, 'official_website', 'unknown')}",
        f"- Docs URL: {_safe_get(project_data, 'docs_url', 'unknown')}",
        f"- Short description: {_safe_get(project_data, 'short_description', 'unknown')}",
        "- Main products:",
        _bullet_list(_safe_get(project_data, "main_products", [])),
        "- Target users:",
        _bullet_list(_safe_get(project_data, "target_users", [])),
        "",
        "## 4. Protocol Mechanism",
        f"- Problem solved: {_safe_get(protocol_mechanism, 'problem_solved', 'unknown')}",
        f"- Business logic: {_safe_get(protocol_mechanism, 'business_logic', 'unknown')}",
        f"- Token utility: {_safe_get(protocol_mechanism, 'token_utility', 'unknown')}",
        f"- Governance model: {_safe_get(protocol_mechanism, 'governance_model', 'unknown')}",
        f"- Ecosystem position: {_safe_get(protocol_mechanism, 'ecosystem_position', 'unknown')}",
        "",
        "## 5. On-chain and Public Evidence",
        "### Main Contracts",
        _format_contracts(contracts),
        "",
        "### Data Sources",
        _format_data_sources(data_sources),
        "",
        "### Key Metrics",
        _format_metrics(metrics),
        "",
        "## 6. Risk Scoring",
        _format_scoring(
            _safe_get(risk_scoring_result, "dimensions", []),
            total_score,
            rating,
            _safe_get(risk_scoring_result, "rating_explanation", "unknown"),
        ),
        "",
        "## 7. Key Risk Points",
        _format_risk_points(risk_points),
        "",
        "## 8. Evidence Summary",
        _format_evidence_summary(evidence_summary),
        "",
        "## 9. Agent Execution Trace",
        f"- Objective: {_safe_get(research_plan, 'objective', 'unknown')}",
        "- Planned steps:",
        _format_execution_trace(_safe_get(research_plan, "plan", [])),
        "",
        "## 10. Payment and Proof Placeholder",
        "- CAW integration is pending.",
        "- paymentAmountHash will be generated from a placeholder payment summary.",
        "- reportHash and evidenceBundleHash are generated locally.",
        "- Sepolia proof submission will be handled by the blockchain module later.",
        "",
        "## 11. Final Recommendation",
        f"- Rating: {rating}",
        f"- Recommendation: {_recommendation_from_rating(rating)}",
        f"- Demo angle: {_safe_get(demo_notes, 'possible_report_angle', 'unknown')}",
        "",
        "## 12. Disclaimer",
        (
            "This report is a deterministic local demo artifact generated from the provided structured inputs only. "
            "It is suitable for workflow demonstration and internal review, but it is not legal, accounting, or investment advice."
        ),
        "- Known limitations:",
        _bullet_list(_safe_get(demo_notes, "limitations", [])),
        "",
    ]
    return "\n".join(sections)
