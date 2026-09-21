import pandas as pd
import os


# =========================================================
# DIGITAL TWIN - ASPIRANT ANALYTICS AI
# =========================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "aspirants.csv")


# =========================================================
# LOAD DATASET
# =========================================================

try:

    data = pd.read_csv(DATA_FILE)

    # Convert required columns to numbers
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

    print("Digital Twin dataset error:", e)

    data = pd.DataFrame()


# =========================================================
# CREATE DIGITAL TWIN
# =========================================================

def create_digital_twin(
    current_score,
    study_hours,
    accuracy,
    mock_tests,
    consistency
):

    # -----------------------------------------------------
    # Calculate performance level
    # -----------------------------------------------------

    if current_score >= 85:

        performance_level = "Excellent"

    elif current_score >= 70:

        performance_level = "Strong"

    elif current_score >= 50:

        performance_level = "Average"

    else:

        performance_level = "Needs Improvement"


    # -----------------------------------------------------
    # Study habit analysis
    # -----------------------------------------------------

    if study_hours >= 8:

        study_status = "Very High"

    elif study_hours >= 5:

        study_status = "Good"

    elif study_hours >= 3:

        study_status = "Moderate"

    else:

        study_status = "Low"


    # -----------------------------------------------------
    # Accuracy analysis
    # -----------------------------------------------------

    if accuracy >= 90:

        accuracy_status = "Excellent"

    elif accuracy >= 75:

        accuracy_status = "Good"

    elif accuracy >= 60:

        accuracy_status = "Moderate"

    else:

        accuracy_status = "Low"


    # -----------------------------------------------------
    # Mock test analysis
    # -----------------------------------------------------

    if mock_tests >= 5:

        mock_status = "Excellent"

    elif mock_tests >= 3:

        mock_status = "Good"

    elif mock_tests >= 1:

        mock_status = "Moderate"

    else:

        mock_status = "Very Low"


    # -----------------------------------------------------
    # Consistency analysis
    # -----------------------------------------------------

    if consistency >= 90:

        consistency_status = "Excellent"

    elif consistency >= 75:

        consistency_status = "Good"

    elif consistency >= 60:

        consistency_status = "Moderate"

    else:

        consistency_status = "Low"


    # -----------------------------------------------------
    # Find strongest factor
    # -----------------------------------------------------

    factors = {

        "Study Hours": study_hours,

        "Accuracy": accuracy,

        "Mock Tests": mock_tests,

        "Consistency": consistency

    }


    strongest_factor = max(
        factors,
        key=factors.get
    )


    # -----------------------------------------------------
    # Find weakest factor
    # -----------------------------------------------------

    weakest_factor = min(
        factors,
        key=factors.get
    )


    # -----------------------------------------------------
    # Generate AI recommendations
    # -----------------------------------------------------

    recommendations = []


    if study_hours < 5:

        recommendations.append(
            "Increase daily study time to at least 5 hours."
        )


    if accuracy < 75:

        recommendations.append(
            "Practice more questions to improve accuracy."
        )


    if mock_tests < 3:

        recommendations.append(
            "Attempt at least 3 mock tests every week."
        )


    if consistency < 75:

        recommendations.append(
            "Maintain a regular study schedule."
        )


    if not recommendations:

        recommendations.append(
            "Your preparation is well balanced. Continue your current strategy."
        )


    # -----------------------------------------------------
    # Calculate peer comparison
    # -----------------------------------------------------

    peer_average = 0

    if not data.empty:

        peer_average = round(
            data["score"].mean(),
            2
        )


    difference_from_average = round(
        current_score - peer_average,
        2
    )

    # -----------------------------------------------------
    # Behavioral Archetype
    # -----------------------------------------------------
    if study_hours >= 7 and accuracy >= 80:
        archetype = "High-Performance Contender"
    elif consistency >= 85 and study_hours >= 5:
        archetype = "Disciplined Grinder"
    elif accuracy >= 85 and mock_tests < 3:
        archetype = "Accuracy Specialist (Needs Mock Pace)"
    elif mock_tests >= 5:
        archetype = "Exam Veteran (High Simulation Volume)"
    elif study_hours < 4 and accuracy < 65:
        archetype = "Foundation Seeker"
    else:
        archetype = "Balanced Competitor"

    # -----------------------------------------------------
    # Peer Percentile Calculation
    # -----------------------------------------------------
    peer_percentile = 50.0
    if not data.empty and "score" in data.columns:
        valid_scores = data["score"].dropna()
        if len(valid_scores) > 0:
            peer_percentile = round(float((valid_scores <= current_score).mean() * 100), 1)

    # -----------------------------------------------------
    # 5-Axis Radar Metrics (Normalized 0-100)
    # -----------------------------------------------------
    radar_scores = {
        "Study Volume": min(100.0, round((study_hours / 10.0) * 100.0, 1)),
        "Accuracy": min(100.0, round(accuracy, 1)),
        "Mock Frequency": min(100.0, round((mock_tests / 6.0) * 100.0, 1)),
        "Consistency": min(100.0, round(consistency, 1)),
        "Score Level": min(100.0, round(current_score, 1))
    }

    peer_radar_averages = {
        "Study Volume": 52.8,
        "Accuracy": 74.5,
        "Mock Frequency": 46.2,
        "Consistency": 75.1,
        "Score Level": 65.4
    }

    # -----------------------------------------------------
    # Overall Readiness Score (0-100%)
    # -----------------------------------------------------
    readiness_score = round(
        (radar_scores["Score Level"] * 0.40) +
        (radar_scores["Accuracy"] * 0.25) +
        (radar_scores["Consistency"] * 0.20) +
        (radar_scores["Mock Frequency"] * 0.15),
        1
    )

    # -----------------------------------------------------
    # Digital Twin result
    # -----------------------------------------------------
    digital_twin = {
        "current_score": round(current_score, 2),
        "study_hours": round(study_hours, 2),
        "accuracy": round(accuracy, 2),
        "mock_tests": round(mock_tests, 2),
        "consistency": round(consistency, 2),
        "performance_level": performance_level,
        "archetype": archetype,
        "readiness_score": readiness_score,
        "peer_percentile": peer_percentile,
        "radar_scores": radar_scores,
        "peer_radar_averages": peer_radar_averages,
        "study_status": study_status,
        "accuracy_status": accuracy_status,
        "mock_status": mock_status,
        "consistency_status": consistency_status,
        "strongest_factor": strongest_factor,
        "weakest_factor": weakest_factor,
        "peer_average": peer_average,
        "difference_from_average": difference_from_average,
        "recommendations": recommendations
    }

    return digital_twin


# =========================================================
# TEST DIGITAL TWIN
# =========================================================

if __name__ == "__main__":

    print()
    print("=" * 50)
    print("        ASPIRANT DIGITAL TWIN")
    print("=" * 50)

    result = create_digital_twin(

        current_score=55,

        study_hours=5,

        accuracy=80,

        mock_tests=3,

        consistency=85

    )


    print()

    print("Current Score:",
          result["current_score"])

    print("Performance Level:",
          result["performance_level"])

    print("Study Status:",
          result["study_status"])

    print("Accuracy Status:",
          result["accuracy_status"])

    print("Mock Test Status:",
          result["mock_status"])

    print("Consistency Status:",
          result["consistency_status"])

    print()

    print("Strongest Factor:",
          result["strongest_factor"])

    print("Weakest Factor:",
          result["weakest_factor"])

    print()

    print("Peer Average:",
          result["peer_average"])

    print("Difference From Average:",
          result["difference_from_average"])

    print()

    print("AI Recommendations:")

    for recommendation in result["recommendations"]:

        print("-", recommendation)

    print()

    print("=" * 50)
    print("       DIGITAL TWIN WORKING")
    print("=" * 50)