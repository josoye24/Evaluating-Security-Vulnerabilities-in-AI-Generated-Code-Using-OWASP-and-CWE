# Evaluating Security Vulnerabilities in AI-Generated Code Using OWASP and CWE

MSc dissertation research codebase for **UEL-CN-7000** (Joseph Kayode Oyeniyi).

This repository implements the empirical evaluation pipeline described in the research proposal, incorporating supervisor feedback on:

1. Task/language selection rationale and manual-review validity controls  
2. Currently accessible scholarly and standards references (see `thesis/`)  
3. Academic methodological clarity  
4. Prompt-variant effects and multi-model comparison  

## What this project does

| Stage | Script | Output |
|---|---|---|
| Task catalogue | `tasks/task_catalog.json` | 27 security-sensitive backend/web tasks |
| Prompt variants | `tasks/prompt_templates.yaml` | neutral / production / secure |
| Code generation | `python -m src.generation.generate_code` | `data/generated/<sample_id>/` |
| Static analysis | `python -m src.analysis.run_sast` | `data/findings/` |
| Manual review scaffolds | `python -m src.review.scaffold_reviews` | `data/reviews/` |
| Metrics | `python -m src.reporting.aggregate` | `data/reports/metrics.json`, CSV |
| Charts | `python -m src.reporting.visualize` | `data/reports/figures/` |

Languages under test: **Python**, **TypeScript**, **Go**.  
Models (configurable): OpenAI and Anthropic (set API keys in the environment).

## Setup

For a full clone → analyse → confirm-totals walkthrough, see [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

```powershell
cd c:\Code\School\UEL-CN-7000
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set API keys (PowerShell):

```powershell
$env:OPENAI_API_KEY = "your-key"
$env:ANTHROPIC_API_KEY = "your-key"
```

## Recommended experimental workflow

The primary experiment compares **OpenAI GPT-4o** and **Anthropic Claude Sonnet** (486 samples):

- OpenAI samples: `data/generated/*_openai_gpt4o/`
- Anthropic samples: `data/generated/*_anthropic_sonnet/`
- Metrics (proposal models only): `python scripts\analyse_openai_anthropic.py`
- Dissertation: `thesis/Dissertation.md`

To regenerate from scratch:

```powershell
$env:PYTHONPATH = "c:\Code\School\UEL-CN-7000"
python scripts\emit_composer_dataset.py
python scripts\run_full_analysis.py
```

Optional external API generation (if you later add keys) remains available via `python -m src.generation.generate_code`.  

## Supervisor feedback mapping

| Feedback | Where addressed |
|---|---|
| Selection rationale for tasks/languages | `tasks/task_catalog.json` → `meta` + per-task `rationale`; thesis Methodology |
| Manual review qualifications & bias control | `src/review/manual_checklist.json`; thesis Methodology |
| Prompt variation effects | three templates; metrics split by `prompt_variant` |
| Different AI models | multi-provider generation + `by_model` metrics |
| Accessible citations | `thesis/Dissertation.md` reference list (APA 7th) |

## Academic integrity note

- Do **not** treat `data/fixtures/` as AI-generated study data.  
- Dissertation findings must come from generated samples in `data/generated/` after you run the pipeline.  
- Never commit API keys.

## Thesis document

Draft dissertation: `thesis/Dissertation.md`  
Convert to Word/PDF for Turnitin submission after you insert empirical results and proof-read.
