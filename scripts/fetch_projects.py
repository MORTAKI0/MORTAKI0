"""Save this year's commit count for each featured project."""
from __future__ import annotations

import json
import os
from pathlib import Path

import requests

OUTPUT = Path(__file__).resolve().parents[1] / "data" / "projects.json"
PROJECTS = {
    "egawilldoit/Ega-House-Platform": "EGA House",
    "gymtracksaas/gymsas": "GymTrack",
    "egawilldoit/ega-skills": "EGA Skills",
    "egawilldoit/token-observatory": "Token Observatory",
    "egawilldoit/EGA-Software-Factory": "Software Factory",
    "MORTAKI0/hermes-bot-hub": "Hermes Bot Hub",
    "egawilldoit/Qamra": "Qamra",
    "egawilldoit/ShipLoop": "ShipLoop",
}
QUERY = """{user(login:"MORTAKI0"){contributionsCollection{
commitContributionsByRepository(maxRepositories:100){repository{nameWithOwner isPrivate} contributions{totalCount}}}}}"""


def main() -> None:
    response = requests.post(
        "https://api.github.com/graphql",
        json={"query": QUERY},
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
        timeout=30,
    )
    response.raise_for_status()
    body = response.json()
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    rows = body["data"]["user"]["contributionsCollection"]["commitContributionsByRepository"]
    counts = {
        row["repository"]["nameWithOwner"]: row["contributions"]["totalCount"]
        for row in rows
        if not row["repository"]["isPrivate"]
    }
    if not any(repo in counts for repo in PROJECTS):
        raise RuntimeError("GitHub returned no commits for any featured project")
    result = [{"name": name, "commits": counts.get(repo, 0)} for repo, name in PROJECTS.items()]
    result.sort(key=lambda item: -item["commits"])
    OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
