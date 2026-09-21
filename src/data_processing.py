import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error


# =========================================================
# LOAD ASPIRANT DATA
# =========================================================

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE_DIR, "data", "aspirants.csv")

data = pd.read_csv(DATA_FILE)


# =========================================================
# FEATURES USED BY THE ML MODEL
# =========================================================

features = [
    "study_hours",
    "accuracy",
    "mock_tests",
    "consistency"
]

target = "score"


# =========================================================
# CLEAN DATA
# =========================================================

# Convert required columns to numbers
for column in features + [target]:
    data[column] = pd.to_numeric(
        data[column],
        errors="coerce"
    )

# Remove rows with missing values
data = data.dropna(
    subset=features + [target]
)


# =========================================================
# INPUT AND OUTPUT
# =========================================================

X = data[features]
y = data[target]


# =========================================================
# SPLIT DATA
# =========================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)


# =========================================================
# CREATE MACHINE LEARNING MODEL
# =========================================================

model = LinearRegression()

model.fit(
    X_train,
    y_train
)


# =========================================================
# MODEL EVALUATION
# =========================================================

test_predictions = model.predict(X_test)

r2 = r2_score(
    y_test,
    test_predictions
)

mae = mean_absolute_error(
    y_test,
    test_predictions
)


# =========================================================
# PREDICT SCORE FUNCTION
# =========================================================

def predict_score(
    study_hours,
    accuracy,
    mock_tests,
    consistency
):

    input_data = pd.DataFrame(
        [[
            study_hours,
            accuracy,
            mock_tests,
            consistency
        ]],
        columns=features
    )

    prediction = model.predict(
        input_data
    )[0]

    # Keep score between 0 and 100
    prediction = max(
        0,
        min(100, prediction)
    )

    return round(
        prediction,
        2
    )


# =========================================================
# GET MODEL INFORMATION
# =========================================================

def get_model_info():

    return {
        "total_aspirants": len(data),
        "training_records": len(X_train),
        "testing_records": len(X_test),
        "r2_score": round(r2, 3),
        "mae": round(mae, 2)
    }


# =========================================================
# GET FEATURE IMPACT
# =========================================================

def get_feature_impact():

    impact = {}

    for feature, coefficient in zip(
        features,
        model.coef_
    ):
        impact[feature] = round(
            float(coefficient),
            3
        )

    return impact


# =========================================================
# TEST MODEL
# =========================================================

if __name__ == "__main__":

    print()
    print("=" * 45)
    print("       ASPIRANT ANALYTICS AI")
    print("=" * 45)

    print()
    print("Dataset Information")
    print("-" * 45)

    print(
        "Total Aspirants:",
        len(data)
    )

    print(
        "Training Records:",
        len(X_train)
    )

    print(
        "Testing Records:",
        len(X_test)
    )

    print()
    print("Model Performance")
    print("-" * 45)

    print(
        "R² Score:",
        round(r2, 3)
    )

    print(
        "Mean Absolute Error:",
        round(mae, 2)
    )

    print()
    print("Feature Impact")
    print("-" * 45)

    for feature, coefficient in zip(
        features,
        model.coef_
    ):
        print(
            feature,
            ":",
            round(float(coefficient), 3)
        )

    print()
    print("Sample Prediction")
    print("-" * 45)

    result = predict_score(
        study_hours=5,
        accuracy=80,
        mock_tests=3,
        consistency=85
    )

    print(
        "Predicted Score:",
        result
    )

    print()
    print("=" * 45)
    print("       ML MODEL WORKING SUCCESSFULLY")
    print("=" * 45)