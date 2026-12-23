"""Direct YAML -> HTML/CSS -> WeasyPrint PDF generator for resumes and cover letters."""

import argparse
import html
import re
import sys
from pathlib import Path

import yaml
from weasyprint import CSS, HTML

TOOL_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOL_DIR.parent
DATA_DIR = REPO_ROOT / "data"
TEMPLATES_DIR = TOOL_DIR / "templates"
OUTPUT_DIR = TOOL_DIR / "output"
PUBLIC_RESUME_PATH = REPO_ROOT / "website" / "public" / "resume.pdf"

METRIC_PATTERNS = [
    r"(\d+(?:\.\d+)?%)",
    r"((?:(?:&lt;|~)\s*)?\d+(?:\.\d+)?\s*(?:seconds?|ms|s|FPS|minutes?|hours?/week|query permutations))",
    r"(NDCG@\d+)",
    r"(\d+\+\s+(?:sources|categories|samples))",
]

# Progressive safe layout tightening steps used only if a resume overflows 1 page.
ONE_PAGE_FIT_STEPS = [
    ("default", ""),
    (
        "fit-1 (8.5pt)",
        "@page { margin: 0.40cm 0.50cm; } body { font-size: 8.5pt; line-height: 1.15; } h2 { margin-top: 5.5px; margin-bottom: 3px; } h3 { margin-top: 4px; }",
    ),
    (
        "fit-2 (8.2pt)",
        "@page { margin: 0.36cm 0.48cm; } body { font-size: 8.2pt; line-height: 1.13; } h1 { font-size: 13pt; margin-bottom: 4px; } h2 { font-size: 10.2pt; margin-top: 4.5px; margin-bottom: 2.5px; } h3 { font-size: 9.3pt; margin-top: 3.5px; } li { line-height: 1.16; }",
    ),
    (
        "fit-3 (7.9pt floor)",
        "@page { margin: 0.32cm 0.45cm; } body { font-size: 7.9pt; line-height: 1.10; } h1 { font-size: 12.5pt; margin-bottom: 3px; } h2 { font-size: 9.8pt; margin-top: 4px; margin-bottom: 2px; } h3 { font-size: 9pt; margin-top: 3px; } li { line-height: 1.12; }",
    ),
]


def load_yaml(path: Path) -> dict:
    """Load a YAML file safely, returning an empty dict if missing."""
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        try:
            return yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            print(f"Error parsing YAML {path}: {exc}", file=sys.stderr)
            sys.exit(1)


def format_inline(text: str, highlight_metrics: bool = False) -> str:
    """Escape text and render inline **bold**, [label](url), and optional metrics as HTML."""
    if not text:
        return ""
    escaped = html.escape(str(text).strip(), quote=False)

    # Convert [label](url) links and **bold** spans cleanly.
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)

    if not highlight_metrics:
        return escaped

    # Highlight metrics only in plain text segments outside existing HTML tags.
    parts = re.split(r"(<(?:a|strong)\b[^>]*>.*?</(?:a|strong)>)", escaped)
    for i, part in enumerate(parts):
        if i % 2 == 0 and part:
            for pattern in METRIC_PATTERNS:
                part = re.sub(
                    pattern,
                    r"<strong>\1</strong>",
                    part,
                    flags=re.IGNORECASE,
                )
            parts[i] = re.sub(r"<strong>(<strong>.*?</strong>)</strong>", r"\1", part)
    return "".join(parts)


def _link_badge(label: str, url: str) -> str:
    return f'<a href="{html.escape(url, quote=True)}">[{html.escape(label)}]</a>'


def _select_summary(profile: dict, config: dict | None) -> str:
    summary_text = profile.get("summary", "")
    if not config:
        return summary_text
    summary_type = config.get("summary_type")
    if summary_type == "custom" and config.get("custom_summary_text"):
        return config["custom_summary_text"]
    if summary_type == "preset" and config.get("summary_key"):
        return profile.get("custom_summaries", {}).get(
            config["summary_key"], summary_text
        )
    return summary_text


def _matches_open_source(item: dict, allowed_filters: list) -> bool:
    title = (item.get("title") or "").strip()
    url = (item.get("url") or "").strip()
    repo_pr = f"{item.get('project', '')} {item.get('pr_number', '')}".strip()
    return any(f in (title, url, repo_pr) for f in allowed_filters)


def build_resume_html(profile: dict, config: dict | None) -> str:
    """Build complete resume HTML directly from profile and optional role config."""
    parts = [f"<h1>{html.escape(profile.get('name', 'Name'))}</h1>"]

    contact = []
    if profile.get("email"):
        contact.append(f"<strong>Email:</strong> {html.escape(str(profile['email']))}")
    if profile.get("phone"):
        contact.append(f"<strong>Phone:</strong> {html.escape(str(profile['phone']))}")
    if profile.get("location"):
        contact.append(
            f"<strong>Location:</strong> {html.escape(str(profile['location']))}"
        )
    for key, label in (
        ("linkedin", "LinkedIn"),
        ("github", "GitHub"),
        ("leetcode", "LeetCode"),
        ("website", "Portfolio"),
    ):
        val = profile.get(key)
        if val:
            href = val if str(val).startswith("http") else f"https://{val}"
            contact.append(
                f'<strong>{label}:</strong> <a href="{html.escape(href, quote=True)}">{html.escape(str(val))}</a>'
            )
    if contact:
        parts.append(f'<p class="contact">{" | ".join(contact)}</p>')

    summary_text = _select_summary(profile, config)
    if summary_text:
        parts.append("<h2>Professional Summary</h2>")
        parts.append(f"<p>{format_inline(summary_text)}</p>")

    # Education
    if profile.get("education") and (not config or config.get("education", True)):
        parts.append("<h2>Education</h2>")
        include_coursework = config.get("include_coursework", True) if config else True
        for edu in profile["education"]:
            header = (
                f"{html.escape(edu.get('degree', 'Degree'))} - "
                f"{html.escape(edu.get('institution', 'Institution'))} | "
                f"{html.escape(edu.get('duration', 'Date'))} | "
                f"{html.escape(edu.get('location', ''))}"
            )
            parts.append(f"<h3>{header}</h3>")

            bullets = []
            if edu.get("cgpa"):
                bullets.append(
                    f"<li><strong>CGPA:</strong> {html.escape(str(edu['cgpa']))}</li>"
                )
            if include_coursework and edu.get("coursework"):
                cw = ", ".join(html.escape(str(c)) for c in edu["coursework"])
                bullets.append(f"<li><strong>Coursework:</strong> {cw}</li>")
            if bullets:
                parts.append(f"<ul>{''.join(bullets)}</ul>")

            if edu.get("achievements"):
                parts.append('<p class="achievements-label"><strong>Achievements:</strong></p>')
                ach_items = "".join(
                    f"<li>{format_inline(ach)}</li>" for ach in edu["achievements"]
                )
                parts.append(
                    f'<div class="education-achievements"><ul>{ach_items}</ul></div>'
                )

    # Skills
    if profile.get("skills"):
        selected_skills = (
            {s.strip().lower() for s in config["skills"]}
            if config and config.get("skills") is not None
            else None
        )
        skill_items = []
        for category, items in profile["skills"].items():
            filtered = (
                [s for s in items if s.strip().lower() in selected_skills]
                if selected_skills is not None
                else items
            )
            if filtered:
                cat_label = html.escape(category.replace("_", " "))
                joined = ", ".join(html.escape(str(s).strip()) for s in filtered)
                skill_items.append(f"<li><strong>{cat_label}:</strong> {joined}</li>")
        if skill_items:
            parts.append("<h2>Skills</h2>")
            parts.append(
                f'<div class="skills-columns"><ul>{"".join(skill_items)}</ul></div>'
            )

    # Experience
    if profile.get("experience"):
        exp_filter = config.get("experience") if config else None
        experiences = profile["experience"]
        if isinstance(exp_filter, list):
            experiences = [
                e for e in experiences if e.get("organization") in exp_filter
            ]
        if experiences:
            parts.append("<h2>Experience</h2>")
            for exp in experiences:
                header = (
                    f"{html.escape(exp.get('position', 'Role'))} - "
                    f"{html.escape(exp.get('organization', 'Company'))} | "
                    f"{html.escape(exp.get('duration', 'Date'))} | "
                    f"{html.escape(exp.get('location', ''))}"
                )
                url = (
                    exp.get("url")
                    or exp.get("link")
                    or exp.get("github")
                    or exp.get("website")
                )
                if url:
                    header += f" {_link_badge('Certificate', url)}"
                parts.append(f"<h3>{header}</h3>")
                if exp.get("achievements"):
                    items = "".join(
                        f"<li>{format_inline(ach)}</li>" for ach in exp["achievements"]
                    )
                    parts.append(f"<ul>{items}</ul>")

    # Projects
    if profile.get("projects"):
        proj_cfg = config.get("projects") if config else None
        projects = profile["projects"]
        if proj_cfg is not None:
            allowed_names = (
                proj_cfg if isinstance(proj_cfg, list) else list(proj_cfg.keys())
            )
            projects = [p for p in projects if p.get("name") in allowed_names]
        if projects:
            parts.append("<h2>Projects</h2>")
            for proj in projects:
                version = (
                    proj_cfg.get(proj.get("name"), "default")
                    if isinstance(proj_cfg, dict)
                    else "default"
                )
                display = proj.copy()
                if version != "default" and version in proj.get("versions", {}):
                    display.update(proj["versions"][version])

                details = [
                    html.escape(str(display[k]))
                    for k in ("date", "association")
                    if display.get(k)
                ]
                header = html.escape(display.get("name", "Project"))
                if details:
                    header += f" | {' | '.join(details)}"
                if display.get("github"):
                    header += f" {_link_badge('Github', display['github'])}"
                if display.get("url"):
                    header += f" {_link_badge('Live', display['url'])}"
                parts.append(f"<h3>{header}</h3>")

                if display.get("description"):
                    parts.append(
                        f"<p>{format_inline(display['description'], highlight_metrics=True)}</p>"
                    )
                if display.get("achievements"):
                    items = "".join(
                        f"<li>{format_inline(ach, highlight_metrics=True)}</li>"
                        for ach in display["achievements"]
                    )
                    parts.append(f"<ul>{items}</ul>")
                if display.get("tags"):
                    tags = ", ".join(html.escape(str(t)) for t in display["tags"])
                    parts.append(f"<p><strong>Tech Stack:</strong> {tags}</p>")

    # Open Source
    os_enabled = config.get("open_source_enabled", True) if config else True
    os_filter = config.get("open_source") if config else None
    if os_enabled and profile.get("open_source"):
        os_items = profile["open_source"]
        if os_filter is not None:
            os_items = [i for i in os_items if _matches_open_source(i, os_filter)]
        if os_items:
            parts.append("<h2>Open Source Contributions</h2>")
            for item in os_items:
                title = f"{item.get('project', '')} {item.get('pr_number', '')}".strip()
                details = [
                    html.escape(str(item[k]))
                    for k in ("date", "status")
                    if item.get(k)
                ]
                header = html.escape(title)
                if details:
                    header += f" | {' | '.join(details)}"
                if item.get("url"):
                    header += f" {_link_badge('Github', item['url'])}"
                parts.append(f"<h3>{header}</h3>")
                if item.get("description"):
                    parts.append(f"<p>{format_inline(item['description'])}</p>")
                if item.get("achievements"):
                    items = "".join(
                        f"<li>{format_inline(ach)}</li>" for ach in item["achievements"]
                    )
                    parts.append(f"<ul>{items}</ul>")

    # Certifications
    if profile.get("certifications"):
        cert_filter = config.get("certifications") if config else None
        certs = profile["certifications"]
        if cert_filter is not None:
            certs = [c for c in certs if c.get("name") in cert_filter]
        if certs:
            parts.append("<h2>Certifications</h2>")
            cert_items = []
            for cert in certs:
                badge = (
                    f" {_link_badge('Certificate', cert['credential_url'])}"
                    if cert.get("credential_url")
                    else ""
                )
                cert_items.append(
                    f"<li><strong>{html.escape(cert.get('name', ''))}</strong> - "
                    f"{html.escape(cert.get('issuer', ''))} "
                    f"({html.escape(cert.get('date', ''))}){badge}</li>"
                )
            parts.append(
                f'<div class="certifications-columns"><ul>{"".join(cert_items)}</ul></div>'
            )

    # Languages
    if profile.get("languages"):
        langs = ", ".join(
            f"{html.escape(str(l.get('language')))} ({html.escape(str(l.get('proficiency')))})"
            for l in profile["languages"]
        )
        parts.append("<h2>Languages</h2>")
        parts.append(f"<p>{langs}</p>")

    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'></head>"
        f"<body>{''.join(parts)}</body></html>"
    )


def build_cover_letter_html(profile: dict, templates_data: dict, config: dict) -> str:
    """Build cover letter HTML directly from template string and config."""
    templates = templates_data.get("templates", {})
    template_name = config.get("template", "default")
    template_text = templates.get(template_name, templates.get("default", ""))
    if not template_text:
        raise ValueError(f"Cover letter template '{template_name}' not found.")

    mapping = {
        "name": profile.get("name", "Your Name"),
        "email": profile.get("email", ""),
        "phone": profile.get("phone", ""),
        "location": profile.get("location", ""),
        "linkedin": profile.get("linkedin", ""),
        "date": config.get("date", ""),
        "company": config.get("company", ""),
        "company_location": config.get("company_location", ""),
        "hiring_manager": config.get("hiring_manager", "Hiring Manager"),
        "role": config.get("role", ""),
    }
    for key, val in mapping.items():
        template_text = template_text.replace(f"{{{key}}}", str(val))

    paragraphs = []
    for block in re.split(r"\n\s*\n", template_text.strip()):
        lines = [format_inline(line) for line in block.splitlines() if line.strip()]
        if lines:
            paragraphs.append(f"<p>{'<br>'.join(lines)}</p>")

    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'></head>"
        f"<body>{''.join(paragraphs)}</body></html>"
    )


def render_pdf(
    html_str: str,
    base_css: str,
    output_path: Path,
    max_pages: int | None = 1,
    strict: bool = False,
) -> tuple[int, str]:
    """Render HTML to PDF in memory, enforcing max_pages when set."""
    html_doc = HTML(string=html_str)
    steps = ONE_PAGE_FIT_STEPS[:1] if (strict or max_pages != 1) else ONE_PAGE_FIT_STEPS

    last_pages = 0
    for label, override_css in steps:
        stylesheets = [CSS(string=base_css)]
        if override_css:
            stylesheets.append(CSS(string=override_css))
        rendered = html_doc.render(stylesheets=stylesheets)
        last_pages = len(rendered.pages)
        if max_pages is None or last_pages <= max_pages:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            rendered.write_pdf(output_path)
            return last_pages, label

    raise RuntimeError(
        f"Page limit exceeded ({last_pages} pages > max {max_pages}). "
        "Trim projects, skills, or open-source items in data/resumes.yaml."
    )


def render_resume_by_name(
    name: str,
    profile: dict | None = None,
    resumes_cfg: dict | None = None,
    css_path: Path | None = None,
    output_path: Path | None = None,
    strict: bool = False,
) -> dict:
    """Render a named resume config to PDF and return structured result info."""
    if profile is None:
        profile = load_yaml(DATA_DIR / "profile.yaml")
    if resumes_cfg is None:
        resumes_cfg = load_yaml(DATA_DIR / "resumes.yaml").get("resumes", {})
    if css_path is None:
        css_path = TEMPLATES_DIR / "resume.css"
    if not css_path.exists():
        raise FileNotFoundError(f"CSS file not found at {css_path}")

    if name == "default":
        config = None
    else:
        if name not in resumes_cfg:
            available = ", ".join(resumes_cfg.keys()) or "(none)"
            raise KeyError(
                f"Resume config '{name}' not found in data/resumes.yaml. Available: {available}"
            )
        config = resumes_cfg[name]

    if output_path is None:
        output_path = OUTPUT_DIR / "resumes" / f"{name}_resume.pdf"

    html_str = build_resume_html(profile, config)
    pages, fit_label = render_pdf(
        html_str,
        css_path.read_text(encoding="utf-8"),
        output_path,
        max_pages=1,
        strict=strict,
    )
    return {
        "name": name,
        "output_path": str(output_path.relative_to(REPO_ROOT)),
        "pages": pages,
        "fit_step": fit_label,
    }


def publish_public_resume(
    name: str | None = None,
    strict: bool = False,
) -> dict:
    """Render the single public resume PDF into website/public/resume.pdf."""
    portfolio_cfg = load_yaml(DATA_DIR / "portfolio.yaml")
    target_name = name or portfolio_cfg.get("public_resume") or "default"
    return render_resume_by_name(
        name=target_name,
        output_path=PUBLIC_RESUME_PATH,
        strict=strict,
    )


def render_cover_letter_by_name(
    cl_name: str,
    profile: dict | None = None,
    css_path: Path | None = None,
    output_path: Path | None = None,
    strict: bool = False,
) -> dict:
    """Render a named cover letter config to PDF and return structured result info."""
    if profile is None:
        profile = load_yaml(DATA_DIR / "profile.yaml")
    if css_path is None:
        css_path = TEMPLATES_DIR / "cover_letter.css"
    if not css_path.exists():
        raise FileNotFoundError(f"CSS file not found at {css_path}")

    templates_data = load_yaml(DATA_DIR / "cover_letters_templates.yaml")
    cl_configs = load_yaml(DATA_DIR / "cover_letters.yaml").get("cover_letters", {})
    if cl_name not in cl_configs:
        available = ", ".join(cl_configs.keys()) or "(none)"
        raise KeyError(
            f"Cover letter config '{cl_name}' not found in data/cover_letters.yaml. Available: {available}"
        )

    if output_path is None:
        output_path = OUTPUT_DIR / "cover_letters" / f"{cl_name}_cl.pdf"

    html_str = build_cover_letter_html(profile, templates_data, cl_configs[cl_name])
    pages, fit_label = render_pdf(
        html_str,
        css_path.read_text(encoding="utf-8"),
        output_path,
        max_pages=1 if strict else None,
        strict=strict,
    )
    return {
        "name": cl_name,
        "output_path": str(output_path.relative_to(REPO_ROOT)),
        "pages": pages,
        "fit_step": fit_label,
    }


def generate_resumes(
    profile: dict,
    resumes_cfg: dict,
    names: list[str],
    css_path: Path,
    output_override: str | None,
    strict: bool,
) -> int:
    """Generate one or more resume PDFs into resume-tool/output/resumes/; returns failure count."""
    failures = 0
    for name in names:
        custom_path = None
        if output_override and len(names) == 1:
            filename = output_override if output_override.endswith(".pdf") else f"{output_override}.pdf"
            custom_path = Path(filename) if Path(filename).is_absolute() else OUTPUT_DIR / "resumes" / filename
        try:
            result = render_resume_by_name(
                name=name,
                profile=profile,
                resumes_cfg=resumes_cfg,
                css_path=css_path,
                output_path=custom_path,
                strict=strict,
            )
            fit_note = "" if result["fit_step"] == "default" else f" [{result['fit_step']}]"
            print(f"OK   {result['output_path']} ({result['pages']} page{fit_note})")
        except (FileNotFoundError, KeyError, RuntimeError) as exc:
            print(f"FAIL {name}: {exc}", file=sys.stderr)
            failures += 1
    return failures


def generate_cover_letter(
    profile: dict,
    cl_name: str,
    css_path: Path,
    output_override: str | None,
    strict: bool,
) -> int:
    """Generate a single cover letter PDF; returns 0 on success, 1 on failure."""
    custom_path = None
    if output_override:
        filename = output_override if output_override.endswith(".pdf") else f"{output_override}.pdf"
        custom_path = Path(filename) if Path(filename).is_absolute() else OUTPUT_DIR / "cover_letters" / filename
    try:
        result = render_cover_letter_by_name(
            cl_name=cl_name,
            profile=profile,
            css_path=css_path,
            output_path=custom_path,
            strict=strict,
        )
        warn = " [WARNING: >1 page]" if result["pages"] > 1 else ""
        print(f"OK   {result['output_path']} ({result['pages']} page(s)){warn}")
        return 0
    except (FileNotFoundError, KeyError, RuntimeError) as exc:
        print(f"FAIL {cl_name}: {exc}", file=sys.stderr)
        return 1


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate 1-page PDF resumes and cover letters from YAML."
    )
    parser.add_argument("--resume", help="Resume config name from data/resumes.yaml")
    parser.add_argument(
        "--all", action="store_true", help="Generate all resumes in data/resumes.yaml"
    )
    parser.add_argument(
        "--cl", help="Cover letter config name from data/cover_letters.yaml"
    )
    parser.add_argument(
        "--list", action="store_true", help="List available resume and cover letter configs"
    )
    parser.add_argument(
        "--publish-public",
        action="store_true",
        help="Build the single public resume (from data/portfolio.yaml) to website/public/resume.pdf",
    )
    parser.add_argument("--output", help="Custom output PDF filename (single build)")
    parser.add_argument("--css", help="Custom CSS file path")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Disable auto-fit shrinking and fail immediately if >1 page",
    )
    args = parser.parse_args()

    profile_path = DATA_DIR / "profile.yaml"
    if not profile_path.exists():
        print(f"Error: Profile file not found at {profile_path}", file=sys.stderr)
        return 1

    profile = load_yaml(profile_path)
    resumes_cfg = load_yaml(DATA_DIR / "resumes.yaml").get("resumes", {})

    if args.list:
        portfolio_cfg = load_yaml(DATA_DIR / "portfolio.yaml")
        print("Public resume:", portfolio_cfg.get("public_resume") or "(none)")
        print("Resumes:", ", ".join(resumes_cfg.keys()) or "(none)")
        cl_cfg = load_yaml(DATA_DIR / "cover_letters.yaml").get("cover_letters", {})
        print("Cover letters:", ", ".join(cl_cfg.keys()) or "(none)")
        return 0

    if args.publish_public:
        try:
            result = publish_public_resume(name=args.resume, strict=args.strict)
            fit_note = "" if result["fit_step"] == "default" else f" [{result['fit_step']}]"
            print(f"OK   {result['output_path']} ({result['pages']} page{fit_note}) [from {result['name']}]")
            return 0
        except (FileNotFoundError, KeyError, RuntimeError) as exc:
            print(f"FAIL public resume: {exc}", file=sys.stderr)
            return 1

    if args.cl:
        css_path = Path(args.css) if args.css else TEMPLATES_DIR / "cover_letter.css"
        return generate_cover_letter(profile, args.cl, css_path, args.output, args.strict)

    if args.all:
        names = list(resumes_cfg.keys())
        if not names:
            print("Error: No resumes defined in data/resumes.yaml", file=sys.stderr)
            return 1
    elif args.resume:
        names = [args.resume]
    else:
        names = ["default"]

    css_path = Path(args.css) if args.css else TEMPLATES_DIR / "resume.css"
    failures = generate_resumes(
        profile, resumes_cfg, names, css_path, args.output, args.strict
    )
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
