"""Structured resume creation tools and OpenAI/Ollama-compatible tool schemas.

Used by:
- resume-tool/agent.py (local AI tool-calling runner for Ollama / LM Studio / vLLM)
- Direct CLI inspection or calls:
    python resume-tool/tools.py --list
    python resume-tool/tools.py --schemas
    python resume-tool/tools.py --call list_resumes --args '{}'
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any, Callable

import yaml

TOOL_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOL_DIR.parent
DATA_DIR = REPO_ROOT / "data"

if str(TOOL_DIR) not in sys.path:
    sys.path.insert(0, str(TOOL_DIR))

import generate as gen  # noqa: E402

PROFILE_PATH = DATA_DIR / "profile.yaml"
RESUMES_PATH = DATA_DIR / "resumes.yaml"
PORTFOLIO_PATH = DATA_DIR / "portfolio.yaml"
COVER_LETTERS_PATH = DATA_DIR / "cover_letters.yaml"
COVER_LETTER_TEMPLATES_PATH = DATA_DIR / "cover_letters_templates.yaml"
APPLIED_PATH = DATA_DIR / "applied.yaml"


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def _save_yaml(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.dump(
            data,
            f,
            sort_keys=False,
            default_flow_style=False,
            allow_unicode=True,
        )


def _all_skills(profile: dict[str, Any]) -> dict[str, str]:
    """Map lowercase skill -> canonical skill name from profile.yaml."""
    canonical: dict[str, str] = {}
    for items in (profile.get("skills") or {}).values():
        for skill in items:
            s = str(skill).strip()
            if s:
                canonical[s.lower()] = s
    return canonical


def _find_project(profile: dict[str, Any], name: str) -> dict[str, Any] | None:
    target = name.strip().lower()
    for proj in profile.get("projects") or []:
        if (proj.get("name") or "").strip().lower() == target:
            return proj
    return None


def _os_identifier(item: dict[str, Any]) -> str:
    return f"{item.get('project', '')} {item.get('pr_number', '')}".strip()


def _match_os_entry(profile: dict[str, Any], key: str) -> dict[str, Any] | None:
    target = key.strip()
    for item in profile.get("open_source") or []:
        if target in (
            _os_identifier(item),
            (item.get("title") or "").strip(),
            (item.get("url") or "").strip(),
        ):
            return item
    return None


# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------


def get_profile_overview() -> dict[str, Any]:
    """Return a compact overview of available items in data/profile.yaml."""
    profile = _load_yaml(PROFILE_PATH)
    portfolio = _load_yaml(PORTFOLIO_PATH)
    projects = [
        {
            "name": p.get("name"),
            "tags": p.get("tags", []),
            "versions": list((p.get("versions") or {}).keys()),
        }
        for p in (profile.get("projects") or [])
    ]
    open_source = [
        {
            "id": _os_identifier(item),
            "title": item.get("title"),
            "status": item.get("status"),
            "date": item.get("date"),
        }
        for item in (profile.get("open_source") or [])
    ]
    return {
        "name": profile.get("name"),
        "public_resume": portfolio.get("public_resume"),
        "custom_summaries": list((profile.get("custom_summaries") or {}).keys()),
        "education": [
            f"{e.get('degree')} - {e.get('institution')}"
            for e in (profile.get("education") or [])
        ],
        "experience": [e.get("organization") for e in (profile.get("experience") or [])],
        "projects": projects,
        "open_source": open_source,
        "skills_by_category": profile.get("skills") or {},
        "certifications": [c.get("name") for c in (profile.get("certifications") or [])],
    }


def get_project(name: str) -> dict[str, Any]:
    """Return full details (including tailored versions) for a project."""
    profile = _load_yaml(PROFILE_PATH)
    proj = _find_project(profile, name)
    if not proj:
        available = [p.get("name") for p in (profile.get("projects") or [])]
        return {"ok": False, "error": f"Project '{name}' not found.", "available": available}
    return {"ok": True, "project": proj}


def upsert_project(
    name: str,
    description: str | None = None,
    achievements: list[str] | None = None,
    tags: list[str] | None = None,
    github: str | None = None,
    url: str | None = None,
    date_label: str | None = None,
    association: str | None = None,
    version_name: str | None = None,
    version_description: str | None = None,
    version_achievements: list[str] | None = None,
) -> dict[str, Any]:
    """Create/update a project or add a tailored version inside data/profile.yaml."""
    profile = _load_yaml(PROFILE_PATH)
    projects = profile.setdefault("projects", [])
    proj = _find_project(profile, name)
    created = False

    if proj is None:
        if version_name:
            return {
                "ok": False,
                "error": f"Cannot add version '{version_name}' because project '{name}' does not exist yet.",
            }
        proj = {"name": name.strip()}
        projects.append(proj)
        created = True

    if version_name:
        versions = proj.setdefault("versions", {})
        entry = versions.setdefault(version_name.strip(), {})
        if version_description is not None:
            entry["description"] = version_description.strip()
        if version_achievements is not None:
            entry["achievements"] = [a.strip() for a in version_achievements if a.strip()]
        _save_yaml(PROFILE_PATH, profile)
        return {
            "ok": True,
            "action": "version_upserted",
            "project": proj["name"],
            "version": version_name.strip(),
        }

    if description is not None:
        proj["description"] = description.strip()
    if achievements is not None:
        proj["achievements"] = [a.strip() for a in achievements if a.strip()]
    if tags is not None:
        proj["tags"] = [t.strip() for t in tags if t.strip()]
    if github is not None:
        proj["github"] = github.strip()
    if url is not None:
        proj["url"] = url.strip()
    if date_label is not None:
        proj["date"] = date_label.strip()
    if association is not None:
        proj["association"] = association.strip()

    _save_yaml(PROFILE_PATH, profile)
    return {
        "ok": True,
        "action": "created" if created else "updated",
        "project": proj["name"],
    }


def list_resumes() -> dict[str, Any]:
    """List all resume configs in data/resumes.yaml."""
    resumes = _load_yaml(RESUMES_PATH).get("resumes") or {}
    portfolio = _load_yaml(PORTFOLIO_PATH)
    public_name = portfolio.get("public_resume")
    items = []
    for name, cfg in resumes.items():
        proj_cfg = cfg.get("projects") or {}
        items.append(
            {
                "name": name,
                "is_public": name == public_name,
                "summary_type": cfg.get("summary_type", "default"),
                "project_count": len(proj_cfg),
                "projects": list(proj_cfg.keys()) if isinstance(proj_cfg, dict) else list(proj_cfg),
                "skill_count": len(cfg.get("skills") or []),
                "open_source_enabled": cfg.get("open_source_enabled", True),
                "open_source_count": len(cfg.get("open_source") or []),
                "certification_count": len(cfg.get("certifications") or []),
            }
        )
    return {"ok": True, "public_resume": public_name, "resumes": items}


def get_resume(name: str) -> dict[str, Any]:
    """Return a single resume config by name."""
    resumes = _load_yaml(RESUMES_PATH).get("resumes") or {}
    if name not in resumes:
        return {"ok": False, "error": f"Resume '{name}' not found.", "available": list(resumes.keys())}
    return {"ok": True, "name": name, "config": resumes[name]}


def upsert_resume(
    name: str,
    summary_type: str | None = None,
    summary_key: str | None = None,
    custom_summary_text: str | None = None,
    projects: dict[str, str] | None = None,
    skills: list[str] | None = None,
    open_source_enabled: bool | None = None,
    open_source: list[str] | None = None,
    certifications: list[str] | None = None,
    experience: list[str] | None = None,
    include_coursework: bool | None = None,
) -> dict[str, Any]:
    """Create or update a tailored resume config in data/resumes.yaml with validation."""
    clean_name = name.strip()
    if not clean_name:
        return {"ok": False, "error": "Resume name must be non-empty."}

    profile = _load_yaml(PROFILE_PATH)
    data = _load_yaml(RESUMES_PATH)
    resumes = data.setdefault("resumes", {})
    existing = resumes.get(clean_name)
    cfg: dict[str, Any] = dict(existing) if existing else {}
    errors: list[str] = []
    warnings: list[str] = []

    if summary_type is not None:
        if summary_type not in ("custom", "preset", "default"):
            errors.append("summary_type must be one of: 'custom', 'preset', 'default'.")
        else:
            cfg["summary_type"] = summary_type
    if summary_key is not None:
        valid_presets = list((profile.get("custom_summaries") or {}).keys())
        if summary_key and summary_key not in valid_presets:
            errors.append(f"Unknown summary_key '{summary_key}'. Valid presets: {valid_presets}")
        else:
            cfg["summary_key"] = summary_key or None
    if custom_summary_text is not None:
        cfg["custom_summary_text"] = custom_summary_text.strip()
        if summary_type is None:
            cfg["summary_type"] = "custom"
            cfg["summary_key"] = None

    if projects is not None:
        validated_projects: dict[str, str] = {}
        for proj_name, version in projects.items():
            proj = _find_project(profile, proj_name)
            if not proj:
                errors.append(
                    f"Unknown project '{proj_name}'. Use get_profile_overview to see exact names."
                )
                continue
            ver = (version or "default").strip()
            if ver != "default" and ver not in (proj.get("versions") or {}):
                errors.append(
                    f"Project '{proj['name']}' has no version '{ver}'. "
                    f"Available: ['default', {', '.join((proj.get('versions') or {}).keys())}]"
                )
                continue
            validated_projects[proj["name"]] = ver
        cfg["projects"] = validated_projects

    if skills is not None:
        skill_map = _all_skills(profile)
        resolved_skills = []
        seen = set()
        for raw in skills:
            key = str(raw).strip().lower()
            if key in skill_map:
                canon = skill_map[key]
                if canon not in seen:
                    resolved_skills.append(canon)
                    seen.add(canon)
            else:
                warnings.append(f"Skipped unknown skill '{raw}' (not in data/profile.yaml).")
        cfg["skills"] = resolved_skills

    if open_source_enabled is not None:
        cfg["open_source_enabled"] = bool(open_source_enabled)

    if open_source is not None:
        valid_os = []
        for entry in open_source:
            matched = _match_os_entry(profile, str(entry))
            if not matched:
                errors.append(
                    f"Unknown open_source entry '{entry}'. Use IDs like 'org/repo #123' or exact titles."
                )
                continue
            valid_os.append(_os_identifier(matched))
        cfg["open_source"] = valid_os

    if certifications is not None:
        cert_names = {c.get("name") for c in (profile.get("certifications") or [])}
        valid_certs = []
        for c in certifications:
            if c not in cert_names:
                errors.append(f"Unknown certification '{c}'. Available: {sorted(cert_names)}")
            else:
                valid_certs.append(c)
        cfg["certifications"] = valid_certs

    if experience is not None:
        exp_orgs = {e.get("organization") for e in (profile.get("experience") or [])}
        valid_exp = []
        for org in experience:
            if org not in exp_orgs:
                errors.append(f"Unknown experience organization '{org}'. Available: {sorted(exp_orgs)}")
            else:
                valid_exp.append(org)
        cfg["experience"] = valid_exp

    if include_coursework is not None:
        cfg["include_coursework"] = bool(include_coursework)

    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings}

    resumes[clean_name] = cfg
    _save_yaml(RESUMES_PATH, data)
    return {
        "ok": True,
        "action": "updated" if existing else "created",
        "name": clean_name,
        "warnings": warnings,
        "config": cfg,
    }


def delete_resume(name: str) -> dict[str, Any]:
    """Delete a resume config from data/resumes.yaml (protects the public resume)."""
    portfolio = _load_yaml(PORTFOLIO_PATH)
    if name == portfolio.get("public_resume"):
        return {
            "ok": False,
            "error": f"'{name}' is currently the public website resume. Switch it via publish_public_resume first.",
        }
    data = _load_yaml(RESUMES_PATH)
    resumes = data.get("resumes") or {}
    if name not in resumes:
        return {"ok": False, "error": f"Resume '{name}' not found."}
    del resumes[name]
    _save_yaml(RESUMES_PATH, data)
    return {"ok": True, "deleted": name}


def build_resume(name: str, strict: bool = False, output_filename: str | None = None) -> dict[str, Any]:
    """Build a 1-page PDF resume into resume-tool/output/resumes/."""
    custom_path = None
    if output_filename:
        fname = output_filename if output_filename.endswith(".pdf") else f"{output_filename}.pdf"
        custom_path = gen.OUTPUT_DIR / "resumes" / fname
    try:
        result = gen.render_resume_by_name(name=name, output_path=custom_path, strict=strict)
        return {"ok": True, **result}
    except (FileNotFoundError, KeyError, RuntimeError) as exc:
        return {"ok": False, "error": str(exc)}


def publish_public_resume(name: str | None = None, strict: bool = False) -> dict[str, Any]:
    """Optionally update data/portfolio.yaml's public_resume and build website/public/resume.pdf."""
    if name:
        resumes = _load_yaml(RESUMES_PATH).get("resumes") or {}
        if name not in resumes and name != "default":
            return {"ok": False, "error": f"Resume '{name}' not found.", "available": list(resumes.keys())}
        portfolio = _load_yaml(PORTFOLIO_PATH)
        portfolio["public_resume"] = name
        _save_yaml(PORTFOLIO_PATH, portfolio)
    try:
        result = gen.publish_public_resume(name=name, strict=strict)
        return {"ok": True, **result}
    except (FileNotFoundError, KeyError, RuntimeError) as exc:
        return {"ok": False, "error": str(exc)}


def list_cover_letter_templates() -> dict[str, Any]:
    """List available cover letter templates and existing cover letter configs."""
    templates = _load_yaml(COVER_LETTER_TEMPLATES_PATH).get("templates") or {}
    configs = _load_yaml(COVER_LETTERS_PATH).get("cover_letters") or {}
    return {
        "ok": True,
        "templates": list(templates.keys()),
        "cover_letters": configs,
    }


def upsert_cover_letter(
    name: str,
    company: str,
    role: str = "",
    company_location: str = "",
    hiring_manager: str = "Hiring Manager",
    date_label: str | None = None,
    template: str = "general",
) -> dict[str, Any]:
    """Create or update a cover letter config in data/cover_letters.yaml."""
    templates = _load_yaml(COVER_LETTER_TEMPLATES_PATH).get("templates") or {}
    if template not in templates:
        return {
            "ok": False,
            "error": f"Unknown template '{template}'. Available: {list(templates.keys())}",
        }
    data = _load_yaml(COVER_LETTERS_PATH)
    cl_map = data.setdefault("cover_letters", {})
    cl_map[name.strip()] = {
        "company": company.strip(),
        "role": role.strip(),
        "company_location": company_location.strip(),
        "hiring_manager": hiring_manager.strip(),
        "date": date_label or date.today().strftime("%B %d, %Y"),
        "template": template,
    }
    _save_yaml(COVER_LETTERS_PATH, data)
    return {"ok": True, "name": name.strip(), "config": cl_map[name.strip()]}


def build_cover_letter(name: str, strict: bool = False) -> dict[str, Any]:
    """Render a cover letter PDF into resume-tool/output/cover_letters/."""
    try:
        result = gen.render_cover_letter_by_name(cl_name=name, strict=strict)
        return {"ok": True, **result}
    except (FileNotFoundError, KeyError, RuntimeError) as exc:
        return {"ok": False, "error": str(exc)}


def log_application(
    company: str,
    position: str,
    resume_name: str = "",
    link: str = "",
    location: str = "",
    status: str = "Applied",
    date_label: str | None = None,
) -> dict[str, Any]:
    """Append a job application record to data/applied.yaml."""
    data = _load_yaml(APPLIED_PATH)
    apps = data.setdefault("applications", [])
    resume_path = f"resume-tool/output/resumes/{resume_name}_resume.pdf" if resume_name else ""
    entry = {
        "company": company.strip(),
        "position": position.strip(),
        "resume_path": resume_path,
        "link": link.strip(),
        "date": date_label or date.today().isoformat(),
        "location": location.strip(),
        "status": status.strip(),
    }
    apps.append(entry)
    _save_yaml(APPLIED_PATH, data)
    return {"ok": True, "application": entry, "total_applications": len(apps)}


# ---------------------------------------------------------------------------
# Registry + OpenAI/Ollama-compatible JSON schemas
# ---------------------------------------------------------------------------

TOOL_FUNCTIONS: dict[str, Callable[..., dict[str, Any]]] = {
    "get_profile_overview": get_profile_overview,
    "get_project": get_project,
    "upsert_project": upsert_project,
    "list_resumes": list_resumes,
    "get_resume": get_resume,
    "upsert_resume": upsert_resume,
    "delete_resume": delete_resume,
    "build_resume": build_resume,
    "publish_public_resume": publish_public_resume,
    "list_cover_letter_templates": list_cover_letter_templates,
    "upsert_cover_letter": upsert_cover_letter,
    "build_cover_letter": build_cover_letter,
    "log_application": log_application,
}

TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_profile_overview",
            "description": "Inspect available projects (and their versions), open source PR IDs, skills by category, experience orgs, certifications, and preset summaries from data/profile.yaml. Always call this before creating or updating a tailored resume.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_project",
            "description": "Read full details, achievements, tags, and tailored versions of a specific project.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Project name from get_profile_overview."},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "upsert_project",
            "description": "Add a new project or add/update a tailored version of an existing project in data/profile.yaml.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Exact project name."},
                    "description": {"type": "string"},
                    "achievements": {"type": "array", "items": {"type": "string"}},
                    "tags": {"type": "array", "items": {"type": "string"}},
                    "github": {"type": "string"},
                    "url": {"type": "string"},
                    "date_label": {"type": "string", "description": "e.g. 'December 2026'."},
                    "association": {"type": "string"},
                    "version_name": {"type": "string", "description": "If set, adds/updates a tailored version under this key."},
                    "version_description": {"type": "string"},
                    "version_achievements": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_resumes",
            "description": "List all saved resume configurations in data/resumes.yaml and which one is public.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_resume",
            "description": "Get the full YAML configuration of an existing resume.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Resume config name."},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "upsert_resume",
            "description": "Create or update a tailored 1-page resume config in data/resumes.yaml. Validates projects, versions, open source IDs, certifications, and experience orgs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Short key such as 'backend_dev' or 'acme_ml'."},
                    "summary_type": {"type": "string", "enum": ["custom", "preset", "default"]},
                    "summary_key": {"type": "string", "description": "Preset key when summary_type is 'preset'."},
                    "custom_summary_text": {"type": "string", "description": "Tailored summary text when summary_type is 'custom'."},
                    "projects": {
                        "type": "object",
                        "description": "Map of exact project name -> version key (usually 'default'). Aim for 2-3 projects to fit 1 page.",
                        "additionalProperties": {"type": "string"},
                    },
                    "skills": {"type": "array", "items": {"type": "string"}, "description": "Selected skill names from profile.yaml."},
                    "open_source_enabled": {"type": "boolean"},
                    "open_source": {"type": "array", "items": {"type": "string"}, "description": "Open source IDs like 'google-deepmind/optax #1514'."},
                    "certifications": {"type": "array", "items": {"type": "string"}},
                    "experience": {"type": "array", "items": {"type": "string"}, "description": "Optional filter list of organization names."},
                    "include_coursework": {"type": "boolean"},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_resume",
            "description": "Delete a tailored resume config from data/resumes.yaml (cannot delete the active public resume).",
            "parameters": {
                "type": "object",
                "properties": {"name": {"type": "string"}},
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "build_resume",
            "description": "Render a named resume config to a 1-page PDF in resume-tool/output/resumes/.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Resume config name (or 'default')."},
                    "strict": {"type": "boolean", "description": "If true, fail without shrinking font if >1 page."},
                    "output_filename": {"type": "string", "description": "Optional custom PDF filename."},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "publish_public_resume",
            "description": "Build the single public website resume to website/public/resume.pdf, optionally changing public_resume in data/portfolio.yaml.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Optional resume config name to make public."},
                    "strict": {"type": "boolean"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_cover_letter_templates",
            "description": "List available cover letter templates and existing cover letter configs.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "upsert_cover_letter",
            "description": "Create or update a cover letter config in data/cover_letters.yaml.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "company": {"type": "string"},
                    "role": {"type": "string"},
                    "company_location": {"type": "string"},
                    "hiring_manager": {"type": "string"},
                    "date_label": {"type": "string"},
                    "template": {"type": "string"},
                },
                "required": ["name", "company"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "build_cover_letter",
            "description": "Render a cover letter PDF into resume-tool/output/cover_letters/.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "strict": {"type": "boolean"},
                },
                "required": ["name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "log_application",
            "description": "Record a submitted job application in data/applied.yaml.",
            "parameters": {
                "type": "object",
                "properties": {
                    "company": {"type": "string"},
                    "position": {"type": "string"},
                    "resume_name": {"type": "string"},
                    "link": {"type": "string"},
                    "location": {"type": "string"},
                    "status": {"type": "string"},
                    "date_label": {"type": "string"},
                },
                "required": ["company", "position"],
            },
        },
    },
]


def call_tool(name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    """Execute a registered tool by name with validated keyword arguments."""
    fn = TOOL_FUNCTIONS.get(name)
    if not fn:
        return {
            "ok": False,
            "error": f"Unknown tool '{name}'. Available: {', '.join(TOOL_FUNCTIONS.keys())}",
        }
    try:
        return fn(**(arguments or {}))
    except TypeError as exc:
        return {"ok": False, "error": f"Invalid arguments for '{name}': {exc}"}
    except Exception as exc:
        return {"ok": False, "error": f"Tool '{name}' failed: {exc}"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Resume creation tools registry & CLI runner.")
    parser.add_argument("--list", action="store_true", help="List available tool names and descriptions.")
    parser.add_argument("--schemas", action="store_true", help="Print OpenAI/Ollama JSON tool schemas.")
    parser.add_argument("--call", help="Execute a single tool by name.")
    parser.add_argument("--args", default="{}", help="JSON object of arguments for --call.")
    args = parser.parse_args()

    if args.list:
        for schema in TOOL_SCHEMAS:
            fn = schema["function"]
            print(f"- {fn['name']}: {fn['description']}")
        return 0

    if args.schemas:
        print(json.dumps(TOOL_SCHEMAS, indent=2))
        return 0

    if args.call:
        try:
            parsed_args = json.loads(args.args)
        except json.JSONDecodeError as exc:
            print(json.dumps({"ok": False, "error": f"Invalid JSON args: {exc}"}))
            return 1
        result = call_tool(args.call, parsed_args)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result.get("ok", True) else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
