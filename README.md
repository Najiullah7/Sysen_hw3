# Homework 3 Submission Folder

This folder contains a Homework 3 submission package based on `SYSEN_HW2` data.

## Contents

- `HOMEWORK3_submission.md` - completed written submission
- `homework3_ai_report_validation_system.py` - validation experiment script
- `data/course_resources.csv` - local copy of source data (from `SYSEN_HW2/course_resources.csv`)
- `outputs/prompt_comparison_reports_hw2.csv` - generated Prompt A/B/C reports from `SYSEN_HW2/course_resources.csv`
- `outputs/homework3_validation_scores.csv` - detailed report-level rubric scores (generated)
- `outputs/homework3_validation_summary.csv` - prompt-level summary metrics (generated)
- `outputs/homework3_stat_results.txt` - t-test and ANOVA results (generated)

## Run

From repository root:

```bash
python3 11_decision_support/homework3_submission/homework3_ai_report_validation_system.py
```

The script writes result files into `outputs/`.
