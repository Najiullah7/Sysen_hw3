# 📌 HOMEWORK

## Homework 3 Submission: AI Report Validation System

🕒 *Estimated Time: 3-4 hours*

---

## 📋 Homework Overview

This homework compiles my work into a complete **AI report validation system** that is grounded in `SYSEN_HW2` data. I used a local data copy at `11_decision_support/homework3_submission/data/course_resources.csv` (copied from `SYSEN_HW2/course_resources.csv`) as the source dataset, generated Prompt A/B/C report variants for each row, and then evaluated those outputs using a customized rubric and statistical testing.

This submission builds on:
- Homework 2 data source (original): [`SYSEN_HW2/course_resources.csv`](../../SYSEN_HW2/course_resources.csv)
- Homework 3 local data copy used by script: [`data/course_resources.csv`](data/course_resources.csv)
- Homework 2 AI system context: [`SYSEN_HW2/homework2_ai_agent_system.py`](../../SYSEN_HW2/homework2_ai_agent_system.py)
- Module 9 quality control concepts from [`LAB_ai_quality_control.md`](../../09_text_analysis/LAB_ai_quality_control.md)

---

## ✅ Your Deliverable

### AI Report Validation System [100 pts]

**Requirements:**

- [x] **📝 [30 pts] Writing Component**

I designed a custom validator focused on decision-support quality for systems engineering resource recommendations. Instead of using the LAB's default Likert-only framework, I used five task-specific dimensions: `source_alignment`, `evidence_specificity`, `actionability`, `technical_tone`, and `decision_readiness`. Each dimension is scored from 1-5, and `overall_score` is computed as a weighted average.

The pipeline starts with `11_decision_support/homework3_submission/data/course_resources.csv` (10 records), then generates 30 AI-style reports total (10 per prompt) using explicit prompt definitions. Prompt A is formal and evidence-rich, Prompt B is concise and moderately actionable, and Prompt C is intentionally casual and less structured. The scoring logic checks alignment with source fields (title/category/difficulty/keywords), evidence detail, actionability, technical tone, and decision readiness.

Experimentally, Prompt A was the strongest performer. Mean overall scores were: Prompt A = 5.000, Prompt B = 3.790, Prompt C = 2.715. Pairwise Welch t-tests were all significant: A vs B (`t=10.6626`, `p=0.000002`), A vs C (`t=19.4258`, `p<0.000001`), and B vs C (`t=6.5772`, `p=0.000004`). One-way ANOVA was also significant (`F=146.7579`, `p<0.000001`).

A design challenge was balancing fairness and discriminative power. If the rubric is too strict, concise reports are over-penalized; if it is too lenient, casual language passes too easily. The final weighted rubric made these tradeoffs transparent and gave a defensible basis for selecting Prompt A in a decision-support workflow.

- [x] **🔗 [20 pts] Git Repository Links**

Core implementation:
- Homework 3 validation script: [homework3_ai_report_validation_system.py](https://github.com/timothyfraser/dsai/blob/main/11_decision_support/homework3_submission/homework3_ai_report_validation_system.py)
- Generated Prompt A/B/C reports from HW2 data: [prompt_comparison_reports_hw2.csv](https://github.com/timothyfraser/dsai/blob/main/11_decision_support/homework3_submission/outputs/prompt_comparison_reports_hw2.csv)
- Detailed rubric scores output: [homework3_validation_scores.csv](https://github.com/timothyfraser/dsai/blob/main/11_decision_support/homework3_submission/outputs/homework3_validation_scores.csv)
- Prompt-level summary output: [homework3_validation_summary.csv](https://github.com/timothyfraser/dsai/blob/main/11_decision_support/homework3_submission/outputs/homework3_validation_summary.csv)
- Statistical test output: [homework3_stat_results.txt](https://github.com/timothyfraser/dsai/blob/main/11_decision_support/homework3_submission/outputs/homework3_stat_results.txt)

Validated report sources:
- Homework 2 source data (original): [course_resources.csv](https://github.com/timothyfraser/dsai/blob/main/SYSEN_HW2/course_resources.csv)
- Homework 3 local source data (used in this run): [course_resources.csv](https://github.com/timothyfraser/dsai/blob/main/11_decision_support/homework3_submission/data/course_resources.csv)
- Homework 2 project context: [SYSEN_HW2/homework2_ai_agent_system.py](https://github.com/timothyfraser/dsai/blob/main/SYSEN_HW2/homework2_ai_agent_system.py)

- [x] **📸 [25 pts] Screenshots/Outputs**

Output Sample 1 - script execution:

```text
===== HOMEWORK 3: HW2-BASED CUSTOM VALIDATION SYSTEM =====
Loaded 10 source records from: .../homework3_submission/data/course_resources.csv
Generated prompt comparison report set: .../homework3_submission/outputs/prompt_comparison_reports_hw2.csv
Saved detailed rubric scores: .../homework3_submission/outputs/homework3_validation_scores.csv
Saved statistics report: .../homework3_submission/outputs/homework3_stat_results.txt
```

Output Sample 2 - Prompt Definitions:

```text
Prompt A: Write a formal analyst memo that names the resource title, category, and difficulty; uses two exact keywords; summarizes the content in technical language; and ends with a concrete recommendation plus one implementation checkpoint.
Prompt B: Write a concise 2-3 sentence recommendation. Mention the title and category, keep it short, and include one suggested action.
Prompt C: Write a casual quick take as if speaking to a friend. Keep it light, skip formal structure, and give an informal opinion on what to do next.
```

Output Sample 3 - prompt-level comparison:

```text
prompt_id,n,overall_mean,overall_std,source_alignment_mean,evidence_specificity_mean,actionability_mean,technical_tone_mean,decision_readiness_mean
A,10,5.000,0.000,5.0,5.0,5.0,5.0,5.0
B,10,3.790,0.359,3.9,3.4,2.6,5.0,5.0
C,10,2.715,0.372,3.9,3.5,1.1,1.0,3.0
```

Output Sample 4 - statistical results:

```text
Welch t-tests (overall_score):
  A vs B: t=10.6626, p=0.000002
  A vs C: t=19.4258, p=0.000000
  B vs C: t=6.5772, p=0.000004

One-way ANOVA:
  F=146.7579, p=0.000000
```

Output Sample 5 - single generated report example:

```text
Prompt A report example (source_id=1):
"Resource 'System Dynamics Basics' is categorized under modeling at a beginner level... Recommendation: integrate this resource into the AI agent workflow..."
```

- [x] **📚 [25 pts] Documentation**

### Validation Criteria Table

| Dimension | Scale | Description | Measurement Approach | Weight |
|---|---|---|---|---|
| `source_alignment` | 1-5 | Checks whether report reflects source metadata | Matches title/category/difficulty and at least one keyword | 0.30 |
| `evidence_specificity` | 1-5 | Rewards concrete grounding in source details | Measures explicit reuse of source fields/content tokens | 0.25 |
| `actionability` | 1-5 | Scores recommendation usefulness for decisions | Detects implementation/action terms | 0.20 |
| `technical_tone` | 1-5 | Penalizes casual writing style | Detects informal phrases and applies tone penalties | 0.15 |
| `decision_readiness` | 1-5 | Checks meeting-ready recommendation framing | Requires recommendation + operational context | 0.10 |

This differs from the LAB template by using **domain-specific criteria and explicit weighted scoring** rather than equal-weight generic Likert dimensions.

### Experimental Design

- Prompt groups compared: `A`, `B`, `C`
- Reports per prompt: `10`
- Total sample size: `30`
- Response variable: `overall_score` from weighted custom rubric
- Null hypothesis (`H0`): prompt means are equal on overall score
- Alternative hypothesis (`H1`): at least one prompt has a different mean

### Statistical Analysis

- Pairwise tests: Welch t-tests (`A vs B`, `A vs C`, `B vs C`)
- Multi-group test: one-way ANOVA (`A`, `B`, `C`)
- Decision threshold: `p < 0.05`
- Result: Prompt A performed significantly better than Prompt B and Prompt C

### System Design and Technical Details

- Main script: `11_decision_support/homework3_submission/homework3_ai_report_validation_system.py`
- Input data: `11_decision_support/homework3_submission/data/course_resources.csv`
- Outputs:
  - `11_decision_support/homework3_submission/outputs/prompt_comparison_reports_hw2.csv`
  - `11_decision_support/homework3_submission/outputs/homework3_validation_scores.csv`
  - `11_decision_support/homework3_submission/outputs/homework3_validation_summary.csv`
  - `11_decision_support/homework3_submission/outputs/homework3_stat_results.txt`
- Python packages: `pandas`, `scipy`

### Usage Instructions

1. Install dependencies:
   - `pip install pandas scipy`
2. Run from repository root:
   - `python3 11_decision_support/homework3_submission/homework3_ai_report_validation_system.py`
3. Check output files in `11_decision_support/homework3_submission/outputs/`.
4. Use summary and stats files in the final report write-up.

**Total: 100 pts**

---

## 📤 To Submit

- For credit: This submission includes all four required components (writing, git links, outputs, and documentation) for the AI Report Validation System.
- Export this file into your requested `.docx` format before Canvas submission.

---

![](../../docs/images/homework.png)

---

← 🏠 [Back to Top](#HOMEWORK)
