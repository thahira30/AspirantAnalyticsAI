import pandas as pd
import os


# =========================================================
# AI STUDY PRESCRIPTION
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
# AI STUDY PRESCRIPTION FUNCTION
# =========================================================

def generate_study_prescription(
    current_score,
    study_hours,
    accuracy,
    mock_tests,
    consistency
):

    priorities = []
    recommendations = []

    # -----------------------------------------------------
    # ANALYZE STUDY HOURS
    # -----------------------------------------------------

    if study_hours < 3:

        priorities.append("Study Time")

        recommendations.append(
            "Increase focused study time to at least 3-4 hours daily."
        )

        recommended_hours = 4

    elif study_hours < 6:

        priorities.append("Study Time")

        recommendations.append(
            "Gradually increase focused study time to around 6 hours daily."
        )

        recommended_hours = 6

    else:

        recommendations.append(
            "Maintain your current study duration."
        )

        recommended_hours = round(study_hours, 1)

    # -----------------------------------------------------
    # ANALYZE ACCURACY
    # -----------------------------------------------------

    if accuracy < 60:

        priorities.append("Accuracy")

        recommendations.append(
            "Focus on understanding concepts before solving more questions."
        )

    elif accuracy < 80:

        priorities.append("Accuracy")

        recommendations.append(
            "Practice more questions and analyze every incorrect answer."
        )

    else:

        recommendations.append(
            "Maintain your high accuracy with regular practice."
        )

    # -----------------------------------------------------
    # ANALYZE MOCK TESTS
    # -----------------------------------------------------

    if mock_tests < 3:

        priorities.append("Mock Tests")

        recommendations.append(
            "Take at least 3 mock tests every week."
        )

        recommended_mocks = 3

    elif mock_tests < 6:

        priorities.append("Mock Tests")

        recommendations.append(
            "Increase mock-test practice and analyze your mistakes."
        )

        recommended_mocks = 5

    else:

        recommendations.append(
            "Continue regular mock tests."
        )

        recommended_mocks = mock_tests

    # -----------------------------------------------------
    # ANALYZE CONSISTENCY
    # -----------------------------------------------------

    if consistency < 60:

        priorities.append("Consistency")

        recommendations.append(
            "Follow a fixed daily study timetable and avoid long gaps."
        )

    elif consistency < 80:

        priorities.append("Consistency")

        recommendations.append(
            "Improve consistency by studying at the same time each day."
        )

    else:

        recommendations.append(
            "Continue your strong study consistency."
        )

    # -----------------------------------------------------
    # SCORE ANALYSIS
    # -----------------------------------------------------

    if current_score < 40:

        performance = "Needs Major Improvement"

        main_goal = "Build strong fundamentals"

    elif current_score < 60:

        performance = "Needs Improvement"

        main_goal = "Strengthen weak areas"

    elif current_score < 75:

        performance = "Average"

        main_goal = "Improve accuracy and exam performance"

    elif current_score < 90:

        performance = "Strong"

        main_goal = "Convert strong preparation into high scores"

    else:

        performance = "Excellent"

        main_goal = "Maintain performance and maximize score"

    # -----------------------------------------------------
    # REMOVE DUPLICATE PRIORITIES
    # -----------------------------------------------------

    priorities = list(dict.fromkeys(priorities))

    if not priorities:

        priorities.append("Maintain Current Preparation")

    # -----------------------------------------------------
    # DAILY STUDY PLAN
    # -----------------------------------------------------

    if recommended_hours <= 4:

        daily_plan = {
            "Concept Learning": "1.5 hours",
            "Practice Questions": "1.5 hours",
            "Revision": "1 hour"
        }

    elif recommended_hours <= 6:

        daily_plan = {
            "Concept Learning": "2 hours",
            "Practice Questions": "2 hours",
            "Revision": "1 hour",
            "Error Analysis": "1 hour"
        }

    else:

        daily_plan = {
            "Concept Learning": "2 hours",
            "Practice Questions": "3 hours",
            "Mock Test": "1 hour",
            "Revision": "1 hour",
            "Error Analysis": "1 hour"
        }

    # -----------------------------------------------------
    # WEEKLY PLAN
    # -----------------------------------------------------

    weekly_plan = {
        "Monday": "Concept Learning + Practice",
        "Tuesday": "Practice Questions + Revision",
        "Wednesday": "Mock Test + Error Analysis",
        "Thursday": "Weak Area Improvement",
        "Friday": "Concept Revision + Practice",
        "Saturday": "Full Mock Test + Analysis",
        "Sunday": "Complete Revision + Performance Review"
    }

    # -----------------------------------------------------
    # AI MESSAGE
    # -----------------------------------------------------

    if len(priorities) >= 3:

        ai_message = (
            "Your preparation needs improvement in multiple areas. "
            "Follow the personalized plan consistently and review "
            "your performance every week."
        )

    elif len(priorities) == 2:

        ai_message = (
            "Your preparation is progressing, but two important areas "
            "need attention. Focus on these areas first."
        )

    else:

        ai_message = (
            "Your preparation is relatively stable. "
            "Continue your current routine and focus on regular revision."
        )

    # -----------------------------------------------------
    # CLOCK-BASED TIME-BLOCK SCHEDULE
    # -----------------------------------------------------
    clock_schedule = [
        {"slot": "07:00 - 09:00", "focus": "Deep Concept Learning", "activity": "High-alert morning window: tackle unfamiliar concepts and complex formulas."},
        {"slot": "14:00 - 15:30", "focus": "Active Problem Solving", "activity": "Timed question sets: solve 40-50 practice questions under mild time pressure."},
        {"slot": "17:30 - 18:30", "focus": "Mock Test / Speed Drilling", "activity": "Sectional mini-mock or test analysis."},
        {"slot": "20:30 - 21:30", "focus": "Spaced Recall & Mistake Log", "activity": "Review flashcards, formula notebook, and today's incorrect problems."}
    ]

    recovery_advice = [
        "Use 50/10 Pomodoro intervals: 50 minutes of undivided focus followed by 10 minutes of complete cognitive rest.",
        "Prioritize 7.5 to 8 hours of sleep: memory consolidation happens primarily during slow-wave and REM sleep.",
        "Include a 1-hour weekly buffer session on Sunday to catch up on any unfinished topics without guilt."
    ]

    # -----------------------------------------------------
    # RETURN RESULT
    # -----------------------------------------------------

    return {
        "current_score": round(float(current_score), 2),
        "performance": performance,
        "main_goal": main_goal,

        "recommended_hours": recommended_hours,
        "recommended_mock_tests": recommended_mocks,

        "priorities": priorities,
        "recommendations": recommendations,

        "daily_plan": daily_plan,
        "weekly_plan": weekly_plan,
        "clock_schedule": clock_schedule,
        "recovery_advice": recovery_advice,

        "ai_message": ai_message
    }


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    result = generate_study_prescription(
        current_score=55,
        study_hours=5,
        accuracy=80,
        mock_tests=3,
        consistency=85
    )

    print("\n=============================================")
    print("       ASPIRANT ANALYTICS AI")
    print("        AI STUDY PRESCRIPTION")
    print("=============================================")

    print("\nCurrent Score:", result["current_score"])
    print("Performance:", result["performance"])
    print("Main Goal:", result["main_goal"])

    print("\nRecommended Study Hours:",
          result["recommended_hours"])

    print("Recommended Mock Tests:",
          result["recommended_mock_tests"])

    print("\nPriority Areas")
    print("---------------------------------------------")

    for priority in result["priorities"]:
        print("•", priority)

    print("\nAI Recommendations")
    print("---------------------------------------------")

    for recommendation in result["recommendations"]:
        print("•", recommendation)

    print("\nDaily Study Plan")
    print("---------------------------------------------")

    for activity, duration in result["daily_plan"].items():
        print(activity, ":", duration)

    print("\nWeekly Study Plan")
    print("---------------------------------------------")

    for day, activity in result["weekly_plan"].items():
        print(day, ":", activity)

    print("\nAI Study Message")
    print("---------------------------------------------")
    print(result["ai_message"])

    print("\n=============================================")
    print("    AI STUDY PRESCRIPTION WORKING SUCCESSFULLY")
    print("=============================================")