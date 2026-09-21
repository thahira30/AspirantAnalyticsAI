import pandas as pd
import os

from src.data_processing import predict_score


# =========================================================
# TARGET SCORE BACKTRACKER
# =========================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "aspirants.csv")


# =========================================================
# LOAD DATA
# =========================================================

try:
    data = pd.read_csv(DATA_FILE)

except Exception as e:
    print("Dataset loading error:", e)
    data = pd.DataFrame()


# =========================================================
# FIND REQUIRED PREPARATION
# =========================================================

def find_target_plan(
    target_score,
    current_score,
    current_study_hours,
    current_accuracy,
    current_mock_tests,
    current_consistency,
    days=30
):

    target_score = float(target_score)
    current_score = float(current_score)
    current_study_hours = float(current_study_hours)
    current_accuracy = float(current_accuracy)
    current_mock_tests = float(current_mock_tests)
    current_consistency = float(current_consistency)
    days = int(days)


    # -----------------------------------------------------
    # Check current prediction
    # -----------------------------------------------------

    current_prediction = predict_score(
        current_study_hours,
        current_accuracy,
        current_mock_tests,
        current_consistency
    )


    # -----------------------------------------------------
    # If current preparation already reaches target
    # -----------------------------------------------------

    if current_prediction >= target_score:

        study_hours = current_study_hours
        accuracy = current_accuracy
        mock_tests = current_mock_tests
        consistency = current_consistency

        final_prediction = current_prediction

        found = True

    else:

        # -------------------------------------------------
        # Start with current preparation
        # -------------------------------------------------

        study_hours = current_study_hours
        accuracy = current_accuracy
        mock_tests = current_mock_tests
        consistency = current_consistency

        found = False
        final_prediction = current_prediction


        # -------------------------------------------------
        # Search for better preparation plan
        # -------------------------------------------------

        start_hour = max(
            0,
            int(current_study_hours * 2)
        )

        for hours in [
            x / 2 for x in range(
                start_hour,
                41
            )
        ]:

            for acc in range(
                int(current_accuracy),
                101,
                5
            ):

                for mocks in range(
                    int(current_mock_tests),
                    11
                ):

                    for cons in range(
                        int(current_consistency),
                        101,
                        5
                    ):

                        prediction = predict_score(
                            hours,
                            acc,
                            mocks,
                            cons
                        )


                        if prediction >= target_score:

                            study_hours = hours
                            accuracy = acc
                            mock_tests = mocks
                            consistency = cons
                            final_prediction = prediction

                            found = True

                            break

                    if found:
                        break

                if found:
                    break

            if found:
                break


        # -------------------------------------------------
        # If target cannot be reached
        # -------------------------------------------------

        if not found:

            study_hours = 20
            accuracy = 100
            mock_tests = 10
            consistency = 100

            final_prediction = predict_score(
                study_hours,
                accuracy,
                mock_tests,
                consistency
            )


    # =====================================================
    # CALCULATE IMPROVEMENT
    # =====================================================

    improvement = round(
        final_prediction - current_prediction,
        2
    )


    # Improvement needed from current score
    score_gap = round(
        target_score - current_score,
        2
    )


    # =====================================================
    # DAILY IMPROVEMENT
    # =====================================================

    if days > 0:

        daily_improvement = round(
            max(0, target_score - current_score) / days,
            2
        )

    else:

        daily_improvement = 0


    # =====================================================
    # PREPARATION CHANGES
    # =====================================================

    study_change = round(
        study_hours - current_study_hours,
        2
    )

    accuracy_change = round(
        accuracy - current_accuracy,
        2
    )

    mock_change = round(
        mock_tests - current_mock_tests,
        2
    )

    consistency_change = round(
        consistency - current_consistency,
        2
    )


    # =====================================================
    # GENERATE RECOMMENDATIONS
    # =====================================================

    recommendations = []


    if study_change > 0:

        recommendations.append(
            f"Increase study time by {study_change} hours per day."
        )


    if accuracy_change > 0:

        recommendations.append(
            f"Improve accuracy by about {accuracy_change}%."
        )


    if mock_change > 0:

        recommendations.append(
            f"Add approximately {mock_change} more mock tests per week."
        )


    if consistency_change > 0:

        recommendations.append(
            f"Improve study consistency by about {consistency_change}%."
        )


    if not recommendations:

        if found:

            recommendations.append(
                "Your current preparation is already sufficient to reach the target."
            )

        else:

            recommendations.append(
                "Follow the strongest possible preparation plan and focus on consistency."
            )


    # =====================================================
    # AI MESSAGE
    # =====================================================

    if found:

        message = (
            f"To reach your target of {target_score}, "
            f"aim for around {study_hours} study hours per day, "
            f"{accuracy}% accuracy, "
            f"{mock_tests} mock tests per week, "
            f"and {consistency}% consistency."
        )

    else:

        message = (
            "Your target is difficult to reach with the current model limits. "
            "Follow the best possible preparation plan and maximize accuracy, "
            "mock-test practice, study time and consistency."
        )


    # =====================================================
    # FEASIBILITY ASSESSMENT
    # =====================================================
    required_gap = max(0.0, target_score - current_score)
    daily_rate = (required_gap / days) if days > 0 else 0.0

    if daily_rate <= 0.4:
        feasibility_status = "Highly Achievable"
        feasibility_badge = "success"
        feasibility_note = "Target allows a steady, manageable learning pace with regular daily revision."
    elif daily_rate <= 0.8:
        feasibility_status = "Moderately Demanding"
        feasibility_badge = "info"
        feasibility_note = "Achievable with disciplined daily sessions and strict adherence to weekly mock tests."
    elif daily_rate <= 1.2:
        feasibility_status = "Intensive Sprint"
        feasibility_badge = "warning"
        feasibility_note = "Demanding timeline. Requires full commitment, dedicated error analysis, and minimal distractions."
    else:
        feasibility_status = "Highly Ambitious / High Risk"
        feasibility_badge = "danger"
        feasibility_note = f"Requires gaining {daily_rate:.2f} score points per day. Consider extending your preparation window or aiming for an interim milestone first to ensure deep retention."

    # =====================================================
    # STRUCTURED WEEKLY MILESTONES
    # =====================================================
    milestones = [
        {
            "phase": "Milestone 1 (Week 1)",
            "target_score": round(current_score + (required_gap * 0.25), 1),
            "focus": "Establish daily study routine & finish fundamental concept clarity."
        },
        {
            "phase": "Milestone 2 (Week 2)",
            "target_score": round(current_score + (required_gap * 0.50), 1),
            "focus": "Elevate question accuracy above 75% and maintain a comprehensive mistake log."
        },
        {
            "phase": "Milestone 3 (Week 3)",
            "target_score": round(current_score + (required_gap * 0.75), 1),
            "focus": "Increase mock test frequency and practice section-wise time budgeting."
        },
        {
            "phase": "Milestone 4 (Final Goal)",
            "target_score": round(target_score, 1),
            "focus": "Full-length exam simulations under strict timing with spaced revision."
        }
    ]

    # =====================================================
    # RETURN RESULT
    # =====================================================

    return {
        "target_score": round(target_score, 2),
        "current_score": round(current_score, 2),
        "current_prediction": round(current_prediction, 2),
        "predicted_score": round(final_prediction, 2),
        "improvement": improvement,
        "required_improvement": improvement,
        "score_gap": score_gap,
        "daily_improvement": daily_improvement,
        "daily_target": daily_improvement,
        "required_study_hours": round(study_hours, 2),
        "recommended_study_hours": round(study_hours, 2),
        "required_accuracy": round(accuracy, 2),
        "recommended_accuracy": round(accuracy, 2),
        "required_mock_tests": round(mock_tests, 2),
        "recommended_mock_tests": round(mock_tests, 2),
        "required_consistency": round(consistency, 2),
        "recommended_consistency": round(consistency, 2),
        "study_change": study_change,
        "accuracy_change": accuracy_change,
        "mock_change": mock_change,
        "consistency_change": consistency_change,
        "recommendations": recommendations,
        "recommendation": recommendations[0] if recommendations else "Maintain steady preparation.",
        "message": message,
        "ai_message": message,
        "days": days,
        "target_reached": found,
        "feasibility_status": feasibility_status,
        "feasibility_badge": feasibility_badge,
        "feasibility_note": feasibility_note,
        "milestones": milestones
    }


# =========================================================
# TEST TARGET SCORE BACKTRACKER
# =========================================================

if __name__ == "__main__":

    print()
    print("=" * 55)
    print("          TARGET SCORE BACKTRACKER")
    print("=" * 55)


    result = find_target_plan(

        target_score=85,

        current_score=55,

        current_study_hours=5,

        current_accuracy=80,

        current_mock_tests=3,

        current_consistency=85,

        days=30

    )


    print()

    print(
        "Current Score:",
        result["current_score"]
    )

    print(
        "Target Score:",
        result["target_score"]
    )

    print(
        "Current Prediction:",
        result["current_prediction"]
    )

    print(
        "Predicted Score:",
        result["predicted_score"]
    )

    print(
        "Expected Improvement:",
        result["improvement"]
    )

    print(
        "Daily Improvement:",
        result["daily_improvement"]
    )

    print()

    print("Recommended Preparation")
    print("-" * 55)

    print(
        "Study Hours:",
        result["required_study_hours"]
    )

    print(
        "Accuracy:",
        result["required_accuracy"],
        "%"
    )

    print(
        "Mock Tests:",
        result["required_mock_tests"],
        "per week"
    )

    print(
        "Consistency:",
        result["required_consistency"],
        "%"
    )

    print()

    print("AI Recommendation")
    print("-" * 55)

    print(
        result["message"]
    )

    print()

    for recommendation in result["recommendations"]:

        print(
            "-",
            recommendation
        )

    print()

    if result["target_reached"]:

        print(
            "Target Status: TARGET REACHED"
        )

    else:

        print(
            "Target Status: BEST POSSIBLE PLAN"
        )

    print()

    print("=" * 55)
    print("       TARGET SCORE BACKTRACKER WORKING")
    print("=" * 55)