import pandas as pd
import os


# =========================================================
# FORGETTING-RISK PREDICTOR
# =========================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "aspirants.csv")


# ---------------------------------------------------------
# LOAD DATASET
# ---------------------------------------------------------

try:
    data = pd.read_csv(DATA_FILE)

    numeric_columns = [
        "score",
        "study_hours",
        "accuracy",
        "mock_tests",
        "consistency"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )

    data = data.dropna(
        subset=[
            "score",
            "study_hours",
            "accuracy",
            "mock_tests",
            "consistency"
        ]
    )

except Exception as e:
    print("Error loading dataset:", e)
    data = pd.DataFrame()


# =========================================================
# FORGETTING RISK FUNCTION
# =========================================================

def calculate_forgetting_risk(
    current_score,
    study_hours,
    accuracy,
    mock_tests,
    consistency
):

    risk_points = 0
    reasons = []
    recommendations = []

    # -----------------------------------------------------
    # STUDY HOURS
    # -----------------------------------------------------

    if study_hours < 2:
        risk_points += 3
        reasons.append("Very low study time")
        recommendations.append(
            "Increase daily study time."
        )

    elif study_hours < 4:
        risk_points += 2
        reasons.append("Moderate study time")
        recommendations.append(
            "Add at least 30-60 minutes of revision."
        )

    elif study_hours < 6:
        risk_points += 1
        reasons.append("Study time can be improved")
        recommendations.append(
            "Maintain regular revision."
        )

    # -----------------------------------------------------
    # ACCURACY
    # -----------------------------------------------------

    if accuracy < 50:
        risk_points += 3
        reasons.append("Low accuracy")
        recommendations.append(
            "Revise concepts and practice more questions."
        )

    elif accuracy < 70:
        risk_points += 2
        reasons.append("Average accuracy")
        recommendations.append(
            "Practice previous mistakes regularly."
        )

    elif accuracy < 85:
        risk_points += 1

    # -----------------------------------------------------
    # MOCK TESTS
    # -----------------------------------------------------

    if mock_tests == 0:
        risk_points += 3
        reasons.append("No mock tests taken")
        recommendations.append(
            "Start taking mock tests every week."
        )

    elif mock_tests < 3:
        risk_points += 2
        reasons.append("Very few mock tests")
        recommendations.append(
            "Take at least 3 mock tests regularly."
        )

    elif mock_tests < 6:
        risk_points += 1

    # -----------------------------------------------------
    # CONSISTENCY
    # -----------------------------------------------------

    if consistency < 50:
        risk_points += 3
        reasons.append("Very low consistency")
        recommendations.append(
            "Follow a fixed daily study schedule."
        )

    elif consistency < 70:
        risk_points += 2
        reasons.append("Irregular study pattern")
        recommendations.append(
            "Avoid long gaps between study sessions."
        )

    elif consistency < 85:
        risk_points += 1

    # -----------------------------------------------------
    # CURRENT SCORE
    # -----------------------------------------------------

    if current_score < 40:
        risk_points += 2
        reasons.append("Low current performance")

    elif current_score < 60:
        risk_points += 1

    # -----------------------------------------------------
    # DETERMINE RISK LEVEL
    # -----------------------------------------------------

    if risk_points >= 9:
        risk_level = "High"

    elif risk_points >= 5:
        risk_level = "Medium"

    else:
        risk_level = "Low"

    # -----------------------------------------------------
    # REVISION FREQUENCY
    # -----------------------------------------------------

    if risk_level == "High":
        revision_frequency = "Revise every day"
        retention_message = (
            "Your preparation shows a high forgetting risk. "
            "Frequent revision is strongly recommended."
        )

    elif risk_level == "Medium":
        revision_frequency = "Revise every 2-3 days"
        retention_message = (
            "Your preparation has a moderate forgetting risk. "
            "Regular revision can improve retention."
        )

    else:
        revision_frequency = "Revise once a week"
        retention_message = (
            "Your forgetting risk is low. "
            "Continue regular revision to maintain retention."
        )

    # -----------------------------------------------------
    # SPACED REVISION PLAN
    # -----------------------------------------------------

    revision_plan = {
        "Day 1": "Learn the topic",
        "Day 2": "Quick revision",
        "Day 4": "Practice questions",
        "Day 7": "Revision test",
        "Day 14": "Full topic revision"
    }

    # -----------------------------------------------------
    # IF NO SPECIFIC REASONS
    # -----------------------------------------------------

    if not reasons:
        reasons.append(
            "Your preparation pattern is relatively stable."
        )

    if not recommendations:
        recommendations.append(
            "Continue your current preparation and revision routine."
        )

    # -----------------------------------------------------
    # EBBINGHAUS COGNITIVE RETENTION ESTIMATION
    # -----------------------------------------------------
    # Estimated current retention percentage (0-100%)
    retention_score = max(15.0, min(95.0, round(100.0 - (risk_points * 7.5), 1)))

    decay_curve = [
        {"day": "Day 1 (Initial)", "without_revision": 100, "with_spaced_review": 100},
        {"day": "Day 2 (24h)", "without_revision": 68, "with_spaced_review": 96},
        {"day": "Day 4 (72h)", "without_revision": 44, "with_spaced_review": 92},
        {"day": "Day 7 (1 Wk)", "without_revision": 28, "with_spaced_review": 88},
        {"day": "Day 14 (2 Wks)", "without_revision": 18, "with_spaced_review": 84}
    ]

    subject_vulnerabilities = [
        {"subject": "General Knowledge", "risk": "High Decay", "reason": "Fact-heavy retrieval degrades quickly without active recall cards."},
        {"subject": "Mathematics / Quantitative", "risk": "Medium Decay", "reason": "Procedural formulas require weekly problem-solving practice to prevent speed drop."},
        {"subject": "Reasoning & English", "risk": "Low Decay", "reason": "Skill-based comprehension remains stable once fundamental rules are mastered."}
    ]

    cognitive_explanation = (
        "Based on Hermann Ebbinghaus's empirical forgetting curve, human memory decay is exponential: "
        "up to 50-70% of newly learned facts are lost within 48 hours unless reactivated through spaced retrieval."
    )

    # -----------------------------------------------------
    # RETURN RESULT
    # -----------------------------------------------------

    return {
        "current_score": round(float(current_score), 2),
        "risk_points": risk_points,
        "risk_level": risk_level,
        "retention_score": retention_score,
        "revision_frequency": revision_frequency,
        "retention_message": retention_message,
        "reasons": reasons,
        "recommendations": recommendations,
        "revision_plan": revision_plan,
        "decay_curve": decay_curve,
        "subject_vulnerabilities": subject_vulnerabilities,
        "cognitive_explanation": cognitive_explanation
    }


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    result = calculate_forgetting_risk(
        current_score=55,
        study_hours=5,
        accuracy=80,
        mock_tests=3,
        consistency=85
    )

    print("\n=============================================")
    print("       ASPIRANT ANALYTICS AI")
    print("       FORGETTING-RISK PREDICTOR")
    print("=============================================")

    print("\nCurrent Score:", result["current_score"])
    print("Risk Points:", result["risk_points"])
    print("Forgetting Risk:", result["risk_level"])
    print("Revision Frequency:", result["revision_frequency"])

    print("\nRetention Analysis")
    print("---------------------------------------------")
    print(result["retention_message"])

    print("\nRisk Factors")
    print("---------------------------------------------")

    for reason in result["reasons"]:
        print("•", reason)

    print("\nRecommendations")
    print("---------------------------------------------")

    for recommendation in result["recommendations"]:
        print("•", recommendation)

    print("\nSpaced Revision Plan")
    print("---------------------------------------------")

    for day, activity in result["revision_plan"].items():
        print(day, ":", activity)

    print("\n=============================================")
    print("     FORGETTING-RISK WORKING SUCCESSFULLY")
    print("=============================================")