import pandas as pd
import os


# =========================================================
# EXAM STRATEGY LAB
# =========================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "aspirants.csv")


# =========================================================
# LOAD DATASET
# =========================================================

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
# STRATEGY LAB FUNCTION
# =========================================================

def create_exam_strategy(
    current_score,
    study_hours,
    accuracy,
    mock_tests,
    consistency
):

    current_score = float(current_score)
    study_hours = float(study_hours)
    accuracy = float(accuracy)
    mock_tests = float(mock_tests)
    consistency = float(consistency)


    # =====================================================
    # PERFORMANCE LEVEL
    # =====================================================

    if current_score >= 85:

        performance_level = "Excellent"

    elif current_score >= 70:

        performance_level = "Strong"

    elif current_score >= 50:

        performance_level = "Average"

    else:

        performance_level = "Needs Improvement"


    # =====================================================
    # STRATEGIES
    # =====================================================

    strategies = []


    # -----------------------------------------------------
    # Study Hours
    # -----------------------------------------------------

    if study_hours < 3:

        strategies.append(
            "Increase daily study time to at least 3-4 hours."
        )

    elif study_hours < 6:

        strategies.append(
            "Increase focused study time gradually to 6 hours."
        )

    else:

        strategies.append(
            "Maintain your current study hours."
        )


    # -----------------------------------------------------
    # Accuracy
    # -----------------------------------------------------

    if accuracy < 60:

        strategies.append(
            "Focus strongly on concepts and reduce careless mistakes."
        )

    elif accuracy < 80:

        strategies.append(
            "Practice more questions to improve accuracy above 80%."
        )

    else:

        strategies.append(
            "Maintain your high accuracy through regular revision."
        )


    # -----------------------------------------------------
    # Mock Tests
    # -----------------------------------------------------

    if mock_tests < 3:

        strategies.append(
            "Take at least 3 mock tests every week."
        )

    elif mock_tests < 6:

        strategies.append(
            "Increase mock tests and carefully analyze mistakes."
        )

    else:

        strategies.append(
            "Continue regular mock tests and focus on weak areas."
        )


    # -----------------------------------------------------
    # Consistency
    # -----------------------------------------------------

    if consistency < 60:

        strategies.append(
            "Create a fixed daily study schedule."
        )

    elif consistency < 80:

        strategies.append(
            "Improve consistency by avoiding long study gaps."
        )

    else:

        strategies.append(
            "Maintain your excellent study consistency."
        )


    # =====================================================
    # FIND STRONGEST AND WEAKEST FACTOR
    # =====================================================

    factors = {

        "Study Hours": study_hours,

        "Accuracy": accuracy,

        "Mock Tests": mock_tests,

        "Consistency": consistency

    }


    weakest_factor = min(
        factors,
        key=factors.get
    )


    strongest_factor = max(
        factors,
        key=factors.get
    )


    # =====================================================
    # PRIORITY
    # =====================================================

    if weakest_factor == "Study Hours":

        priority = "Increase Study Time"

    elif weakest_factor == "Accuracy":

        priority = "Improve Accuracy"

    elif weakest_factor == "Mock Tests":

        priority = "Take More Mock Tests"

    else:

        priority = "Improve Consistency"


    # =====================================================
    # DAILY PLAN
    # =====================================================

    if study_hours < 3:

        daily_plan = [

            "1 hour - Concept Learning",

            "1 hour - Practice Questions",

            "30 minutes - Revision"

        ]

    elif study_hours < 6:

        daily_plan = [

            "2 hours - Concept Learning",

            "2 hours - Practice Questions",

            "1 hour - Revision",

            "30 minutes - Error Analysis"

        ]

    else:

        daily_plan = [

            "2 hours - Concept Learning",

            "3 hours - Practice Questions",

            "1 hour - Mock Test",

            "1 hour - Revision",

            "30 minutes - Error Analysis"

        ]


    # =====================================================
    # WEEKLY PLAN
    # =====================================================

    weekly_plan = {

        "Monday":
            "Concept Learning + Practice",

        "Tuesday":
            "Concept Learning + Practice",

        "Wednesday":
            "Mock Test + Error Analysis",

        "Thursday":
            "Weak Topic Improvement",

        "Friday":
            "Practice Questions + Revision",

        "Saturday":
            "Full Mock Test",

        "Sunday":
            "Revision + Performance Analysis"

    }


    # =====================================================
    # PRACTICE SCORE
    # =====================================================

    practice_score = (

        (min(study_hours, 10) / 10) * 40

        +

        (min(mock_tests, 10) / 10) * 30

        +

        (accuracy / 100) * 30

    )


    practice_score = round(
        min(100, practice_score),
        2
    )


    # =====================================================
    # PERFORMANCE SCORE
    # =====================================================

    performance_score = round(
        (
            current_score * 0.6
            +
            accuracy * 0.4
        ),
        2
    )


    # =====================================================
    # TIME-INDEPENDENT OVERALL STRATEGY SCORE
    # =====================================================

    overall_score = round(

        (
            performance_score * 0.4

            +

            practice_score * 0.4

            +

            consistency * 0.2
        ),

        2

    )


    overall_score = min(
        100,
        max(0, overall_score)
    )


    # =====================================================
    # STRATEGY TITLE
    # =====================================================

    if current_score < 50:

        strategy_title = "📚 Foundation Builder"

        description = (
            "Your priority should be strengthening fundamental "
            "concepts before increasing exam speed."
        )


    elif accuracy < 75:

        strategy_title = "🧪 Accuracy Booster"

        description = (
            "Your score has a good foundation, but improving "
            "accuracy can produce a major improvement."
        )


    elif weakest_factor == "Study Hours":

        strategy_title = "📚 Focused Study Strategy"

        description = (
            "Increasing focused study time will help you "
            "strengthen your overall preparation."
        )


    elif weakest_factor == "Mock Tests":

        strategy_title = "📝 Mock Test Strategy"

        description = (
            "More mock tests and detailed mistake analysis "
            "will help improve your exam readiness."
        )


    elif weakest_factor == "Consistency":

        strategy_title = "🔄 Consistency Strategy"

        description = (
            "A regular study routine will help you convert "
            "your preparation into better performance."
        )


    elif current_score >= 70 and accuracy >= 75:

        strategy_title = "🚀 High Performance Strategy"

        description = (
            "You have strong preparation. Focus on consistency, "
            "advanced practice and full-length mock tests."
        )


    else:

        strategy_title = "📈 Balanced Improvement Strategy"

        description = (
            "Your preparation is progressing. A balanced combination "
            "of revision, practice and mock tests will help you improve."
        )


    # =====================================================
    # RETURN RESULT
    # =====================================================

    return {

        # Basic information

        "current_score":
            round(current_score, 2),

        "performance_level":
            performance_level,


        # Strategy

        "strategy":
            strategy_title,

        "strategy_name":
            strategy_title,

        "description":
            description,

        "strategy_description":
            description,


        # Factors

        "strongest_factor":
            strongest_factor,

        "weakest_factor":
            weakest_factor,

        "priority":
            priority,

        "main_priority":
            priority,


        # Preparation

        "study_hours":
            round(study_hours, 2),

        "accuracy":
            round(accuracy, 2),

        "mock_tests":
            int(mock_tests),

        "consistency":
            round(consistency, 2),


        # Scores

        "performance_score":
            performance_score,

        "practice_score":
            practice_score,

        "overall_score":
            overall_score,


        # Recommendations

        "strategies":
            strategies,

        "recommendations":
            strategies,


        # Tactics & Exam Execution Strategy
        "attempt_strategy": [
            "Pass 1 (0-30% exam time): Scan entire paper and solve only guaranteed 100% confidence direct questions. Skip anything calculation-heavy.",
            "Pass 2 (30-80% exam time): Tackle moderate questions requiring standard derivation. Mark doubtful ones for review.",
            "Pass 3 (80-100% exam time): Final review, check calculation errors, and strictly avoid blind negative-penalty guesses."
        ],

        "time_management_advice": (
            "Aim for 50-65 seconds per question on Section A, reserving at least 15 minutes at the end of the test for verification."
            if accuracy < 75
            else "Your accuracy is strong. Focus on pacing: do not spend more than 90 seconds on any single problem before marking and moving forward."
        ),

        "mistake_audit_protocol": [
            "Log every mock error into 3 buckets: (A) Conceptual Gap, (B) Calculation Mistake, (C) Misread Question.",
            "Review error log 24 hours after each mock test before starting new chapters."
        ],

        # Plans
        "daily_plan":
            daily_plan,

        "weekly_plan":
            weekly_plan

    }


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    result = create_exam_strategy(

        current_score=55,

        study_hours=5,

        accuracy=80,

        mock_tests=3,

        consistency=85

    )


    print("\n=============================================")

    print(
        "        ASPIRANT ANALYTICS AI"
    )

    print(
        "           EXAM STRATEGY LAB"
    )

    print(
        "============================================="
    )


    print(
        "\nCurrent Score:",
        result["current_score"]
    )

    print(
        "Performance Level:",
        result["performance_level"]
    )

    print(
        "Strategy:",
        result["strategy"]
    )

    print(
        "\nStrongest Factor:",
        result["strongest_factor"]
    )

    print(
        "Weakest Factor:",
        result["weakest_factor"]
    )

    print(
        "Priority:",
        result["priority"]
    )


    print(
        "\nPerformance Score:",
        result["performance_score"]
    )

    print(
        "Practice Score:",
        result["practice_score"]
    )

    print(
        "Overall Strategy Score:",
        result["overall_score"]
    )


    print(
        "\nRecommended Strategies"
    )

    print(
        "---------------------------------------------"
    )


    for strategy in result["strategies"]:

        print(
            "•",
            strategy
        )


    print(
        "\nDaily Study Plan"
    )

    print(
        "---------------------------------------------"
    )


    for plan in result["daily_plan"]:

        print(
            "•",
            plan
        )


    print(
        "\nWeekly Strategy"
    )

    print(
        "---------------------------------------------"
    )


    for day, plan in result["weekly_plan"].items():

        print(
            day,
            ":",
            plan
        )


    print(
        "\n============================================="
    )

    print(
        "       STRATEGY LAB WORKING SUCCESSFULLY"
    )

    print(
        "============================================="
    )