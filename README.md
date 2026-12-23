# portfolio-neo & AutoCV

Monorepo with **independent** folders sharing a single source of truth in `data/`:

```text
Site/
├── data/               # Shared master data (profile, portfolio allowlist, resumes, cover letters, applied)
├── resume-tool/        # Standalone PDF generator + local AI tool-calling agent (outputs -> resume-tool/output/)
├── website/            # Standalone React + Vite portfolio (consumes filtered website/src/data.json + public/resume.pdf)
└── pixi.toml           # Unified task runner (Python + Node.js)
```

## Quick Commands

### Resume Tool (`resume-tool/`)
```bash
pixi run list                 # List public resume, tailored resumes, and cover letters
pixi run cv ai_engineer       # Build one tailored resume -> resume-tool/output/resumes/
pixi run generate-all         # Build all tailored resumes -> resume-tool/output/resumes/
pixi run cl test_cl           # Build a cover letter -> resume-tool/output/cover_letters/
pixi run publish-resume       # Build the single public website resume -> website/public/resume.pdf
pixi run tools                # List tool-calling functions for local AI
pixi run ai                   # Launch interactive local AI resume agent (Ollama default)
```

### Website (`website/`)
Edit `data/portfolio.yaml` to control which projects, open-source PRs, and single resume appear publicly.
```bash
pixi run sync-data            # Filter data/profile.yaml + data/portfolio.yaml -> website/src/data.json
pixi run dev                  # Run Vite dev server inside website/
pixi run lint                 # Run ESLint inside website/
pixi run build                # Sync curated data + publish public resume + Vite build
```

See [resume-tool/README.md](resume-tool/README.md) for local AI configuration (`LOCAL_AI_URL`, `LOCAL_AI_MODEL`).
