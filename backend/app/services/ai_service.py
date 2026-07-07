"""AI-powered assistance: task breakdown, sprint planning, security recommendations.

Uses Anthropic's Claude API when ANTHROPIC_API_KEY is configured. Falls back to
deterministic heuristics so the app remains fully functional without an API key
(useful for local dev / demos).
"""
import json
from app.core.config import settings

try:
    from anthropic import Anthropic
except ImportError:  # pragma: no cover
    Anthropic = None

OWASP_KEYWORDS = {
    "A01_broken_access_control": ["permission", "role", "access", "auth", "admin"],
    "A02_cryptographic_failures": ["password", "encrypt", "token", "secret", "key"],
    "A03_injection": ["sql", "query", "input", "form", "upload"],
    "A07_identification_auth_failures": ["login", "session", "auth", "mfa"],
    "A09_security_logging_failures": ["log", "audit", "monitor"],
}


def _client() -> "Anthropic | None":
    if Anthropic and settings.ANTHROPIC_API_KEY:
        return Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    return None


def generate_task_breakdown(feature_description: str) -> list[dict]:
    client = _client()
    if client:
        prompt = (
            "Break the following feature into 3-6 concrete engineering subtasks. "
            "Respond ONLY with a JSON array of objects with keys: title, description, "
            "task_type (one of feature/bug/security/chore), estimated_points (1-8 integer).\n\n"
            f"Feature: {feature_description}"
        )
        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        try:
            return json.loads(text.strip().strip("```json").strip("```"))
        except json.JSONDecodeError:
            pass  # fall through to heuristic

    # Deterministic fallback (no API key / parse failure)
    return [
        {"title": f"Design data model for: {feature_description[:60]}", "description": "Define schema and relationships.", "task_type": "feature", "estimated_points": 3},
        {"title": "Implement backend API endpoints", "description": "CRUD endpoints with validation and RBAC checks.", "task_type": "feature", "estimated_points": 5},
        {"title": "Implement frontend UI", "description": "Build components and wire to API.", "task_type": "feature", "estimated_points": 5},
        {"title": "Security review", "description": "Check input validation, authz, and logging for this feature.", "task_type": "security", "estimated_points": 2},
        {"title": "Write tests", "description": "Unit + integration tests covering happy path and edge cases.", "task_type": "chore", "estimated_points": 3},
    ]


def suggest_sprint_plan(tasks: list[dict], capacity_points: int) -> dict:
    """Greedy knapsack-style pick of highest-priority tasks that fit capacity."""
    priority_rank = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    sorted_tasks = sorted(tasks, key=lambda t: priority_rank.get(t.get("priority", "medium"), 2))

    picked, total = [], 0
    for t in sorted_tasks:
        pts = t.get("story_points") or 3
        if total + pts <= capacity_points:
            picked.append(t["id"])
            total += pts

    rationale = (
        f"Selected {len(picked)} task(s) totalling {total}/{capacity_points} points, "
        "prioritizing critical/high priority and security items first."
    )
    return {"recommended_tasks": picked, "rationale": rationale, "total_points": total}


def recommend_security_practices(context: str) -> dict:
    context_lower = context.lower()
    matched_categories = [
        cat for cat, keywords in OWASP_KEYWORDS.items() if any(k in context_lower for k in keywords)
    ] or ["A04_insecure_design"]

    client = _client()
    if client:
        prompt = (
            "Given this development context, list 3-5 concise, actionable security "
            "recommendations (OWASP-aligned). Respond ONLY with a JSON array of strings.\n\n"
            f"Context: {context}"
        )
        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        try:
            recs = json.loads(text.strip().strip("```json").strip("```"))
            return {"recommendations": recs, "relevant_owasp_categories": matched_categories}
        except json.JSONDecodeError:
            pass

    return {
        "recommendations": [
            "Validate and sanitize all user input server-side, never trust client-side checks alone.",
            "Apply least-privilege RBAC checks on every endpoint touching this feature.",
            "Use parameterized queries; never build SQL via string concatenation.",
            "Log security-relevant events (auth, access denials, data changes) to the audit trail.",
            "Add automated tests for authz bypass and injection attempts before merging.",
        ],
        "relevant_owasp_categories": matched_categories,
    }
