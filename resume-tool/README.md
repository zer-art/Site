# resume-tool

Standalone 1-page PDF resume & cover-letter builder with structured tools for local AI tool calling.

Reads shared data from `../data/` and writes private outputs to `./output/` (gitignored).
Only `publish_public_resume` / `--publish-public` touches `../website/public/resume.pdf`.

## Direct CLI

```bash
# List public resume, tailored resumes, and cover letters
pixi run list

# Build one tailored resume -> resume-tool/output/resumes/<name>_resume.pdf
pixi run cv ai_engineer

# Build all tailored resumes -> resume-tool/output/resumes/
pixi run generate-all

# Build the single public website resume -> website/public/resume.pdf
pixi run publish-resume

# Build a cover letter -> resume-tool/output/cover_letters/<name>_cl.pdf
pixi run cl test_cl
```

## Local AI Tool Calling

Uses standard OpenAI/Ollama tool schemas (`tools.py`) and zero extra dependencies (`agent.py` talks to `http://localhost:11434/v1` by default; override with `LOCAL_AI_URL` and `LOCAL_AI_MODEL` for LM Studio, vLLM, or llama.cpp).

```bash
# Interactive mode (auto-detects your running Ollama model)
pixi run ai

# One-shot prompt
pixi run ai "Create a resume called backend_ai with AIVOX and Railflow and build the PDF"

# Inspect tool schemas directly
python resume-tool/tools.py --list
python resume-tool/tools.py --schemas
python resume-tool/tools.py --call list_resumes --args '{}'
```
