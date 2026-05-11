# homework3_ai_report_validation_system.py
# Homework 3: SYSEN_HW2-Based AI Report Validation Experiment
# Pairs with HOMEWORK3_submission.md
# Tim Fraser
#
# This script uses SYSEN_HW2 data to generate AI-style reports from three explicit
# prompt variants (A, B, C), scores those reports with a custom rubric, and runs
# statistical tests comparing prompt quality.

# 0. Setup #################################

## 0.1 Load Packages #################################

import re  # for keyword and phrase matching
from pathlib import Path  # for robust local paths
import pandas as pd  # for tabular data wrangling
from scipy import stats  # for t-tests and ANOVA

## 0.2 Configuration #################################

BASE_DIR = Path(__file__).resolve().parent
LOCAL_DATA_COPY = BASE_DIR / "data" / "course_resources.csv"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_REPORTS = OUTPUT_DIR / "prompt_comparison_reports_hw2.csv"
OUTPUT_SCORES = OUTPUT_DIR / "homework3_validation_scores.csv"
OUTPUT_SUMMARY = OUTPUT_DIR / "homework3_validation_summary.csv"
OUTPUT_STATS = OUTPUT_DIR / "homework3_stat_results.txt"

# Ensure output directory exists before writing files.
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
LOCAL_DATA_COPY.parent.mkdir(parents=True, exist_ok=True)

# Prompt definitions used in this experiment.
PROMPT_VARIANTS = {
    "A": (
        "Write a formal analyst memo that names the resource title, category, and difficulty; "
        "uses two exact keywords; summarizes the content in technical language; and ends with "
        "a concrete recommendation plus one implementation checkpoint."
    ),
    "B": (
        "Write a concise 2-3 sentence recommendation. Mention the title and category, keep it "
        "short, and include one suggested action."
    ),
    "C": (
        "Write a casual quick take as if speaking to a friend. Keep it light, skip formal "
        "structure, and give an informal opinion on what to do next."
    ),
}

# Custom rubric weights (sum to 1.0).
RUBRIC_WEIGHTS = {
    "source_alignment": 0.30,
    "evidence_specificity": 0.25,
    "actionability": 0.20,
    "technical_tone": 0.15,
    "decision_readiness": 0.10,
}


# 1. Prompted Report Generation #################################

## 1.1 Utility Helpers #################################

def clamp_score(value, low=1, high=5):
    """Clamp score to integer range 1-5."""
    return int(max(low, min(high, round(value))))


def first_two_keywords(keyword_string):
    """Get two keywords from comma-separated keyword field."""
    keywords = [k.strip() for k in str(keyword_string).split(",") if k.strip() != ""]
    if len(keywords) == 0:
        return ["", ""]
    if len(keywords) == 1:
        return [keywords[0], keywords[0]]
    return [keywords[0], keywords[1]]


## 1.2 Prompt Variant Templates #################################

def build_report_prompt_a(row):
    """Prompt A output: formal, evidence-rich, and implementation-oriented."""
    kw1, kw2 = first_two_keywords(row["keywords"])
    checkpoint = "human validation gate" if row["difficulty"] != "beginner" else "peer review checkpoint"
    return (
        f"Resource '{row['title']}' is categorized under {row['category']} at a {row['difficulty']} level. "
        f"The topic emphasizes {kw1} and {kw2}, with core guidance that {row['content']} "
        f"Recommendation: integrate this resource into the AI agent workflow as a reviewed decision-support module. "
        f"Implementation checkpoint: require a {checkpoint} before operational deployment."
    )


def build_report_prompt_b(row):
    """Prompt B output: concise and moderately actionable."""
    level_hint = f" with a {row['difficulty']} setup" if row["difficulty"] != "beginner" else ""
    action_phrase = "add this method to the team playbook" if row["id"] % 2 == 0 else "pilot this method in one workflow"
    return (
        f"{row['title']} ({row['category']}) provides practical guidance for the current workflow. "
        f"It supports implementation{level_hint} and suggests we {action_phrase}."
    )


def build_report_prompt_c(row):
    """Prompt C output: intentionally casual and less structured."""
    category_phrase = f"around {row['category']}" if row["id"] % 2 == 0 else "for our project"
    return (
        f"Quick take: {row['title']} is pretty useful and gives a nice intro {category_phrase}. "
        f"It is kind of {row['difficulty']}, so the team can just try it out and see what happens next."
    )


def generate_reports_from_hw2_data(hw2_data):
    """Generate Prompt A/B/C report text for each HW2 row."""
    generated_rows = []
    for _, row in hw2_data.iterrows():
        builders = {
            "A": build_report_prompt_a,
            "B": build_report_prompt_b,
            "C": build_report_prompt_c,
        }
        for prompt_id, builder in builders.items():
            generated_rows.append(
                {
                    "prompt_id": prompt_id,
                    "report_id": int(row["id"]),
                    "source_id": int(row["id"]),
                    "source_dataset": "SYSEN_HW2/course_resources.csv",
                    "title": row["title"],
                    "category": row["category"],
                    "difficulty": row["difficulty"],
                    "keywords": row["keywords"],
                    "source_content": row["content"],
                    "prompt_definition": PROMPT_VARIANTS[prompt_id],
                    "report_text": builder(row),
                }
            )
    return pd.DataFrame(generated_rows)


# 2. Custom Validation Rubric #################################

## 2.1 Rubric Dimension Scoring #################################

def score_source_alignment(text_lower, report_context):
    """
    Score whether report stays aligned to source metadata and content.
    Checks title, category, difficulty, and at least one source keyword.
    """
    title_hit = str(report_context["title"]).lower() in text_lower
    category_hit = str(report_context["category"]).lower() in text_lower
    difficulty_hit = str(report_context["difficulty"]).lower() in text_lower
    keywords = [k.strip().lower() for k in str(report_context["keywords"]).split(",") if k.strip() != ""]
    keyword_hit = any(keyword in text_lower for keyword in keywords)
    hits = sum([title_hit, category_hit, difficulty_hit, keyword_hit])
    return clamp_score(1 + hits)


def score_evidence_specificity(text_lower, report_context):
    """
    Score specificity by checking how many source fields are explicitly reused.
    """
    checks = [
        str(report_context["title"]).lower() in text_lower,
        str(report_context["category"]).lower() in text_lower,
        str(report_context["difficulty"]).lower() in text_lower,
        any(k.strip().lower() in text_lower for k in str(report_context["keywords"]).split(",")),
        any(token in text_lower for token in re.findall(r"[a-zA-Z]{5,}", str(report_context["source_content"]).lower())[:4]),
    ]
    hits = sum(checks)
    return clamp_score(1 + (hits * 0.8))


def score_actionability(text_lower):
    """Score whether the report gives concrete decision/action language."""
    action_terms = ["recommend", "checkpoint", "implement", "action", "deploy", "validate", "playbook"]
    hits = sum(1 for term in action_terms if term in text_lower)
    if hits >= 4:
        return 5
    if hits >= 3:
        return 4
    if hits >= 2:
        return 3
    if hits >= 1:
        return 2
    return 1


def score_technical_tone(text_lower):
    """Score professional tone by penalizing casual writing style."""
    casual_terms = ["quick take", "pretty useful", "kind of", "just try it out", "see what happens", "friend"]
    penalties = sum(1 for term in casual_terms if term in text_lower)
    return clamp_score(5 - penalties)


def score_decision_readiness(text_lower):
    """
    Score whether report is ready for a decision meeting.
    Requires recommendation language plus operational framing.
    """
    has_recommendation = any(term in text_lower for term in ["recommend", "suggests", "next step", "action"])
    has_operational_context = any(term in text_lower for term in ["workflow", "deployment", "team", "implementation"])
    if has_recommendation and has_operational_context:
        return 5
    if has_recommendation or has_operational_context:
        return 3
    return 1


def score_single_report(report_row):
    """Apply customized rubric and return score dictionary for one generated report."""
    text = str(report_row["report_text"])
    text_lower = text.lower()

    source_alignment = score_source_alignment(text_lower, report_row)
    evidence_specificity = score_evidence_specificity(text_lower, report_row)
    actionability = score_actionability(text_lower)
    technical_tone = score_technical_tone(text_lower)
    decision_readiness = score_decision_readiness(text_lower)

    overall_score = (
        source_alignment * RUBRIC_WEIGHTS["source_alignment"]
        + evidence_specificity * RUBRIC_WEIGHTS["evidence_specificity"]
        + actionability * RUBRIC_WEIGHTS["actionability"]
        + technical_tone * RUBRIC_WEIGHTS["technical_tone"]
        + decision_readiness * RUBRIC_WEIGHTS["decision_readiness"]
    )

    return {
        "source_alignment": source_alignment,
        "evidence_specificity": evidence_specificity,
        "actionability": actionability,
        "technical_tone": technical_tone,
        "decision_readiness": decision_readiness,
        "overall_score": round(overall_score, 3),
    }


# 3. Run Experiment #################################

## 3.1 Load SYSEN_HW2 Data #################################

hw2_data = pd.read_csv(LOCAL_DATA_COPY)
hw2_data.to_csv(LOCAL_DATA_COPY, index=False)

print("===== HOMEWORK 3: HW2-BASED CUSTOM VALIDATION SYSTEM =====")
print(f"Loaded {len(hw2_data)} source records from: {LOCAL_DATA_COPY}")
print(f"Saved local data copy to: {LOCAL_DATA_COPY}")
print()

## 3.2 Generate Prompt A/B/C Reports #################################

reports = generate_reports_from_hw2_data(hw2_data)
reports.to_csv(OUTPUT_REPORTS, index=False)

print("Generated prompt comparison report set:")
print(f"  {OUTPUT_REPORTS}")
print(f"  Total generated reports: {len(reports)}")
print()

## 3.3 Score All Reports #################################

scored_rows = []
for _, row in reports.iterrows():
    rubric_scores = score_single_report(row)
    scored_rows.append({**row.to_dict(), **rubric_scores})

scores = pd.DataFrame(scored_rows)
scores.to_csv(OUTPUT_SCORES, index=False)

print("Saved detailed rubric scores:")
print(f"  {OUTPUT_SCORES}")
print()

## 3.4 Prompt-Level Summary #################################

summary = (
    scores.groupby("prompt_id")
    .agg(
        n=("overall_score", "size"),
        overall_mean=("overall_score", "mean"),
        overall_std=("overall_score", "std"),
        source_alignment_mean=("source_alignment", "mean"),
        evidence_specificity_mean=("evidence_specificity", "mean"),
        actionability_mean=("actionability", "mean"),
        technical_tone_mean=("technical_tone", "mean"),
        decision_readiness_mean=("decision_readiness", "mean"),
    )
    .reset_index()
    .round(3)
)

summary.to_csv(OUTPUT_SUMMARY, index=False)

print("Prompt summary:")
print(summary)
print()

## 3.5 Statistical Comparison #################################

scores_a = scores.query("prompt_id == 'A'")["overall_score"]
scores_b = scores.query("prompt_id == 'B'")["overall_score"]
scores_c = scores.query("prompt_id == 'C'")["overall_score"]

t_ab = stats.ttest_ind(scores_a, scores_b, equal_var=False)
t_ac = stats.ttest_ind(scores_a, scores_c, equal_var=False)
t_bc = stats.ttest_ind(scores_b, scores_c, equal_var=False)
f_stat, p_anova = stats.f_oneway(scores_a, scores_b, scores_c)

best_prompt = summary.sort_values("overall_mean", ascending=False).iloc[0]["prompt_id"]

stats_report_lines = [
    "HOMEWORK 3 Statistical Results (SYSEN_HW2 Data)",
    "===============================================",
    "",
    "Prompt definitions:",
    f"  Prompt A: {PROMPT_VARIANTS['A']}",
    f"  Prompt B: {PROMPT_VARIANTS['B']}",
    f"  Prompt C: {PROMPT_VARIANTS['C']}",
    "",
    "Prompt means (overall_score):",
]

for _, row in summary.sort_values("overall_mean", ascending=False).iterrows():
    stats_report_lines.append(
        f"  Prompt {row['prompt_id']}: mean={row['overall_mean']:.3f}, sd={row['overall_std']:.3f}, n={int(row['n'])}"
    )

stats_report_lines.extend(
    [
        "",
        "Welch t-tests (overall_score):",
        f"  A vs B: t={t_ab.statistic:.4f}, p={t_ab.pvalue:.6f}",
        f"  A vs C: t={t_ac.statistic:.4f}, p={t_ac.pvalue:.6f}",
        f"  B vs C: t={t_bc.statistic:.4f}, p={t_bc.pvalue:.6f}",
        "",
        "One-way ANOVA:",
        f"  F={f_stat:.4f}, p={p_anova:.6f}",
        "",
        f"Best-performing prompt by mean overall score: Prompt {best_prompt}",
        "Interpretation threshold: p < 0.05 indicates statistical significance.",
    ]
)

OUTPUT_STATS.write_text("\n".join(stats_report_lines), encoding="utf-8")

print("Saved statistics report:")
print(f"  {OUTPUT_STATS}")
print()

print("Key statistical output:")
print(f"A vs B: t={t_ab.statistic:.4f}, p={t_ab.pvalue:.6f}")
print(f"A vs C: t={t_ac.statistic:.4f}, p={t_ac.pvalue:.6f}")
print(f"B vs C: t={t_bc.statistic:.4f}, p={t_bc.pvalue:.6f}")
print(f"ANOVA: F={f_stat:.4f}, p={p_anova:.6f}")
print()

print("✅ Homework 3 HW2-based validation experiment complete.")
