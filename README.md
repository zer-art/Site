# portfolio-neo & AutoCV

Unified repository for **Pawan Parida's developer portfolio** (`src/`) and **automated 1-page PDF resume/cover-letter builder** (`data/`, `templates/`, `cv/`).

## Structure

```text
portfolio-neo/
├── data/               # Master profile.yaml, resumes.yaml, cover letters, applied.yaml
├── templates/          # Resume & cover letter CSS stylesheets
├── cv/                 # Direct YAML -> HTML/CSS -> WeasyPrint generator & GitHub sync
├── public/resumes/     # Generated 1-page PDF resumes served by the portfolio
├── output/             # Private cover letter PDFs (gitignored)
├── src/                # React + Vite portfolio consuming src/data.json
└── pixi.toml           # Unified Python + Node.js environment and tasks
```

## Common Commands

```bash
# List resume & cover letter configs
pixi run list

# Generate all 1-page resume PDFs -> public/resumes/
pixi run generate-all

# Generate a single resume (with strict 1-page check)
pixi run cv PythonDev

# Generate a cover letter -> output/cover_letters/
pixi run cl test_cl

# Sync data/profile.yaml + data/resumes.yaml -> src/data.json
pixi run sync-data

# Run portfolio dev server
pixi run dev

# Full build: generate resumes + sync JSON + Vite production build
pixi run build
```
