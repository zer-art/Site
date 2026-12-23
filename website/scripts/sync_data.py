"""Sync curated public data from ../data/profile.yaml + ../data/portfolio.yaml into src/data.json.

This script intentionally ignores data/resumes.yaml, data/applied.yaml, and
data/cover_letters*.yaml so private job-search data never enters the site bundle.
"""

import json
import sys
from datetime import date, datetime
from pathlib import Path

import yaml

WEBSITE_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = WEBSITE_DIR.parent
DATA_DIR = REPO_ROOT / "data"
PROFILE_PATH = DATA_DIR / "profile.yaml"
PORTFOLIO_PATH = DATA_DIR / "portfolio.yaml"
OUTPUT_PATH = WEBSITE_DIR / "src" / "data.json"

# Fields that should never be published to the public website JSON.
PRIVATE_PROFILE_KEYS = {"custom_summaries", "default_config"}
PRIVATE_PROJECT_KEYS = {"versions", "roles"}


def _to_json_compatible(value):
    if isinstance(value, dict):
        return {str(k): _to_json_compatible(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_json_compatible(item) for item in value]
    if isinstance(value, set):
        return sorted(_to_json_compatible(item) for item in value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    return value


def _load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _match_open_source(item: dict, key: str) -> bool:
    repo_pr = f"{item.get('project', '')} {item.get('pr_number', '')}".strip()
    title = (item.get("title") or "").strip()
    url = (item.get("url") or "").strip()
    return key in (repo_pr, title, url)


def _filter_ordered(items: list[dict], allowlist: list[str], matcher) -> list[dict]:
    selected = []
    seen = set()
    for key in allowlist:
        for idx, item in enumerate(items):
            if idx in seen:
                continue
            if matcher(item, key):
                selected.append(item)
                seen.add(idx)
                break
    return selected


def sync() -> int:
    if not PROFILE_PATH.exists():
        print(f"Error: Profile file not found at {PROFILE_PATH}", file=sys.stderr)
        return 1

    raw_profile = _load_yaml(PROFILE_PATH)
    portfolio_cfg = _load_yaml(PORTFOLIO_PATH)

    profile = {
        k: v for k, v in raw_profile.items() if k not in PRIVATE_PROFILE_KEYS
    }

    if not portfolio_cfg.get("show_phone", False):
        profile.pop("phone", None)
    if not portfolio_cfg.get("show_address", False):
        profile.pop("address", None)

    if portfolio_cfg.get("summary"):
        profile["summary"] = str(portfolio_cfg["summary"]).strip()

    # Clean projects and apply allowlist (preserves order from portfolio.yaml).
    all_projects = [
        {k: v for k, v in p.items() if k not in PRIVATE_PROJECT_KEYS}
        for p in raw_profile.get("projects", [])
    ]
    if "projects" in portfolio_cfg and portfolio_cfg["projects"] is not None:
        allow_projects = [str(n).strip() for n in portfolio_cfg["projects"]]
        public_projects = _filter_ordered(
            all_projects,
            allow_projects,
            lambda item, key: (item.get("name") or "").strip() == key,
        )
    else:
        public_projects = all_projects
    profile["projects"] = public_projects

    # Resolve featured project names (must be a subset of public projects).
    public_names = {p.get("name") for p in public_projects}
    if portfolio_cfg.get("featured_projects"):
        featured_projects = [
            name for name in portfolio_cfg["featured_projects"] if name in public_names
        ]
    else:
        featured_projects = [p.get("name") for p in public_projects[:4]]

    # Filter open source contributions.
    all_os = raw_profile.get("open_source", [])
    if "open_source" in portfolio_cfg and portfolio_cfg["open_source"] is not None:
        allow_os = [str(k).strip() for k in portfolio_cfg["open_source"]]
        public_os = _filter_ordered(all_os, allow_os, _match_open_source)
    else:
        public_os = all_os
    profile["open_source"] = public_os

    # Filter certifications if allowlist provided.
    all_certs = raw_profile.get("certifications", [])
    if "certifications" in portfolio_cfg and portfolio_cfg["certifications"] is not None:
        allow_certs = [str(c).strip() for c in portfolio_cfg["certifications"]]
        profile["certifications"] = _filter_ordered(
            all_certs,
            allow_certs,
            lambda item, key: (item.get("name") or "").strip() == key,
        )

    payload = _to_json_compatible(
        {
            "profile": profile,
            "portfolio": {
                "publicResume": "resume.pdf",
                "featuredProjects": featured_projects,
                "featuredOpenSourceCount": 4,
            },
        }
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    print(
        f"Synced {OUTPUT_PATH.relative_to(REPO_ROOT)} "
        f"({len(public_projects)} projects, {len(featured_projects)} featured, "
        f"{len(public_os)} open-source entries)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(sync())
