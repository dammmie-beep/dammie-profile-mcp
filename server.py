"""Rashiday's professional profile as an MCP server.

Serves public CV information (experience, projects, publications, skills)
so any MCP client (Claude, ChatGPT, Cursor, ...) can look it up.

Run locally:   python server.py            -> http://localhost:8000/mcp
Deploy:        Prefect Horizon / FastMCP Cloud, entrypoint server.py:mcp
"""

import json
import os
from pathlib import Path

from fastmcp import FastMCP

DATA_PATH = Path(__file__).parent / "profile.json"


def load_profile() -> dict:
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)
    data.pop("_note", None)
    return data


PROFILE = load_profile()

mcp = FastMCP(
    name="Dammie Profile",
    instructions=(
        "Public professional profile of Rashidat Damilola Sikiru, an ML engineer "
        "working on African-language AI. Use these tools to answer questions about "
        "her experience, projects, publications and skills. Only state what the "
        "tools return; do not invent results or dates."
    ),
)


# ---------- tools ----------

@mcp.tool
def get_profile_summary() -> dict:
    """Name, headline, location, a short summary and public links."""
    return PROFILE["person"]


@mcp.tool
def get_experience() -> list[dict]:
    """Work history, most recent first, with highlights for each role."""
    return PROFILE["experience"]


@mcp.tool
def list_projects(tag: str | None = None) -> list[dict]:
    """List projects with a one-line summary.

    Args:
        tag: optional filter, e.g. "nlp", "llm", "data-quality", "mlops", "agents".
    """
    projects = PROFILE["projects"]
    if tag:
        t = tag.lower().strip()
        projects = [p for p in projects if t in [x.lower() for x in p.get("tags", [])]]
    return [
        {"name": p["name"], "summary": p["summary"], "tags": p.get("tags", []), "repo": p.get("repo")}
        for p in projects
    ]


@mcp.tool
def get_project(name: str) -> dict:
    """Full details of one project, matched by name (case-insensitive, partial match ok)."""
    q = name.lower().strip()
    for p in PROFILE["projects"]:
        if q == p["name"].lower() or q in p["name"].lower():
            return p
    return {"error": f"No project matching '{name}'.",
            "available": [p["name"] for p in PROFILE["projects"]]}


@mcp.tool
def get_publications() -> list[dict]:
    """Papers and datasets she has authored or contributed to."""
    return PROFILE["publications"]


@mcp.tool
def get_skills_and_background() -> dict:
    """Technical skills, education and training, community roles, and interests."""
    return {
        "skills": PROFILE["skills"],
        "education_and_training": PROFILE["education_and_training"],
        "community": PROFILE["community"],
        "interests": PROFILE["interests"],
    }


def _walk(obj, path=""):
    """Yield (path, text) for every string in the profile."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk(v, f"{path}.{k}" if path else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        yield path, obj


@mcp.tool
def search_profile(query: str, limit: int = 10) -> list[dict]:
    """Keyword search across the whole profile. Returns matching snippets and where they sit.

    Args:
        query: words to look for, e.g. "Pidgin", "RAG", "safety".
        limit: maximum number of results.
    """
    words = [w for w in query.lower().split() if w]
    if not words:
        return []
    scored = []
    for path, text in _walk(PROFILE):
        low = text.lower()
        score = sum(low.count(w) for w in words)
        if score:
            scored.append({"where": path, "text": text, "score": score})
    scored.sort(key=lambda r: r["score"], reverse=True)
    return scored[: max(1, min(limit, 50))]


# ---------- resource: whole CV as markdown ----------

@mcp.resource("profile://cv")
def cv_markdown() -> str:
    """The full profile rendered as a Markdown CV."""
    p = PROFILE
    lines = [f"# {p['person']['name']} ({p['person']['goes_by']})",
             p["person"]["headline"], "", p["person"]["summary"], "", "## Experience"]
    for e in p["experience"]:
        lines.append(f"### {e['role']}, {e['organisation']} ({e['period']})")
        lines += [f"- {h}" for h in e["highlights"]]
    lines.append("\n## Projects")
    for pr in p["projects"]:
        lines.append(f"### {pr['name']}\n{pr['summary']}")
        lines += [f"- {d}" for d in pr.get("details", [])]
    lines.append("\n## Publications")
    lines += [f"- {x['title']} ({x['role']}), {x['venue']}" for x in p["publications"]]
    lines.append("\n## Education and training")
    lines += [f"- {x}" for x in p["education_and_training"]]
    lines.append("\n## Community")
    lines += [f"- {x}" for x in p["community"]]
    return "\n".join(lines)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    mcp.run(transport="http", host="0.0.0.0", port=port)
