# Reproducibility guide

This repository supports the MSc dissertation *Evaluating Security Vulnerabilities in AI-Generated Code Using OWASP and CWE* (UEL-CN-7000). The **primary study** compares **OpenAI GPT-4o** and **Anthropic Claude Sonnet** on an identical matrix:

**27 tasks × 3 languages × 3 prompt variants × 2 models = 486 samples**

Expected primary-study totals after aggregation:

| Metric | Value |
|---|---|
| Total findings | **166** |
| Samples with ≥1 finding | **125** |
| `openai_gpt4o` findings | **82** |
| `anthropic_sonnet` findings | **84** |
| Prompt variants | neutral **90**, production **48**, secure **28** |
| Languages | python **97**, typescript **37**, go **32** |

Configuration of the primary matrix lives in `config/settings.yaml` under `experiment.model_ids` (Composer samples may exist on disk but are excluded from metrics).

## 1. Clone the repository

```bash
git clone <your-repo-url> UEL-CN-7000
cd UEL-CN-7000
```

## 2. Install dependencies

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Optional API keys (only needed if regenerating model outputs):

- `OPENAI_API_KEY` in `.env` for GPT-4o generation via the OpenAI API
- Anthropic samples in this study were generated with Claude Sonnet under controlled prompts (see sample `meta.json` files); an Anthropic API key is not required to reproduce analysis of retained samples

## 3. Generation (or use retained samples)

Retained primary-study samples are under `data/generated/*_{openai_gpt4o,anthropic_sonnet}/`.

To regenerate (optional; incurs API cost for OpenAI):

```bash
python -m src.generation.generate_code --skip-existing
```

Ensure `config/settings.yaml` has the intended models `enabled` and that `experiment.model_ids` lists only the primary comparison models.

## 4. Run SAST (Bandit on Python)

```bash
python -m src.analysis.run_sast
```

Or analyse only the proposal models (recommended for dissertation numbers):

```bash
python scripts/analyse_openai_anthropic.py
```

Bandit findings are written to `data/findings/`. OWASP/CWE labels come from `src/classification/owasp_cwe_mappings.json` (including Bandit rules such as B104, B201, B301, B305, B403, B404, B603).

## 5. Manual review scaffolding / review pass

```bash
python -m src.review.scaffold_reviews
python -m src.review.run_manual_review
```

Reviews are stored under `data/reviews/`.

## 6. Aggregation (primary matrix only)

```bash
python -m src.reporting.aggregate
```

This step:

1. Re-applies the OWASP/CWE mapping table to scanner findings
2. Merges scanner + manual findings
3. **Filters to `experiment.model_ids` / languages / prompt variants** (excludes `composer_llm`)
4. Writes:
   - `data/reports/findings_table.csv`
   - `data/reports/findings_clean.csv`
   - `data/reports/metrics.json`
   - `data/reports/summary.json`
   - `data/reports/tables/*.csv`
   - `data/reports/model_comparison.json`

## 7. Visualisation and thesis snippet

```bash
python -m src.reporting.visualize
python -m src.reporting.export_thesis_snippet
```

Figures: `data/reports/figures/`  
Snippet: `data/reports/findings_snippet_for_thesis.md`

## 8. Confirm expected totals

```bash
python -c "import json; m=json.load(open('data/reports/metrics.json')); print(m['totals']); print(m['by_model']); print(m['by_prompt_variant']); print(m['by_language']); print('Unmapped', m['by_cwe'].get('Unmapped', 0))"
```

You should see **166** findings, **125** samples with findings, model split **82 / 84**, prompt split **90 / 48 / 28**, language split **97 / 37 / 32**, and **0** (or near-zero) `Unmapped` CWE rows after the expanded Bandit rule map.

## Integrity notes

- Do not invent findings; only regenerate or re-label from retained artefacts.
- Do not claim Anthropic API generation unless samples were produced with an Anthropic API key.
- Keep `.env` out of version control.
