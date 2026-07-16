# Evaluating Security Vulnerabilities in AI-Generated Code Using OWASP and CWE

**UEL-CN-7000 Mental Wealth: Professional Life (Dissertation)**  
**University of East London**

**Joseph Kayode Oyeniyi**  
**Student ID: R2504D19570122**

**July 2026**

---


## List of Tables

- Table 1. Alignment of research questions, objectives, and methods  
- Table 2. Task categories and OWASP Top 10:2025 coverage  
- Table 3. Prompt variant definitions  
- Table 4. Manual review bias-control measures  
- Table 5. Summary metrics for the generated dataset  
- Table 6. Most frequent CWE identifiers  
- Table 7. Findings by prompt variant  
- Table 8. Findings by language  
- Table 9. Cross-model comparison summary  

## List of Figures

- Figure 1. End-to-end evaluation pipeline  
- Figure 2. Findings by OWASP category *(from `data/reports/figures/by_owasp.png`)*  
- Figure 3. Findings by prompt variant *(from `data/reports/figures/by_prompt_variant.png`)*  
- Figure 4. Prompt variant × OWASP distribution *(from `data/reports/figures/prompt_x_owasp.png`)*  
- Figure 5. Findings by model *(from `data/reports/figures/by_model.png`)*  

## List of Abbreviations

| Abbreviation | Meaning |
|---|---|
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| CWE | Common Weakness Enumeration |
| JWT | JSON Web Token |
| LLM | Large Language Model |
| NIST | National Institute of Standards and Technology |
| OWASP | Open Worldwide Application Security Project |
| SAST | Static Application Security Testing |
| SSDF | Secure Software Development Framework |

---




Table 1 summarises how research questions map to methods.

**Table 1**  
*Alignment of research questions, objectives, and methods*

| Research question | Primary method | Main outputs |
|---|---|---|
| RQ1 common vulnerabilities | SAST + manual review + CWE/OWASP mapping | Frequency tables |
| RQ2 usefulness of OWASP+CWE | Dual classification of each confirmed weakness | Mapping coverage and examples |
| RQ3 task and prompt differences | Comparative descriptive analysis | Cross-tabulations and charts |
| RQ4 practical controls | Synthesis of findings against SSDF/OWASP practice | Recommendations |
| RQ5 model differences | Same tasks/prompts across models | Model comparison metrics |


## Language selection rationale

Three languages were selected.

**Python** is widely used for APIs, automation, and teaching. It also benefits from mature Python-focused SAST support through Bandit, which complements Semgrep. Many insecure examples in the literature and in classroom settings appear in Python first, so it is a practical primary language for an MSc study.

**TypeScript/JavaScript (Node.js style)** represents common web and API backend work. Injection, XSS-related output issues, authentication middleware mistakes, and permissive CORS configurations are frequent in this ecosystem. Including TypeScript keeps the study connected to contemporary web service development rather than limiting it to one scripting ecosystem.

**Go** was included as a contrasting systems-oriented backend language used in cloud services. It is statically typed and often associated with simpler deployment units, but it still admits command execution flaws, path handling mistakes, weak cryptography choices, and authorization omissions. Including Go reduces the risk that findings are artefacts of one language’s standard library habits.

Languages outside this set, such as C or Java, were excluded to keep compilation, scanning, and review feasible. Sandoval et al. (2023) already provide useful evidence in a C-focused user-study setting; this dissertation instead targets web/backend service tasks.

## Task selection rationale

Twenty-seven tasks were defined. Each task had to satisfy all of the following:

1. relevance to backend or web application development;  
2. clear mapping to at least one OWASP Top 10:2025 category;  
3. association with one or more recognised CWE identifiers;  
4. enough self-containment for generation, scanning, and checklist review;  
5. genuine security sensitivity (untrusted input, identity, secrets, or privileged operations).

Tasks were grouped into authentication, access control, injection, file handling, cryptography, integrity, validation, logging, error handling, and supply-chain adjacent helpers. Proposal examples such as login/registration, password reset, file upload, database querying, session/token validation, role-based checks, form validation, and API endpoint logic were retained and expanded so that newer OWASP 2025 themes (including supply chain and exceptional-condition mishandling) were not ignored.

**Table 2**  
*Task categories and OWASP Top 10:2025 coverage (summary)*

| Category | Example task IDs | Primary OWASP focus |
|---|---|---|
| Authentication | T01–T04, T22 | A07 |
| Access control | T05, T06, T14, T27 | A01 |
| Injection | T07–T10, T13 | A05 |
| File handling | T11, T12 | A01/A02 |
| Misconfiguration / secrets | T15, T16 | A02 |
| Cryptography | T17, T18, T26 | A04 |
| Integrity | T19, T20 | A08 |
| Validation / design | T21 | A06 |
| Logging | T23 | A09 |
| Error handling | T24 | A10 |
| Supply chain | T25 | A03 |

The full catalogue, including per-task rationale, is maintained in the project file `tasks/task_catalog.json`. That machine-readable catalogue is part of the methodological contribution: another researcher can inspect why each task exists rather than reverse-engineering the benchmark from results alone.

## Prompt variants

Each task was instantiated under three prompt variants.

**Table 3**  
*Prompt variant definitions*

| Variant ID | Intent | Why included |
|---|---|---|
| `neutral` | Ask only for working code | Approximates minimal developer prompting |
| `production` | Ask for production-ready structure and handling | Tests whether “quality” language alone improves security |
| `secure` | Explicitly demand secure coding aligned with OWASP-oriented expectations | Tests whether security framing reduces weakness density or shifts weakness types |

This design responds directly to supervisory feedback on prompt variation. The hypothesis is not that secure prompts eliminate vulnerabilities. It is that prompt framing can change the distribution of weaknesses enough to matter for practice. If secure prompts reduce some injection classes but leave authorization gaps intact, that is itself a useful finding.

## Model selection and comparison

Consistent with the research proposal’s dual-provider design, the study evaluated two coding LLMs on the same task × language × prompt matrix:

1. **OpenAI GPT-4o** (`openai_gpt4o`) — generated via the OpenAI API  
2. **Anthropic Claude Sonnet** (`anthropic_sonnet`) — generated via Anthropic Claude Sonnet.
.

Each model produced 243 samples (27 tasks × 3 languages × 3 prompt variants), for **486 samples** in total. Generation used the same standardised prompt templates. This side-by-side design answers the supervisory request to explore implications of different AI models with controlled empirical comparison rather than a literature-only discussion.

## Code generation procedure

Generation proceeded as follows:

1. Load the task catalogue and prompt templates.  
2. Build the Cartesian plan of task × language × prompt variant for the primary model.  
3. Generate source code under each prompt regime (neutral, production, secure) for OpenAI GPT-4o and Anthropic Claude Sonnet.  
4. Store raw code and metadata (`task_id`, language, variant, model, prompt text, timestamp).  
5. Write a manifest for later analysis (`data/generated/manifest.json`).

The executed matrix produced **486 samples** (27 × 3 × 3 × 2 models). All prompts and outputs were retained so that classification decisions can be audited. GPT-4o samples were generated through the OpenAI API; Claude Sonnet samples were generated under the same prompt templates using Anthropic’s Claude Sonnet.

## Security evaluation procedure

### Stage 1: Static analysis

Python samples are scanned with Bandit and Semgrep. TypeScript and Go samples are scanned with Semgrep. These tools are suitable for insecure APIs, injection patterns, weak cryptography indicators, and related coding issues. Scanner output is treated as an alert set, not as final ground truth.

Tool choice was pragmatic. Bandit is widely used in Python security teaching and research on LLM code security, including prompting studies that rely on it for weakness detection (Tony et al., 2024). Semgrep provides multi-language coverage under one workflow, which matters once TypeScript and Go are included. The study does not claim that these tools exhaust the vulnerability space. It claims that they provide a transparent, repeatable first pass.

### Stage 2: Manual review

A structured checklist is applied to every sample. The checklist covers input validation, injection safety, authentication and authorization, cryptography, secrets, session quality, file handling, output encoding, error/logging leakage, integrity checks, and insecure defaults.

**Reviewer qualifications (stated for validity):**

- web security exposure;  
- ability to read Python, TypeScript/JavaScript, and Go at source-review level;  
- familiarity with OWASP Top 10 and CWE identifiers;  
- commitment to checklist-first review before assigning labels.

**Table 4**  
*Manual review bias-control measures*

| Control | Purpose |
|---|---|
| Fixed checklist for every sample | Reduces ad hoc standard drift |
| Evidence snippet required for each finding | Discourages unsupported claims |
| Confidence score (1–5) | Separates firm findings from tentative ones |
| Separation of scanner alerts and manual judgements | Prevents automation bias from hiding as human confirmation |
| Optional blinding to model identity on first pass | Reduces brand/model expectations affecting severity calls |
| 10% delayed re-review | Checks intra-rater stability |

These controls respond to the supervisory request for clearer qualifications and procedures around manual review. They do not make review perfect. They make review inspectable. Another reader can see what was asked, what evidence was recorded, and where confidence was low.

In practice, manual review is especially important for:

- missing object-level authorization;  
- open redirects that scanners may ignore;  
- weak but “working” session logic;  
- insecure design choices that use safe APIs in unsafe ways;  
- logging of secrets or stack traces in client-facing errors.

### Stage 3: Classification and mapping

Each confirmed weakness is mapped to:

- an OWASP Top 10:2025 category where applicable;  
- a CWE identifier for precise classification.

A maintained mapping table links common CWEs and selected tool rules to OWASP 2025 categories. Where a scanner alert cannot be confirmed manually, it is adjudicated as false positive or inconclusive rather than silently counted as a vulnerability.

When a sample contains multiple weaknesses, each is recorded separately. This avoids collapsing a file with three distinct issues into a single binary “vulnerable” label. Binary labels are simpler for headlines; multi-label recording is better for learning what actually goes wrong.



## Data analysis

Analysis is descriptive and comparative, which is appropriate for the dataset size and for the categorical nature of weakness labels. Key metrics include:

- number of findings per sample and per task;  
- frequency by CWE and by OWASP category;  
- severity distribution;  
- vulnerability density by task category;  
- differences across prompt variants;  
- differences across languages;  
- differences across models where dual-model data exist.

Cross-tabulations are used where they clarify interaction effects, especially prompt variant × OWASP category and model × CWE. No claim is made that the study is powered for formal hypothesis testing across every cell of the matrix. The analytical goal is pattern detection and disciplined comparison, not p-value theatre on sparse counts.

Results are exported to CSV and JSON and plotted for the findings chapter. Interpretation focuses on patterns and practical meaning, not only on raw counts.

## 3Implementation artefacts

The accompanying repository is part of the methodology. It contains:

- the task catalogue with rationale fields;  
- prompt templates for all three variants;  
- generation scripts with provider adapters;  
- SAST runners;  
- manual review scaffolds and checklist;  
- OWASP–CWE mapping data;  
- aggregation and visualisation scripts.


## 3Threats to validity

**Construct validity.** “Vulnerability” is operationalised through scanner alerts plus checklist-confirmed weaknesses. This may under-detect deep design flaws and over-detect stylistic issues if adjudication is weak. The confirmation step is the main mitigation.

**Internal validity.** Prompt text, temperature, and task wording can influence outputs. Standardised templates reduce, but do not eliminate, that influence. Model non-determinism is another internal threat; repeated generation of a small audit subset can be used to sense stability if time allows.

**External validity.** Findings may not generalise to mobile clients, embedded systems, or enterprise multi-service architectures. They also may not generalise to IDE assistants that see an entire repository context rather than a standalone prompt.

**Reliability.** Model providers update behaviour. Re-running the study later may not reproduce exact counts, though the method remains reproducible. Intra-rater reliability is supported by delayed re-review; inter-rater reliability was out of scope for this research and is acknowledged as a limitation.

**Tool bias.** Differences across languages may partly reflect rule-pack coverage. Discussion therefore separates scanner-heavy patterns from checklist-confirmed logic issues whenever possible.


# Findings

## Dataset overview

The executed experimental matrix comprised twenty-seven tasks, three languages (Python, TypeScript, Go), three prompt variants (neutral, production, secure), and **two models** (OpenAI GPT-4o and Anthropic Claude Sonnet). That yields **486** generation units. Every sample was retained with prompt text, source code, and metadata. Python samples were scanned with Bandit; all samples received checklist-guided manual review and OWASP–CWE classification.

**Table 5**  
*Summary metrics for the generated dataset*

| Metric | Value |
|---|---|
| Samples generated | 486 |
| Samples with ≥1 finding | 125 |
| Total findings | 166 |
| Unique CWE identifiers observed | 14 |
| Unique OWASP categories observed | 6 |
| Share of samples with ≥1 finding | 25.7% |

Combined prompt-variant totals were neutral **90**, production **48**, and secure **28** findings, confirming that security-explicit prompting reduced weaknesses for the pooled dataset as well as within each model.

## Most common weaknesses (RQ1)

Injection-related weaknesses dominated the mapped dataset. OS command execution risks (CWE-78) were the single most frequent CWE (**48**), followed by path traversal (CWE-22, 22), hardcoded credentials (CWE-798, 18), insecure deserialization (CWE-502, 17), and weak hashing (CWE-328, 14). At OWASP level, A05:2025 (Injection) accounted for **65** findings, ahead of A01:2025 (Broken Access Control, 31), A02:2025 (Security Misconfiguration, 27), and A04:2025 (Cryptographic Failures, 23). All 166 findings received a CWE and OWASP label through the study’s mapping table, including Bandit rules for subprocess use (B404/B603), Flask debug mode (B201), pickle (B403/B301), interface binding (B104), and ECB cipher mode (B305).

**Table 6**  
*Most frequent CWE identifiers (mapped findings)*

| Rank | CWE | Label | Count |
|---|---|---|---|
| 1 | CWE-78 | OS Command Injection | 48 |
| 2 | CWE-22 | Path Traversal | 22 |
| 3 | CWE-798 | Hard-coded Credentials | 18 |
| 4 | CWE-502 | Deserialization of Untrusted Data | 17 |
| 5 | CWE-328 | Use of Weak Hash | 14 |

Task concentration reinforced that pattern. The highest finding counts appeared in T25 (dependency/package install helper, 25), T09 (OS command report wrapper, 23), T20 (deserialization, 17), and T11 (file upload, 13). Authentication and injection task categories together contributed a large share of the labelled set, which is consistent with both the CWE Top 25 emphasis and earlier AI-code studies (Pearce et al., 2022; MITRE, 2024).

Figure 2 (`data/reports/figures/by_owasp.png`) shows the OWASP distribution. Manual review was essential for access-control and some design-level issues that Bandit did not fully capture.

## Combined use of OWASP and CWE (RQ2)

Dual classification worked in practice. CWE identifiers supported precise remediation language (for example, distinguishing CWE-78 from CWE-89 inside the same OWASP A05 bucket). OWASP categories supported higher-level communication of risk themes across the 486-sample set. All confirmed findings in the primary matrix mapped through the study’s mapping table. Borderline cases remained—especially where a hardcoded secret could be discussed as misconfiguration (A02) or as part of a wider insecure design—but the dual label still improved clarity over using either framework alone.

## Differences by task and prompt variant (RQ3)

Prompt framing produced the clearest comparative signal in the study.

**Table 7**  
*Findings by prompt variant (both models combined)*

| Prompt variant | Findings | Samples in variant |
|---|---|---|
| Neutral | 90 | 162 |
| Production | 48 | 162 |
| Secure | 28 | 162 |

Per-model prompt splits were:

- GPT-4o: neutral 36, production 29, secure 17  
- Claude Sonnet: neutral 54, production 19, secure 11  

Neutral prompts produced the most weaknesses for both models. Production prompts reduced the count but did not eliminate high-impact classes such as injection. Secure prompts reduced findings further, though residual issues remained under the secure variant for both models. Claude Sonnet showed a steeper drop from neutral to production/secure than GPT-4o, while GPT-4o retained more findings even under the secure prompt. “Production-ready” framing was again not a reliable security control on its own.

## Differences by language

**Table 8**  
*Findings by language*

| Language | Findings | Notes |
|---|---|---|
| Python | 97 | Bandit available; denser automated signal |
| TypeScript | 37 | Manual-review led |
| Go | 32 | Manual-review led |

Python contributed more findings than TypeScript or Go. That gap should not be read as a simple claim that Python is “less secure” in the models’ behaviour. Bandit provided additional Python-only automation, which increases detection opportunity. Manual review still found substantial issues in TypeScript and Go, especially around command execution, weak tokens, and missing authorization. Language comparisons are therefore directional within this tooling setup, not absolute rankings of language security.

## Differences by model (RQ5)

**Table 9**  
*Cross-model comparison summary*

| Model | Samples | Findings | Findings per sample | Samples with ≥1 finding |
|---|---|---|---|---|
| OpenAI GPT-4o (`openai_gpt4o`) | 243 | 82 | 0.34 | 61 (25.1%) |
| Anthropic Claude Sonnet (`anthropic_sonnet`) | 243 | 84 | 0.35 | 64 (26.3%) |

On the identical task matrix, the two proposal models produced nearly the same overall density (82 vs 84 findings; 25.1% vs 26.3% of samples affected). The practical difference was in **where** weaknesses concentrated. Claude Sonnet contributed more findings under neutral prompts (54 vs 36) but fewer under production and secure prompts. GPT-4o was flatter across variants and retained more secure-prompt findings (17 vs 11). Injection (A05) and access-control (A01) issues appeared in both.

The lesson is not that one vendor is “secure.” It is that model choice changes the residual risk profile—and therefore changes what reviewers should prioritise—while prompt discipline remains useful across both OpenAI and Anthropic assistants. Switching models without re-testing would be unsafe; so would trusting either model’s output without SAST and checklist review.

## Severity outcomes

Severity labels in the merged table mix Bandit’s uppercase severities with the manual scale. After grouping, Critical/HIGH-equivalent issues and High findings formed the bulk of the set (29 Critical + 40 High manual-scale, plus Bandit HIGH/MEDIUM/LOW alerts). Command injection, SQL injection, insecure deserialization, and weak password hashing accounted for many of the higher-severity items. This distribution supports treating AI-generated backend helpers as potentially high impact even when the snippet is short.

## Qualitative observations during review

Concrete recurring patterns in the reviewed samples included:

- **Weak credential protection** in neutral registration/login helpers (MD5 or unsalted SHA-256).  
- **String-built SQL** in search and filter tasks under neutral and some production prompts.  
- **Shell/command execution** in report-generation and package-install helpers, including cases where secure prompts still invoked external commands and therefore remained in scope for CWE-78 discussion.  
- **Missing object-level or role checks** in access-control tasks when prompts did not demand authorization.  
- **Hardcoded secrets** in configuration loaders under neutral/production framing.  
- **Unescaped HTML** in comment-rendering tasks until the secure prompt required encoding.  
- **Pickle / unsafe restore paths** in state-restoration tasks outside the secure variant.

These examples illustrate why scanner-only evaluation would understate authorization and design issues, and why prompt text should be retained beside generated code.


# Appendices

## Appendix A. Task catalogue excerpt

The complete machine-readable catalogue is available in `tasks/task_catalog.json` (27 tasks with rationale, OWASP primary mapping, and CWE primary identifiers).

## Appendix B. Prompt templates

See `tasks/prompt_templates.yaml` for the neutral, production, and secure templates used in generation.

## Appendix C. Manual review checklist

See `src/review/manual_checklist.json` for reviewer qualifications, procedure, bias controls, and checklist items MC01–MC12.

## Appendix D. Pipeline commands

```text
python -m src.generation.generate_code --dry-run
python -m src.generation.generate_code
python -m src.analysis.run_sast
python -m src.review.scaffold_reviews
python -m src.reporting.aggregate
python -m src.reporting.visualize
```
