"""Sync data/profile.yaml and data/resumes.yaml into src/data.json for the portfolio."""

import json
import shutil
from datetime import date, datetime
from pathlib import Path

import yaml

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PORTFOLIO_DATA_PATH = BASE_DIR / "src" / "data.json"
PUBLIC_DIR = BASE_DIR / "public"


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


def sync() -> int:
    profile_path = DATA_DIR / "profile.yaml"
    resumes_path = DATA_DIR / "resumes.yaml"

    if not profile_path.exists():
        print(f"Error: Profile file not found at {profile_path}")
        return 1

    with profile_path.open("r", encoding="utf-8") as f:
        profile_data = yaml.safe_load(f) or {}

    resumes_config = {}
    if resumes_path.exists():
        with resumes_path.open("r", encoding="utf-8") as f:
            loaded = yaml.safe_load(f) or {}
            resumes_config = loaded.get("resumes", {}) if isinstance(loaded, dict) else {}

    combined = _to_json_compatible({"profile": profile_data, "resumes": resumes_config})

    PORTFOLIO_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with PORTFOLIO_DATA_PATH.open("w", encoding="utf-8") as f:
        json.dump(combined, f, indent=2, ensure_ascii=False)

    # Keep root public/PythonDev_resume.pdf synced if generated in public/resumes/
    primary_pdf = PUBLIC_DIR / "resumes" / "PythonDev_resume.pdf"
    legacy_pdf = PUBLIC_DIR / "PythonDev_resume.pdf"
    if primary_pdf.exists():
        shutil.copy2(primary_pdf, legacy_pdf)

    print(f"Synced {PORTFOLIO_DATA_PATH.relative_to(BASE_DIR)} successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(sync())
