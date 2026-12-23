#!/usr/bin/env python3
"""Fetch new repositories and open-source contributions from GitHub into data/profile.yaml."""

import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml
from github import Auth, Github
from github.GithubException import UnknownObjectException

REPO_ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = REPO_ROOT / "data" / "profile.yaml"
DEFAULT_GITHUB_USER = "zer-art"
EXCLUDED_REPOS = {"zer-art", "automl", "auto-cv", "autocv", "cv-notes"}


def _resolve_github_user(profile_data: dict) -> str:
    env_user = os.environ.get("GITHUB_USER")
    if env_user:
        return env_user
    gh_field = str(profile_data.get("github") or "").strip().rstrip("/")
    if gh_field:
        return gh_field.split("/")[-1]
    return DEFAULT_GITHUB_USER


def parse_readme_content(content: str, repo_name: str) -> dict | None:
    """Extract features and metrics from a repository README."""
    try:
        features = re.findall(r"^\s*[-*]\s+(.+)$", content, re.MULTILINE)
        metrics = re.findall(
            r"(\d+\.?\d*%?\s*(?:accuracy|precision|recall|fps|ms|seconds?|users?|lines?|files?))",
            content,
            re.IGNORECASE,
        )
        return {
            "features": features[:5],
            "metrics": metrics[:5],
        }
    except Exception as exc:
        print(f"Error parsing README for {repo_name}: {exc}")
        return None


def _get_latest_date(items: list[dict]) -> datetime:
    latest = datetime(2020, 1, 1, tzinfo=timezone.utc)
    for item in items:
        date_str = item.get("date")
        if not date_str:
            continue
        try:
            dt = datetime.strptime(date_str, "%B %Y").replace(tzinfo=timezone.utc)
            if dt > latest:
                latest = dt
        except ValueError:
            pass
    return latest


def update_profile(github_client: Github) -> None:
    """Fetch new GitHub projects and contributions and append to data/profile.yaml."""
    print(f"Reading {PROFILE_PATH}...")
    if not PROFILE_PATH.exists():
        print(f"Error: {PROFILE_PATH} not found.")
        sys.exit(1)

    with PROFILE_PATH.open("r", encoding="utf-8") as f:
        profile_data = yaml.safe_load(f) or {}

    profile_data.setdefault("projects", [])
    profile_data.setdefault("open_source", [])

    github_user = _resolve_github_user(profile_data)
    latest_os_date = _get_latest_date(profile_data["open_source"])
    latest_proj_date = _get_latest_date(profile_data["projects"])
    start_date = latest_os_date.strftime("%Y-%m-%d")

    print(f"Fetching updates for '{github_user}' since {start_date}...")
    user = github_client.get_user(github_user)

    existing_project_names = {
        p.get("name", "").lower() for p in profile_data["projects"]
    }
    existing_project_urls = {
        (p.get("github") or "").rstrip("/").lower() for p in profile_data["projects"]
    }

    for repo in user.get_repos(type="owner", sort="updated", direction="desc"):
        if repo.name.lower() in EXCLUDED_REPOS or repo.fork:
            continue
        if not repo.description:
            continue

        display_name = repo.name.replace("-", " ").replace("_", " ").title()
        if (
            display_name.lower() in existing_project_names
            or repo.html_url.rstrip("/").lower() in existing_project_urls
        ):
            continue
        if repo.created_at < latest_proj_date:
            continue

        print(f"Processing NEW repo: {repo.name}")
        try:
            readme_content = repo.get_readme().decoded_content.decode("utf-8")
        except UnknownObjectException:
            print(f"  No README found for {repo.name}, skipping.")
            continue

        parsed = parse_readme_content(readme_content, repo.name)
        if not parsed:
            continue

        achievements = [f"Key metric: {m}" for m in parsed["metrics"]] + parsed["features"]
        if not achievements:
            achievements = [repo.description]

        profile_data["projects"].append(
            {
                "name": display_name,
                "description": repo.description,
                "github": repo.html_url,
                "tags": repo.get_topics()[:5],
                "achievements": achievements[:3],
                "date": repo.created_at.strftime("%B %Y"),
            }
        )
        existing_project_names.add(display_name.lower())

    # Fetch Open Source PRs and Issues
    print("Fetching issues and PRs...")
    query_prs = f"author:{github_user} -user:{github_user} is:pr created:>{start_date}"
    query_issues = f"author:{github_user} -user:{github_user} is:issue created:>{start_date}"

    try:
        all_items = list(github_client.search_issues(query_prs)) + list(
            github_client.search_issues(query_issues)
        )
    except Exception as exc:
        print(f"Error fetching contributions: {exc}")
        all_items = []

    existing_keys = {
        f"{c.get('project')}_{c.get('pr_number')}" for c in profile_data["open_source"]
    }
    existing_urls = {
        c.get("url") for c in profile_data["open_source"] if c.get("url")
    }

    for item in all_items:
        repo = item.repository
        key = f"{repo.full_name}_#{item.number}"
        if key in existing_keys or item.html_url in existing_urls:
            continue

        print(f"Processing NEW contribution: {key}")
        profile_data["open_source"].append(
            {
                "project": repo.full_name,
                "title": item.title,
                "pr_number": f"#{item.number}",
                "date": item.created_at.strftime("%B %Y"),
                "status": item.state.title(),
                "description": item.body.strip() if item.body else "No description",
                "url": item.html_url,
            }
        )
        existing_keys.add(key)

    profile_data["open_source"].sort(
        key=lambda x: datetime.strptime(x.get("date", "January 2000"), "%B %Y"),
        reverse=True,
    )

    print(f"Saving to {PROFILE_PATH}...")
    with PROFILE_PATH.open("w", encoding="utf-8") as f:
        yaml.dump(
            profile_data, f, sort_keys=False, default_flow_style=False, allow_unicode=True
        )
    print("Done!")


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        print("Warning: GITHUB_TOKEN not found in environment. Rate limits may apply.")
    client = Github(auth=Auth.Token(token) if token else None)
    update_profile(client)
