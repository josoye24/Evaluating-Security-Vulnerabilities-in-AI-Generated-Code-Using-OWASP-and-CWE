# Evaluating Security Vulnerabilities in AI-Generated Code Using OWASP and CWE

MSc dissertation research codebase for **UEL-CN-7000** (Joseph Kayode Oyeniyi).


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
cd UEL-CN-7000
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

To regenerate from scratch:

```powershell
$env:PYTHONPATH = (Get-Location).Path
python scripts\emit_composer_dataset.py
python scripts\run_full_analysis.py
```

