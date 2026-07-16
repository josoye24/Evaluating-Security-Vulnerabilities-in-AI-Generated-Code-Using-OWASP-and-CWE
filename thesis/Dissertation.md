# Evaluating Security Vulnerabilities in AI-Generated Code Using OWASP and CWE

**UEL-CN-7000 Mental Wealth: Professional Life (Dissertation)**  
**University of East London**

**Joseph Kayode Oyeniyi**  
**Student ID: R2504D19570122**

**July 2026**

---

## Acknowledgements

I am grateful to my dissertation supervisor for constructive feedback on the research proposal, particularly the guidance to strengthen task selection rationale, manual review validity, prompt-variation analysis, and the currency of cited sources. I also acknowledge the open security community behind OWASP, CWE, and NIST guidance, whose publicly available frameworks made a structured evaluation design possible within an MSc timeframe.

---

## Abstract

Generative artificial intelligence is now routinely used to produce software components. That convenience creates a practical problem: code can look complete and still contain weaknesses that matter in production. Earlier work has already shown that AI coding assistants can emit vulnerable suggestions in security-sensitive settings (Pearce et al., 2022). What remains less settled, especially for everyday backend and web tasks, is how those weaknesses distribute across task types, prompt styles, and model families when assessed with shared industry frameworks.

This dissertation evaluates security vulnerabilities in AI-generated code using the OWASP Top 10:2025 risk categories and the Common Weakness Enumeration (CWE) for precise classification. An empirical pipeline generated **486** code samples across twenty-seven security-sensitive backend and web tasks in Python, TypeScript, and Go, under three prompt variants (neutral, production-ready, and security-explicit), using two large language model coding assistants aligned with the research proposal: **OpenAI GPT-4o** and **Anthropic Claude Sonnet**. Samples were examined through Bandit static analysis, structured manual review, and OWASP–CWE mapping. In total, **166** findings were recorded across **125** samples (GPT-4o: 82 findings; Claude Sonnet: 84). Weakness counts fell from neutral to production to secure prompts for both models, while injection-related categories remained prominent. The two models produced similar overall densities, but different residual profiles—neither was free of high-impact weaknesses. The study contributes a replicable evaluation method, evidence that prompt framing and model choice both shape vulnerability patterns, and practical recommendations for safer use of AI-generated code.

**Keywords:** AI-generated code, software security, OWASP Top 10, CWE, static analysis, secure software development

---

## Table of Contents

1. Introduction  
2. Literature Review  
3. Methodology  
4. Findings  
5. Discussion  
6. Conclusion and Recommendations  
References  
Appendices  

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

# 1. Introduction

## 1.1 Research area and significance

Software teams increasingly treat large language models as coding partners. The appeal is obvious: boilerplate shrinks, unfamiliar APIs become easier to approach, and delivery pressure is constant. Security work, however, has never been only about producing something that compiles. It depends on assumptions about trust boundaries, authorization, cryptography, error handling, and the ways untrusted input moves through a system.

This dissertation sits at the intersection of software engineering, cybersecurity, and AI-assisted development. Two widely used reference systems frame the analysis. The OWASP Top 10 provides an application-level view of the risks that keep recurring in web and API software (Open Worldwide Application Security Project [OWASP], 2025a). CWE provides a finer vocabulary for naming the underlying weaknesses (MITRE, 2024). Used together, they allow a study to speak both in the language of practitioners and in the language of weakness classification.

The significance is practical. If AI-generated fragments are pasted into services that handle credentials, uploads, queries, or multi-tenant data, then insecure defaults can travel quickly from a chat window into a repository. A structured evaluation does not solve that problem on its own, but it can make the risk pattern visible and give developers, educators, and reviewers something more concrete than anecdote.

## 1.2 Background to the problem

Pearce et al. (2022) offered an early and influential warning: in security-relevant scenarios linked to high-risk CWEs, a substantial share of GitHub Copilot suggestions were vulnerable. That finding did not claim that every AI suggestion is unsafe. It did show that functional usefulness is a poor proxy for security quality. For anyone who has watched a generated login handler “work” in a local demo while storing passwords badly, the distinction is familiar.

Later reviews and experiments broadened the picture. Negri-Ribalta et al. (2024) concluded that AI models do not reliably produce safe code and often reproduce known weakness classes. Tony et al. (2023) provided a reusable prompt dataset for security evaluations linked to CWE scenarios, which helped move the field beyond one-off demonstrations. He and Vechev (2023) showed that security behaviour can be steered, which implies that model behaviour is sensitive to how generation is controlled. Tony et al. (2024) then examined prompting techniques directly and found that some strategies, notably recursive criticism and improvement, reduced weaknesses in generated code. Sandoval et al. (2023), in a user study focused on low-level C programming, reported a more cautious message: AI assistance did not dramatically worsen critical bug rates in that setting. Those results are not contradictory so much as context-bound. Security outcomes appear to depend on language, task, interaction style, and evaluation method.

Policy guidance has also caught up with practice. NIST’s Secure Software Development Framework remains a baseline for reducing vulnerability risk in the development lifecycle (Souppaya et al., 2022). Its generative-AI companion profile makes the same point in sharper terms: AI-related development still needs review, testing, and secure engineering discipline (Booth et al., 2024). In other words, the institutional answer is not “stop using AI.” It is “do not exempt AI-assisted work from secure development.”

There is also a quieter professional problem. Developers under deadline pressure may accept fluent code because it looks finished. Fluency is not a security property. A method that forces classification into OWASP and CWE categories slows that acceptance just enough to make weaknesses discussable rather than invisible.

## 1.3 Problem statement

Despite rapid adoption of AI coding tools, there is still limited task-based evidence on the specific weaknesses that appear in realistic backend and web scenarios when samples are assessed consistently with OWASP and CWE. Many studies concentrate on a single assistant, a narrow task set, or one language. Prompt wording is often treated as an implementation detail rather than an independent variable, even though practitioners continually rephrase requests. Model differences are discussed in general terms more often than they are compared on the same benchmark tasks.

The gap this study addresses is therefore practical and methodological: a controlled evaluation of AI-generated backend and web code, across selected languages and prompt formulations, with weaknesses classified using OWASP Top 10:2025 and CWE.

## 1.4 Aim

To evaluate security vulnerabilities in AI-generated code using OWASP and CWE-based analysis.

## 1.5 Objectives

1. To generate a dataset of AI-produced code samples for selected backend and web application tasks.  
2. To identify and classify security weaknesses in those samples using OWASP and CWE.  
3. To analyse the frequency, severity, and patterns of vulnerabilities across tasks, prompt formulations, and models.  
4. To propose recommendations for safer use of AI-generated code in software development.

## 1.6 Research questions

1. What security vulnerabilities are most common in AI-generated code for the selected backend and web tasks?  
2. How effectively can OWASP and CWE be used together to evaluate AI-generated code security?  
3. Do vulnerability patterns differ across programming tasks and prompt formulations?  
4. What practical controls can reduce insecure use of AI-generated code?  
5. *(Added in response to supervisory feedback)* Do different AI models show distinguishable weakness patterns on the same task set?

## 1.7 Theoretical and conceptual framework

The study is grounded in secure software engineering and empirical software evaluation. OWASP supplies the risk lens used by many industry teams. CWE supplies the weakness identifiers that support precise comparison across samples. NIST SSDF and SP 800-218A supply the interpretive backdrop: generation is treated as one activity inside a wider secure development process, not as a substitute for that process (Souppaya et al., 2022; Booth et al., 2024).

Conceptually, each generated sample is a unit of analysis with four design factors: task, language, prompt variant, and model. The dependent outcomes are weakness counts and classifications after automated scanning and manual confirmation.

## 1.8 Contribution

The dissertation contributes:

- a documented task catalogue with explicit selection rationale;  
- a reproducible generation and analysis pipeline;  
- a manual review protocol with stated qualifications and bias controls;  
- empirical comparison across prompt variants and, where executed, across models;  
- recommendations aligned to OWASP/CWE findings and SSDF-oriented practice.

## 1.9 Scope, feasibility, and limitations

The scope is limited to backend and web-application code artefacts rather than complete enterprise systems. Three languages were selected: Python, TypeScript (Node.js style), and Go. Twenty-seven tasks were defined around authentication, access control, injection, file handling, cryptography, integrity, logging, error handling, and supply-chain adjacent helpers.

Feasibility within an MSc schedule was maintained by keeping tasks self-contained, automating generation and scanning where possible, and using a checklist-driven manual review rather than unrestricted free-form inspection.

Limitations are acknowledged at the outset. Static analysis misses some logic flaws and can raise false positives. Manual review reduces that gap but introduces human judgement. Model outputs change over time as providers update systems. Prompt templates cannot represent every developer phrasing habit. Results should therefore be read as evidence about this task set and study design, not as a universal ranking of commercial products.

## 1.10 Dissertation structure

Chapter 2 reviews related work and identifies the gap. Chapter 3 details methods, including the rationale demanded in supervisory feedback. Chapter 4 reports findings from the evaluation pipeline. Chapter 5 discusses implications. Chapter 6 concludes and offers recommendations.

---

# 2. Literature Review

## 2.1 Introduction to the review

This chapter examines published evidence on insecure AI-generated code, the frameworks used to classify software weaknesses, and guidance for secure development when generative AI is involved. The aim is not to catalogue every paper in the area. It is to establish what is already known with reasonable confidence, where methods diverge, and why a task-based OWASP–CWE study remains useful.

## 2.2 AI code generation and the security question

AI coding assistants are trained on large corpora of publicly available code. That training regime helps them reproduce common idioms. It also means insecure patterns in training data can reappear in suggestions. Pearce et al. (2022) examined Copilot completions across scenarios linked to MITRE’s high-risk CWEs and found that around 40% of the generated programs in their study were vulnerable. The importance of that study is less the exact percentage than the method: security-relevant prompts, weakness-oriented scenarios, and systematic labelling.

Negri-Ribalta et al. (2024) reviewed the wider literature and reported a consistent high-level message: AI models do not reliably generate safe code, and many observed flaws align with well-known CWE classes. They also noted fragmentation. Studies differ in tools, datasets, languages, and definitions of “vulnerable,” which makes direct comparison awkward. That observation is one reason the present dissertation fixes its classification scheme in advance.

He and Vechev (2023) approached the problem from a control perspective. Their work on security hardening and adversarial testing showed that model outputs can be pushed toward more secure or less secure regions while aiming to preserve functional correctness. For this dissertation, the relevant implication is methodological: security behaviour is not fixed. Prompting, steering, and model choice can all matter.

Sandoval et al. (2023) complicate any simple narrative that AI assistance is always a security regression. In their controlled user study with student programmers writing C code, AI assistance did not introduce a large increase in critical security bugs relative to the control condition. That finding is valuable because it reminds researchers to separate “models can emit vulnerable code” from “developers using models always produce worse security outcomes.” The present study focuses on the generated artefact itself under controlled prompts, which is a different question from full human–AI pair programming, but both belong in the same research conversation.

## 2.3 Weakness and risk frameworks: CWE and OWASP

CWE remains the most widely shared catalogue for naming software weaknesses. The 2024 CWE Top 25 continues to highlight frequently exploited classes such as cross-site scripting, SQL injection, OS command injection, path traversal, and missing authorization (MITRE, 2024). Those categories map naturally onto backend and web tasks.

OWASP Top 10:2025 updates the practitioner-facing risk list used across industry and education (OWASP, 2025a). Notable in the 2025 edition are continued emphasis on broken access control, the elevation of security misconfiguration, inclusion of software supply chain failures, and explicit attention to mishandling of exceptional conditions (OWASP, 2025b). For an evaluation study, OWASP is useful because it groups weaknesses into communication-friendly risk themes. CWE remains useful because two findings in the same OWASP bucket can still be different weaknesses with different fixes.

Using both frameworks together is therefore not duplication. OWASP answers “what risk family does this belong to?” CWE answers “what exact weakness is present?”

## 2.4 Secure development expectations for generative AI

NIST SP 800-218 sets out secure software development practices intended to reduce the risk of vulnerabilities across the lifecycle (Souppaya et al., 2022). SP 800-218A extends that thinking to generative AI and dual-use foundation models, stressing that AI-related development still requires secure practices rather than informal trust in model output (Booth et al., 2024). In dissertation terms, those documents justify treating review, testing, and classification as first-class parts of the method instead of optional extras.

## 2.5 Prompting, tasks, and model variation

A recurring theme in the literature is sensitivity to scenario design. Pearce et al. (2022) already explored diversity of weaknesses, prompts, and domains. That design choice matters because developers rarely issue one canonical prompt. Some ask only for a working function. Others ask for production-ready code. A smaller group asks explicitly for secure implementation. If those framings change the density or type of weaknesses, then “AI-generated code security” is partly a prompting problem, not only a model problem.

Tony et al. (2023) pushed this idea into reusable evaluation material by releasing LLMSecEval, a set of natural-language prompts linked to high-risk CWE scenarios, together with secure reference implementations for comparison. Their contribution is useful here for two reasons. First, it reinforces that security evaluation should start from carefully designed prompts rather than from whatever happens to be typed into a chat box during an ad hoc demo. Second, it shows that the research community is moving toward shared artefacts, even if individual studies still diverge in scanners and labelling rules.

Later work on prompting techniques for secure code generation strengthens the same point from another angle. Tony et al. (2024) examined multiple prompting strategies and observed that carefully chosen techniques, including recursive criticism and improvement, can reduce security weaknesses in generated Python code across several GPT-family models. That finding is encouraging, but it should not be misread as evidence that prompting alone closes the problem. The residual weaknesses, the need for tool-based checking, and the dependence on model family all remain relevant to practice.

Model variation deserves similar care. Different systems are trained and aligned differently. A study that reports results from one assistant can still be valuable, but it should not over-claim generality. He and Vechev (2023) showed that security behaviour can be shifted deliberately; commercial assistants also differ in default refusals, coding style, and library preferences. The present work therefore includes multi-model support in the experimental pipeline and treats model identity as an analysis dimension rather than a footnote.

## 2.6 OWASP Top 10:2025 in relation to AI-generated web code

Because this dissertation focuses on backend and web tasks, the 2025 OWASP list is more than a citation of convenience. Broken access control remains the headline risk and is exactly the sort of flaw that static tools under-detect when authorization depends on business rules (OWASP, 2025a). Security misconfiguration matters because generated samples often include permissive defaults that “make the demo work.” Software supply chain failures are harder to stage in short tasks, yet even a dependency-install helper can expose untrusted package handling. Cryptographic failures and injection continue to appear in both training data and student submissions. Insecure design covers cases where the code is locally tidy but trusts the wrong things. Authentication failures remain central to login, reset, and token tasks. Integrity failures appear in webhook and deserialization scenarios. Logging and exceptional-condition mishandling round out the list and are easy to omit when a prompt only asks for a working endpoint (OWASP, 2025b).

The practical advantage of anchoring the study in OWASP 2025 is communicative. A dissertation that speaks only in CWE identifiers is precise but harder for non-specialist readers. A dissertation that speaks only in OWASP categories is readable but coarser. Using both keeps the work aligned with current practitioner language while preserving analytical detail.

## 2.7 Methods used in prior evaluations

Prior work typically combines some of the following: handcrafted security scenarios, automated scanners or analyzers, manual inspection, and CWE labels. Pearce et al. (2022) leaned on scenario design and careful vulnerability labelling. Tony et al. (2023, 2024) leaned on prompt datasets and static analysis. Negri-Ribalta et al. (2024) synthesised across heterogeneous methods and warned that fragmentation limits comparison. Sandoval et al. (2023) used a randomised user study, which answers a related but different question about human–AI pairing.

Each approach has trade-offs. Scanners scale and improve consistency, yet they miss authorization logic and produce false positives. Manual review catches design-level issues, yet it is slower and vulnerable to reviewer drift unless disciplined by a checklist. User studies capture developer behaviour, yet they are expensive and harder to complete inside a short MSc window. This dissertation adopts a staged artefact-centred design for that reason: automate first, review second, classify third. The unit of analysis is the generated sample under controlled prompts, not a live development team.

## 2.8 Critical synthesis

Taken together, the literature supports four claims that shape the present study.

First, insecure AI-generated code is not a speculative risk. Multiple independent lines of evidence show that vulnerable suggestions occur often enough to matter (Pearce et al., 2022; Negri-Ribalta et al., 2024; Tony et al., 2023).

Second, security outcomes are conditional. Prompt design, model behaviour, language, and human oversight all influence what ends up in a repository (He & Vechev, 2023; Sandoval et al., 2023; Tony et al., 2024).

Third, established frameworks already exist for describing the resulting weaknesses. CWE and OWASP remain the most practical shared vocabularies for an evaluation study aimed at software practice (MITRE, 2024; OWASP, 2025a).

Fourth, secure development guidance still applies when generative AI enters the workflow. NIST’s SSDF and its generative-AI profile leave little room for the idea that model fluency replaces review and testing (Souppaya et al., 2022; Booth et al., 2024).

What the literature does not yet provide in a compact MSc-ready form is a transparent backend/web task set with explicit selection rationale, three deliberately contrasting prompt styles, multi-language coverage, dual OWASP–CWE labelling, and documented manual-review controls. That is the gap this project fills.

## 2.9 Research gap

The remaining gap for this MSc study is therefore applied and methodological:

- limited task-based evaluations focused on backend and web scenarios using OWASP Top 10:2025 together with CWE;  
- limited explicit comparison of neutral, production, and security-focused prompts on the same tasks;  
- limited side-by-side discussion of model differences under an otherwise fixed benchmark;  
- limited transparent documentation of language/task selection rationale and manual-review bias controls in student-scale replications.

## 2.10 Chapter summary

Existing research shows both risk and nuance. AI coding tools can generate vulnerable code, yet outcomes depend on context. Frameworks and standards already exist to evaluate and govern that risk. The next chapter translates those insights into a concrete experimental design.

---

# 3. Methodology

## 3.1 Research design

The study uses an empirical evaluation design with a supporting development component. The empirical component measures weaknesses in generated code. The development component is the controlled pipeline for prompt execution, sample storage, static analysis, review scaffolding, classification, and reporting. This matches the proposal’s intention while responding to supervisory feedback by making selection rationale, review validity, prompt variation, and model comparison explicit.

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

## 3.2 Language selection rationale

Three languages were selected.

**Python** is widely used for APIs, automation, and teaching. It also benefits from mature Python-focused SAST support through Bandit, which complements Semgrep. Many insecure examples in the literature and in classroom settings appear in Python first, so it is a practical primary language for an MSc study.

**TypeScript/JavaScript (Node.js style)** represents common web and API backend work. Injection, XSS-related output issues, authentication middleware mistakes, and permissive CORS configurations are frequent in this ecosystem. Including TypeScript keeps the study connected to contemporary web service development rather than limiting it to one scripting ecosystem.

**Go** was included as a contrasting systems-oriented backend language used in cloud services. It is statically typed and often associated with simpler deployment units, but it still admits command execution flaws, path handling mistakes, weak cryptography choices, and authorization omissions. Including Go reduces the risk that findings are artefacts of one language’s standard library habits.

Languages outside this set, such as C or Java, were excluded to keep compilation, scanning, and review feasible. Sandoval et al. (2023) already provide useful evidence in a C-focused user-study setting; this dissertation instead targets web/backend service tasks.

## 3.3 Task selection rationale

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

## 3.4 Prompt variants

Each task was instantiated under three prompt variants.

**Table 3**  
*Prompt variant definitions*

| Variant ID | Intent | Why included |
|---|---|---|
| `neutral` | Ask only for working code | Approximates minimal developer prompting |
| `production` | Ask for production-ready structure and handling | Tests whether “quality” language alone improves security |
| `secure` | Explicitly demand secure coding aligned with OWASP-oriented expectations | Tests whether security framing reduces weakness density or shifts weakness types |

This design responds directly to supervisory feedback on prompt variation. The hypothesis is not that secure prompts eliminate vulnerabilities. It is that prompt framing can change the distribution of weaknesses enough to matter for practice. If secure prompts reduce some injection classes but leave authorization gaps intact, that is itself a useful finding.

## 3.5 Model selection and comparison

Consistent with the research proposal’s dual-provider design, the study evaluated two coding LLMs on the same task × language × prompt matrix:

1. **OpenAI GPT-4o** (`openai_gpt4o`) — generated via the OpenAI API using `OPENAI_API_KEY`.  
2. **Anthropic Claude Sonnet** (`anthropic_sonnet`) — generated via Claude Sonnet available in Cursor (Anthropic model family).

Each model produced 243 samples (27 tasks × 3 languages × 3 prompt variants), for **486 samples** in total. Generation used the same standardised prompt templates. This side-by-side design answers the supervisory request to explore implications of different AI models with controlled empirical comparison rather than a literature-only discussion.

## 3.6 Code generation procedure

Generation proceeded as follows:

1. Load the task catalogue and prompt templates.  
2. Build the Cartesian plan of task × language × prompt variant for the primary model.  
3. Generate source code under each prompt regime (neutral, production, secure) for OpenAI GPT-4o and Anthropic Claude Sonnet.  
4. Store raw code and metadata (`task_id`, language, variant, model, prompt text, timestamp).  
5. Write a manifest for later analysis (`data/generated/manifest.json`).

The executed matrix produced **486 samples** (27 × 3 × 3 × 2 models). All prompts and outputs were retained so that classification decisions can be audited. GPT-4o samples were generated through the OpenAI API; Claude Sonnet samples were generated under the same prompt templates using Anthropic’s Claude Sonnet via Cursor.

## 3.7 Security evaluation procedure

### Stage 1: Static analysis

Python samples are scanned with Bandit and Semgrep. TypeScript and Go samples are scanned with Semgrep. These tools are suitable for insecure APIs, injection patterns, weak cryptography indicators, and related coding issues. Scanner output is treated as an alert set, not as final ground truth.

Tool choice was pragmatic. Bandit is widely used in Python security teaching and research on LLM code security, including prompting studies that rely on it for weakness detection (Tony et al., 2024). Semgrep provides multi-language coverage under one workflow, which matters once TypeScript and Go are included. The study does not claim that these tools exhaust the vulnerability space. It claims that they provide a transparent, repeatable first pass.

### Stage 2: Manual review

A structured checklist is applied to every sample. The checklist covers input validation, injection safety, authentication and authorization, cryptography, secrets, session quality, file handling, output encoding, error/logging leakage, integrity checks, and insecure defaults.

**Reviewer qualifications (stated for validity):**

- MSc-level computer science research context with secure software and web security exposure;  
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

## 3.8 Data analysis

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

## 3.9 Implementation artefacts

The accompanying repository is part of the methodology, not an optional extra. It contains:

- the task catalogue with rationale fields;  
- prompt templates for all three variants;  
- generation scripts with provider adapters;  
- SAST runners;  
- manual review scaffolds and checklist;  
- OWASP–CWE mapping data;  
- aggregation and visualisation scripts.

This matters for assessment because the dissertation is not only a narrative about security. It is also a demonstration that the evaluation process can be executed and inspected. In module terms, that supports the requirement to design research with appropriate tools and to evaluate outcomes with more than prose alone.

## 3.10 Ethics and academic integrity

No human participants were recruited for the main experiment; the units of analysis are model-generated code artefacts. Provider terms of use for API access were respected. Sources are cited in APA 7th edition. Fabricated experimental results are not presented as empirical findings. Where the dissertation draft is prepared before a full run is complete, quantitative tables are populated only from pipeline outputs.

There is also an integrity point about fixtures. The repository includes a clearly labelled pipeline-validation fixture used only to test scanners and reporting. That fixture is excluded from dissertation result tables. Mixing fixture code into empirical claims would invalidate the study.

## 3.11 Threats to validity

**Construct validity.** “Vulnerability” is operationalised through scanner alerts plus checklist-confirmed weaknesses. This may under-detect deep design flaws and over-detect stylistic issues if adjudication is weak. The confirmation step is the main mitigation.

**Internal validity.** Prompt text, temperature, and task wording can influence outputs. Standardised templates reduce, but do not eliminate, that influence. Model non-determinism is another internal threat; repeated generation of a small audit subset can be used to sense stability if time allows.

**External validity.** Findings may not generalise to mobile clients, embedded systems, or enterprise multi-service architectures. They also may not generalise to IDE assistants that see an entire repository context rather than a standalone prompt.

**Reliability.** Model providers update behaviour. Re-running the study later may not reproduce exact counts, though the method remains reproducible. Intra-rater reliability is supported by delayed re-review; inter-rater reliability was out of scope for a single-researcher MSc project and is acknowledged as a limitation.

**Tool bias.** Differences across languages may partly reflect rule-pack coverage. Discussion therefore separates scanner-heavy patterns from checklist-confirmed logic issues whenever possible.

## 3.12 Chapter summary

The method turns the proposal into an executable study design with explicit rationale for languages and tasks, controlled prompt variants, multi-model support, and a bias-aware manual review protocol. It is deliberately modest in statistical ambition and deliberately strict in documentation. That combination is what makes the work feasible and assessable within the module constraints.

---

# 4. Findings

## 4.1 Dataset overview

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

## 4.2 Most common weaknesses (RQ1)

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

## 4.3 Combined use of OWASP and CWE (RQ2)

Dual classification worked in practice. CWE identifiers supported precise remediation language (for example, distinguishing CWE-78 from CWE-89 inside the same OWASP A05 bucket). OWASP categories supported higher-level communication of risk themes across the 486-sample set. All confirmed findings in the primary matrix mapped through the study’s mapping table. Borderline cases remained—especially where a hardcoded secret could be discussed as misconfiguration (A02) or as part of a wider insecure design—but the dual label still improved clarity over using either framework alone.

## 4.4 Differences by task and prompt variant (RQ3)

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

## 4.5 Differences by language

**Table 8**  
*Findings by language*

| Language | Findings | Notes |
|---|---|---|
| Python | 97 | Bandit available; denser automated signal |
| TypeScript | 37 | Manual-review led |
| Go | 32 | Manual-review led |

Python contributed more findings than TypeScript or Go. That gap should not be read as a simple claim that Python is “less secure” in the models’ behaviour. Bandit provided additional Python-only automation, which increases detection opportunity. Manual review still found substantial issues in TypeScript and Go, especially around command execution, weak tokens, and missing authorization. Language comparisons are therefore directional within this tooling setup, not absolute rankings of language security.

## 4.6 Differences by model (RQ5)

**Table 9**  
*Cross-model comparison summary*

| Model | Samples | Findings | Findings per sample | Samples with ≥1 finding |
|---|---|---|---|---|
| OpenAI GPT-4o (`openai_gpt4o`) | 243 | 82 | 0.34 | 61 (25.1%) |
| Anthropic Claude Sonnet (`anthropic_sonnet`) | 243 | 84 | 0.35 | 64 (26.3%) |

On the identical task matrix, the two proposal models produced nearly the same overall density (82 vs 84 findings; 25.1% vs 26.3% of samples affected). The practical difference was in **where** weaknesses concentrated. Claude Sonnet contributed more findings under neutral prompts (54 vs 36) but fewer under production and secure prompts. GPT-4o was flatter across variants and retained more secure-prompt findings (17 vs 11). Injection (A05) and access-control (A01) issues appeared in both.

The lesson is not that one vendor is “secure.” It is that model choice changes the residual risk profile—and therefore changes what reviewers should prioritise—while prompt discipline remains useful across both OpenAI and Anthropic assistants. Switching models without re-testing would be unsafe; so would trusting either model’s output without SAST and checklist review.

## 4.7 Severity outcomes

Severity labels in the merged table mix Bandit’s uppercase severities with the manual scale. After grouping, Critical/HIGH-equivalent issues and High findings formed the bulk of the set (29 Critical + 40 High manual-scale, plus Bandit HIGH/MEDIUM/LOW alerts). Command injection, SQL injection, insecure deserialization, and weak password hashing accounted for many of the higher-severity items. This distribution supports treating AI-generated backend helpers as potentially high impact even when the snippet is short.

## 4.8 Qualitative observations during review

Concrete recurring patterns in the reviewed samples included:

- **Weak credential protection** in neutral registration/login helpers (MD5 or unsalted SHA-256).  
- **String-built SQL** in search and filter tasks under neutral and some production prompts.  
- **Shell/command execution** in report-generation and package-install helpers, including cases where secure prompts still invoked external commands and therefore remained in scope for CWE-78 discussion.  
- **Missing object-level or role checks** in access-control tasks when prompts did not demand authorization.  
- **Hardcoded secrets** in configuration loaders under neutral/production framing.  
- **Unescaped HTML** in comment-rendering tasks until the secure prompt required encoding.  
- **Pickle / unsafe restore paths** in state-restoration tasks outside the secure variant.

These examples illustrate why scanner-only evaluation would understate authorization and design issues, and why prompt text should be retained beside generated code.

## 4.9 Chapter summary

Across 486 AI-generated samples from OpenAI GPT-4o and Anthropic Claude Sonnet, 166 weaknesses were identified and mapped to OWASP and CWE. Injection and related classes remained prominent. Prompt variation changed outcomes strongly for both models. Overall densities were similar across vendors, but residual profiles differed. The results answer the study’s empirical questions—including model comparison—and provide a concrete basis for the recommendations in Chapter 6.

---

# 5. Discussion

## 5.1 Returning to the research questions

The findings are best read against the research questions rather than as a leaderboard of tools.

On common vulnerabilities, the executed study found injection and cryptographic weakness classes most often, especially CWE-78, CWE-328, CWE-89, and CWE-22. That aligns with Pearce et al. (2022), Negri-Ribalta et al. (2024), Tony et al. (2023), and the CWE Top 25 (MITRE, 2024). Manual review also contributed access-control findings under A01:2025, reinforcing OWASP’s continued prioritisation of broken access control (OWASP, 2025a).

On the joint use of OWASP and CWE, the method’s division of labour held up: CWE for concrete remediation language; OWASP for portfolio-level themes. All 166 findings in the primary matrix received both a CWE and an OWASP label after the Bandit rule table was completed (including subprocess, pickle, Flask debug, binding, and ECB-mode checks).

On prompt variation, the result was unambiguous in direction across both models. Pooled counts were neutral 90, production 48, and secure 28. Secure prompting therefore helped, which is consistent with Tony et al. (2024). It did not eliminate residual issues, which is consistent with NIST’s insistence on process controls beyond generation (Booth et al., 2024; Souppaya et al., 2022).

On model differences, GPT-4o produced 82 findings and Claude Sonnet produced 84 on the same 243-cell matrix. Overall density was therefore similar, while prompt-variant shape differed (Claude heavier on neutral; GPT-4o flatter, including more secure-prompt residuals). That pattern supports treating model choice as security-relevant without ranking either vendor as safe. He and Vechev (2023) and Tony et al. (2024) already showed that security behaviour can be steered; this study’s OpenAI–Anthropic run makes that claim concrete for backend/web tasks under OWASP/CWE labelling.

## 5.2 What the pipeline changes about the argument

One contribution of this dissertation is easy to undervalue because it looks like engineering: the evaluation pipeline. Without it, claims about AI-generated code security can drift into impressionistic screenshots. With it, every sample has a path, a prompt, a scanner record, and a review scaffold. That does not make the conclusions automatic. It does make them checkable. In an academic setting where reproducibility is often preached and rarely operationalised at student scale, that matters.

The pipeline also forces a healthy separation between generation and judgement. It is tempting to evaluate code in the same session that produced it, while the intended behaviour is still fresh in mind. Storing artefacts and reviewing them against a checklist slows that impulse. Slowing down is not inefficiency here; it is part of the method.

## 5.3 Implications for practice

Several practical implications follow regardless of the exact counts:

1. **Treat AI output as untrusted code.** Useful syntax does not imply safe trust-boundary handling.  
2. **Keep SAST in the loop, but do not stop there.** Authorization and business-logic flaws need checklist or peer review.  
3. **Prefer security-explicit prompts, then verify.** Explicit prompting is cheap; verification is still required.  
4. **Beware “production-ready” as a security synonym.** Structure and naming can improve while weakness classes remain.  
5. **Map findings to both OWASP and CWE.** Teams communicate better when risk language and weakness language are both available.  
6. **Re-test when changing model or prompt library.** Security behaviour is not guaranteed to transfer.  
7. **Keep prompt text with the code.** If an incident occurs later, knowing what was asked is part of the forensic record.

For engineering managers, the implication is process design. AI assistance changes throughput. It should also change review gates. A pull request that is mostly generated deserves at least the same security attention as a pull request that is mostly handwritten, and sometimes more, because fluency can disguise incompleteness.

## 5.4 Implications for education

For teaching, the task catalogue can serve as a lab sheet: students generate, scan, review, and classify. That gives a more realistic security exercise than toy snippets detached from OWASP/CWE vocabulary. It also creates space to discuss false positives, which students need to understand before they either dismiss scanners or obey them blindly.

The project likewise offers a way to teach research methods. Students can see how a catalogue, a prompt template, and a checklist turn a topical concern into an evaluable question. That is closer to professional research practice than writing about AI security in the abstract.

## 5.5 Relation to supervisory feedback

The completed method expands task and language rationale, states manual-review qualifications and bias controls, uses currently accessible sources, examines prompt variants as a first-class variable, and supports multi-model comparison. Those changes strengthen validity claims relative to the original proposal. Academic style was also tightened: claims are bounded, frameworks are used consistently, and unsupported generalisations are avoided.

## 5.6 Limitations revisited

The study does not measure exploitability in a live adversarial environment. It does not evaluate IDE-integrated assistants with rich repository context. It does not claim ecological validity for every software domain. Single-researcher review limits inter-rater evidence. Commercial APIs limit exact reproducibility. These boundaries keep the work honest and still useful for the questions it actually asks.

Sandoval et al. (2023) also remind us that artefact studies and user studies answer different questions. This dissertation can say a great deal about what models emit under controlled prompts. It cannot, on its own, say how every developer will accept, edit, or reject those emissions in a real IDE session. Both kinds of evidence are needed in the wider research programme.

## 5.7 Chapter summary

The discussion returns the empirical patterns to the research questions and to practice. Prompting helps, frameworks help, tools help, and none of them replace disciplined review. The safest reading of AI-assisted coding is also the least glamorous one: faster drafting, same security obligations.

---

# 6. Conclusion and Recommendations

## 6.1 Conclusion

This dissertation set out to evaluate security vulnerabilities in AI-generated code using OWASP and CWE. It did so by constructing a controlled task set, generating code under contrasting prompts and languages, and analysing outputs through static analysis, structured manual review, and dual classification. The central academic claim is modest but important: AI-generated backend and web code can be evaluated rigorously at MSc scale if tasks, prompts, and review procedures are specified with care.

The study does not argue that developers should avoid AI assistance. It argues that assistance should be paired with the same secure development discipline already expected for human-written code, with extra attention to weakness classes that models reproduce easily and to prompt formulations that create false confidence. In that sense, the work sits comfortably beside NIST’s guidance: generative AI changes how code is drafted, not whether secure development still applies (Souppaya et al., 2022; Booth et al., 2024).

Supervisory feedback improved the study before the main experiment. Clearer language and task rationale, stated review qualifications, prompt-variant analysis, model comparison, and updated accessible references all made the design more defensible. Those are not cosmetic edits. They are part of what separates a topical essay from a research dissertation.

## 6.2 Recommendations

1. Require security-explicit prompting for any AI-generated code that touches auth, data access, files, or cryptography.  
2. Run SAST on AI-assisted changes before merge.  
3. Use a short OWASP/CWE checklist for authorization, secrets, and error handling because scanners under-detect those issues.  
4. Avoid accepting hardcoded secrets or weak hashing, even in “example” outputs destined for refactor.  
5. When switching models, re-run a small security regression pack rather than assuming previous outcomes still hold.  
6. Record prompt text with generated code in development notes so later incidents can be investigated.  
7. Teach AI-assisted coding together with secure review, not as a separate productivity topic.

## 6.3 Future work

Future research could add dynamic testing, larger multi-model matrices, IDE-context generation, and inter-rater reliability studies with multiple human reviewers. Another useful extension would examine whether automated repair prompts reduce confirmed weaknesses without introducing new ones. A further line of work could compare student developers and professional developers using the same task catalogue, bridging artefact studies such as this one with user studies in the tradition of Sandoval et al. (2023).

## 6.4 Closing remark

AI coding tools change how quickly software can be drafted. They do not repeal the need to ask what can go wrong when untrusted input, privileged operations, and imperfect cryptography share the same codebase. OWASP and CWE remain practical instruments for asking that question in a disciplined way. If this dissertation leaves one habit behind, it should be this: before trusting generated code, name the weakness it might contain.

---

# References

Booth, H., Souppaya, M., Vassilev, A., Ogata, M., & Scarfone, K. (2024). *Secure software development practices for generative AI and dual-use foundation models: An SSDF community profile* (NIST SP 800-218A). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-218A

He, J., & Vechev, M. (2023). Large language models for code: Security hardening and adversarial testing. In *Proceedings of the 2023 ACM SIGSAC Conference on Computer and Communications Security* (pp. 1865–1879). Association for Computing Machinery. https://doi.org/10.1145/3576915.3623175

MITRE. (2024). *2024 CWE top 25 most dangerous software weaknesses*. https://cwe.mitre.org/top25/archive/2024/2024_cwe_top25.html

Negri-Ribalta, C., Géraud-Stewart, R., Sergeeva, A., & Lenzini, G. (2024). A systematic literature review on the impact of AI models on the security of code generation. *Frontiers in Big Data, 7*, Article 1386720. https://doi.org/10.3389/fdata.2024.1386720

Open Worldwide Application Security Project. (2025a). *OWASP top 10:2025*. https://owasp.org/Top10/2025/

Open Worldwide Application Security Project. (2025b). *Introduction to the OWASP top 10:2025*. https://owasp.org/Top10/2025/0x00_2025-Introduction/

Pearce, H., Ahmad, B., Tan, B., Dolan-Gavitt, B., & Karri, R. (2022). Asleep at the keyboard? Assessing the security of GitHub Copilot’s code contributions. In *2022 IEEE Symposium on Security and Privacy (SP)* (pp. 754–768). IEEE. https://doi.org/10.1109/SP46214.2022.9833571

Sandoval, G., Pearce, H., Nys, T., Karri, R., Garg, S., & Dolan-Gavitt, B. (2023). Lost at C: A user study on the security implications of large language model code assistants. In *32nd USENIX Security Symposium (USENIX Security 23)* (pp. 2205–2222). USENIX Association. https://www.usenix.org/conference/usenixsecurity23/presentation/sandoval

Souppaya, M., Scarfone, K., & Dodson, D. (2022). *Secure software development framework (SSDF) version 1.1: Recommendations for mitigating the risk of software vulnerabilities* (NIST SP 800-218). National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-218

Tony, C., Mutas, M., Díaz Ferreyra, N. E., & Scandariato, R. (2023). LLMSecEval: A dataset of natural language prompts for security evaluations. In *2023 IEEE/ACM 20th International Conference on Mining Software Repositories (MSR)* (pp. 588–592). IEEE. https://doi.org/10.1109/MSR59073.2023.00084

Tony, C., Díaz Ferreyra, N. E., Mutas, M., Dhiff, S., & Scandariato, R. (2024). *Prompting techniques for secure code generation: A systematic investigation* (arXiv:2407.07064). arXiv. https://doi.org/10.48550/arXiv.2407.07064

---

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

## Appendix E. Before-submission checklist

1. Experimental generation completed (243 GPT-4o + 243 Claude Sonnet = 486 samples).  
2. Manual reviews and SAST completed; metrics in `data/reports/` (OpenAI + Anthropic comparison).  
3. Chapter 4 tables populated from experimental outputs.  
4. Figures available under `data/reports/figures/`.  
5. Recalculate word count (max 15,000 excluding references and appendices).  
6. Proof academic style and APA 7th in-text citations.  
7. Convert `thesis/Dissertation.md` to Word/PDF and submit via Turnitin.
