from flask import Flask, render_template, request, jsonify, session, redirect
import pandas as pd
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

from src.data_processing import (
    predict_score,
    get_model_info,
    get_feature_impact
)

from src.digital_twin import create_digital_twin
from src.target_backtracker import find_target_plan
from src.strategy_lab import create_exam_strategy
from src.forgetting_risk import calculate_forgetting_risk
from src.study_prescription import generate_study_prescription


# =========================================================
# FLASK APP
# =========================================================

app = Flask(__name__)

app.secret_key = "aspirant-analytics-ai-secret-key"


# =========================================================
# DATABASE
# =========================================================

DATABASE_FILE = os.path.join(
    "database",
    "aspirant.db"
)


def get_db_connection():

    os.makedirs("database", exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)

    connection.row_factory = sqlite3.Row

    return connection


def init_db():

    connection = get_db_connection()
    cursor = connection.cursor()

    # Users Table (Preserved existing schema)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Aspirant Profiles Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS aspirant_profiles (
            user_id INTEGER PRIMARY KEY,
            target_exam TEXT DEFAULT 'General Competitive',
            current_score REAL DEFAULT 65.0,
            target_score REAL DEFAULT 85.0,
            study_hours REAL DEFAULT 5.0,
            accuracy REAL DEFAULT 75.0,
            mock_tests REAL DEFAULT 3.0,
            consistency REAL DEFAULT 80.0,
            days_remaining INTEGER DEFAULT 30,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Preparation Logs Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS preparation_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            predicted_score REAL,
            study_hours REAL,
            accuracy REAL,
            mock_tests REAL,
            consistency REAL,
            source TEXT DEFAULT 'Manual Log',
            logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # User Gamification & Streaks Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_gamification (
            user_id INTEGER PRIMARY KEY,
            streak_days INTEGER DEFAULT 1,
            last_active_date TEXT,
            points INTEGER DEFAULT 50,
            badges TEXT DEFAULT '["Pioneer Aspirant"]',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    connection.commit()
    connection.close()


init_db()


def get_or_create_user_profile(user_id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM aspirant_profiles WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if not row:
        cursor.execute("""
            INSERT OR IGNORE INTO aspirant_profiles (user_id, target_exam, current_score, target_score, study_hours, accuracy, mock_tests, consistency, days_remaining)
            VALUES (?, 'General Competitive', 65.0, 85.0, 5.0, 75.0, 3.0, 80.0, 30)
        """, (user_id,))
        connection.commit()
        cursor.execute("SELECT * FROM aspirant_profiles WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
    connection.close()
    return dict(row) if row else {}


def update_gamification(user_id):
    import json
    from datetime import date, timedelta
    today_str = date.today().isoformat()
    yesterday_str = (date.today() - timedelta(days=1)).isoformat()

    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM user_gamification WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()

    if not row:
        cursor.execute("""
            INSERT INTO user_gamification (user_id, streak_days, last_active_date, points, badges)
            VALUES (?, 1, ?, 100, ?)
        """, (user_id, today_str, json.dumps(["Pioneer Aspirant", "First Login"])))
        streak = 1
        points = 100
        badges = ["Pioneer Aspirant", "First Login"]
    else:
        last_date = row["last_active_date"]
        streak = row["streak_days"]
        points = row["points"]
        try:
            badges = json.loads(row["badges"]) if row["badges"] else []
        except:
            badges = ["Pioneer Aspirant"]

        if last_date == yesterday_str:
            streak += 1
            points += 25
        elif last_date != today_str:
            streak = 1
            points += 10

        if streak >= 3 and "3-Day Streak 🔥" not in badges:
            badges.append("3-Day Streak 🔥")
            points += 50
        if streak >= 7 and "Weekly Champion 🏆" not in badges:
            badges.append("Weekly Champion 🏆")
            points += 100

        cursor.execute("""
            UPDATE user_gamification
            SET streak_days = ?, last_active_date = ?, points = ?, badges = ?
            WHERE user_id = ?
        """, (streak, today_str, points, json.dumps(badges), user_id))

    connection.commit()
    connection.close()
    return {"streak": streak, "points": points, "badges": badges}


def calculate_readiness_score(predicted_score, accuracy, consistency, mock_tests):
    mock_factor = min(100.0, (float(mock_tests) / 5.0) * 100.0)
    score_factor = min(100.0, max(0.0, float(predicted_score)))
    acc_factor = min(100.0, max(0.0, float(accuracy)))
    cons_factor = min(100.0, max(0.0, float(consistency)))

    readiness = round(
        (score_factor * 0.40) +
        (acc_factor * 0.25) +
        (cons_factor * 0.20) +
        (mock_factor * 0.15),
        1
    )
    return min(100.0, max(0.0, readiness))


# =========================================================
# LOAD ASPIRANT DATA
# =========================================================

DATA_FILE = os.path.join(
    "data",
    "aspirants.csv"
)

try:

    data = pd.read_csv(DATA_FILE)

    data_loaded = True

    print("Aspirant dataset loaded successfully.")

except Exception as e:

    print("Dataset loading error:", e)

    data = pd.DataFrame()

    data_loaded = False


# =========================================================
# SIGN UP
# =========================================================

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if session.get("logged_in"):

        return redirect("/dashboard")

    if request.method == "POST":

        name = request.form.get(
            "name",
            ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )

        # -----------------------------------------
        # VALIDATION
        # -----------------------------------------

        if not name or not email or not password or not confirm_password:

            return render_template(
                "signup.html",
                error="Please fill all fields."
            )

        if password != confirm_password:

            return render_template(
                "signup.html",
                error="Passwords do not match."
            )

        if len(password) < 6:

            return render_template(
                "signup.html",
                error="Password must contain at least 6 characters."
            )

        # -----------------------------------------
        # DATABASE
        # -----------------------------------------

        connection = get_db_connection()

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id
            FROM users
            WHERE email = ?
            """,
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            connection.close()

            return render_template(
                "signup.html",
                error="An account with this email already exists."
            )

        # -----------------------------------------
        # PASSWORD HASHING
        # -----------------------------------------

        hashed_password = generate_password_hash(
            password
        )

        # -----------------------------------------
        # CREATE USER
        # -----------------------------------------

        try:

            cursor.execute(
                """
                INSERT INTO users
                (name, email, password)
                VALUES (?, ?, ?)
                """,
                (
                    name,
                    email,
                    hashed_password
                )
            )

            connection.commit()

        except sqlite3.IntegrityError:

            connection.close()

            return render_template(
                "signup.html",
                error="An account with this email already exists."
            )

        connection.close()

        return redirect("/login")

    return render_template("signup.html")


# =========================================================
# LOGIN
# =========================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if session.get("logged_in"):

        return redirect("/dashboard")

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip().lower()

        password = request.form.get(
            "password",
            ""
        )

        if not email or not password:

            return render_template(
                "login.html",
                error="Please enter your email and password."
            )

        connection = get_db_connection()

        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, email, password
            FROM users
            WHERE email = ?
            """,
            (email,)
        )

        user = cursor.fetchone()

        connection.close()

        # -----------------------------------------
        # CHECK USER
        # -----------------------------------------

        if user and check_password_hash(
            user["password"],
            password
        ):

            session.clear()

            session["logged_in"] = True

            session["user_id"] = user["id"]

            session["user_name"] = user["name"]

            session["user_email"] = user["email"]

            return redirect("/dashboard")

        return render_template(
            "login.html",
            error="Invalid email or password."
        )

    return render_template("login.html")


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    # Clear login session
    session.clear()

    # Show logout confirmation page
    return render_template("logout.html")


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    if session.get("logged_in"):

        return redirect("/dashboard")

    return render_template("index.html")


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    if not session.get("logged_in"):

        return redirect("/login")

    user_id = session.get("user_id", 1)

    # -----------------------------------------
    # USER PROFILE & GAMIFICATION
    # -----------------------------------------
    profile = get_or_create_user_profile(user_id)
    gamification = update_gamification(user_id)

    # -----------------------------------------
    # DATASET STATISTICS
    # -----------------------------------------

    if data_loaded and not data.empty:

        total_aspirants = len(data)

        # Average score
        average_score = round(
            pd.to_numeric(data["score"], errors="coerce").mean(), 2
        ) if "score" in data.columns else 0

        # Average accuracy
        average_accuracy = round(
            pd.to_numeric(data["accuracy"], errors="coerce").mean(), 2
        ) if "accuracy" in data.columns else 0

        # Average study hours
        average_study_hours = round(
            pd.to_numeric(data["study_hours"], errors="coerce").mean(), 2
        ) if "study_hours" in data.columns else 0

        # Subject averages
        math_avg = round(pd.to_numeric(data["mathematics"], errors="coerce").mean(), 1) if "mathematics" in data.columns else 67.3
        reasoning_avg = round(pd.to_numeric(data["reasoning"], errors="coerce").mean(), 1) if "reasoning" in data.columns else 65.4
        gk_avg = round(pd.to_numeric(data["general_knowledge"], errors="coerce").mean(), 1) if "general_knowledge" in data.columns else 55.7
        english_avg = round(pd.to_numeric(data["english"], errors="coerce").mean(), 1) if "english" in data.columns else 66.5

    else:

        total_aspirants = 0
        average_score = 0
        average_accuracy = 0
        average_study_hours = 0
        math_avg = 65.0
        reasoning_avg = 65.0
        gk_avg = 55.0
        english_avg = 65.0

    # -----------------------------------------
    # MODEL INFORMATION & READINESS
    # -----------------------------------------

    try:
        model_info = get_model_info()
        feature_impact = get_feature_impact()
    except Exception as e:
        print("Model information error:", e)
        model_info = {"r2_score": 0.715, "mae": 4.11, "training_records": 800, "testing_records": 200}
        feature_impact = {}

    predicted_score = predict_score(
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    readiness_score = calculate_readiness_score(
        predicted_score,
        profile.get("accuracy", 75.0),
        profile.get("consistency", 80.0),
        profile.get("mock_tests", 3.0)
    )

    # -----------------------------------------
    # DASHBOARD
    # -----------------------------------------

    return render_template(
        "dashboard.html",
        total_aspirants=total_aspirants,
        average_score=average_score,
        average_accuracy=average_accuracy,
        average_study_hours=average_study_hours,
        math_avg=math_avg,
        reasoning_avg=reasoning_avg,
        gk_avg=gk_avg,
        english_avg=english_avg,
        model_r2=model_info.get("r2_score", 0.715),
        model_mae=model_info.get("mae", 4.11),
        training_records=model_info.get("training_records", 800),
        testing_records=model_info.get("testing_records", 200),
        feature_impact=feature_impact,
        user_name=session.get("user_name", "Aspirant"),
        user_email=session.get("user_email", ""),
        profile=profile,
        gamification=gamification,
        predicted_score=predicted_score,
        readiness_score=readiness_score
    )


# =========================================================
# WHAT-IF PAGE
# =========================================================

@app.route("/what-if")
def what_if_page():

    if not session.get("logged_in"):

        return redirect("/login")

    return render_template(
        "what_if.html"
    )


# =========================================================
# WHAT-IF API
# =========================================================

@app.route(
    "/api/what-if",
    methods=["POST"]
)
def what_if():

    try:

        if not session.get("logged_in"):

            return jsonify({
                "success": False,
                "error": "Please login first."
            }), 401

        request_data = request.get_json()

        if not request_data:

            return jsonify({
                "success": False,
                "error": "No data received."
            }), 400

        current_score = float(
            request_data["current_score"]
        )

        study_hours = float(
            request_data["study_hours"]
        )

        accuracy = float(
            request_data["accuracy"]
        )

        mock_tests = float(
            request_data["mock_tests"]
        )

        consistency = float(
            request_data["consistency"]
        )

        predicted_score = predict_score(
            study_hours,
            accuracy,
            mock_tests,
            consistency
        )

        improvement = round(
            predicted_score - current_score,
            2
        )

        return jsonify({

            "success": True,

            "current_score": current_score,

            "predicted_score": predicted_score,

            "improvement": improvement

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# =========================================================
# DIGITAL TWIN PAGE
# =========================================================

@app.route("/digital-twin")
def digital_twin_page():

    if not session.get("logged_in"):

        return redirect("/login")

    return render_template(
        "digital_twin.html"
    )


# =========================================================
# DIGITAL TWIN API
# =========================================================

@app.route(
    "/api/digital-twin",
    methods=["POST"]
)
def digital_twin_api():

    try:

        if not session.get("logged_in"):

            return jsonify({
                "success": False,
                "error": "Please login first."
            }), 401

        request_data = request.get_json()

        if not request_data:

            return jsonify({
                "success": False,
                "error": "No data received."
            }), 400

        result = create_digital_twin(

            float(
                request_data["current_score"]
            ),

            float(
                request_data["study_hours"]
            ),

            float(
                request_data["accuracy"]
            ),

            float(
                request_data["mock_tests"]
            ),

            float(
                request_data["consistency"]
            )

        )

        return jsonify({

            "success": True,

            "result": result

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# =========================================================
# TARGET SCORE PAGE
# =========================================================

@app.route("/target-score")
def target_score_page():

    if not session.get("logged_in"):

        return redirect("/login")

    return render_template(
        "target_score.html"
    )


# =========================================================
# TARGET SCORE API
# =========================================================

@app.route(
    "/api/target-score",
    methods=["POST"]
)
def target_score_api():

    try:

        if not session.get("logged_in"):

            return jsonify({
                "success": False,
                "error": "Please login first."
            }), 401

        request_data = request.get_json()

        if not request_data:

            return jsonify({
                "success": False,
                "error": "No data received."
            }), 400

        result = find_target_plan(

            target_score=float(
                request_data["target_score"]
            ),

            current_score=float(
                request_data["current_score"]
            ),

            current_study_hours=float(
                request_data["study_hours"]
            ),

            current_accuracy=float(
                request_data["accuracy"]
            ),

            current_mock_tests=float(
                request_data["mock_tests"]
            ),

            current_consistency=float(
                request_data["consistency"]
            ),

            days=int(
                request_data.get(
                    "days",
                    30
                )
            )

        )

        return jsonify({

            "success": True,

            "result": result

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# =========================================================
# STRATEGY LAB PAGE
# =========================================================

@app.route("/strategy-lab")
def strategy_lab_page():

    if not session.get("logged_in"):

        return redirect("/login")

    return render_template(
        "strategy_lab.html"
    )


# =========================================================
# STRATEGY LAB API
# =========================================================

@app.route(
    "/api/strategy-lab",
    methods=["POST"]
)
def strategy_lab_api():

    try:

        if not session.get("logged_in"):

            return jsonify({
                "success": False,
                "error": "Please login first."
            }), 401

        request_data = request.get_json()

        if not request_data:

            return jsonify({
                "success": False,
                "error": "No data received."
            }), 400

        result = create_exam_strategy(

            float(
                request_data["current_score"]
            ),

            float(
                request_data["study_hours"]
            ),

            float(
                request_data["accuracy"]
            ),

            float(
                request_data["mock_tests"]
            ),

            float(
                request_data["consistency"]
            )

        )

        return jsonify({

            "success": True,

            "result": result

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# =========================================================
# FORGETTING RISK PAGE
# =========================================================

@app.route("/forgetting-risk")
def forgetting_risk_page():

    if not session.get("logged_in"):

        return redirect("/login")

    return render_template(
        "forgetting_risk.html"
    )


# =========================================================
# FORGETTING RISK API
# =========================================================

@app.route(
    "/api/forgetting-risk",
    methods=["POST"]
)
def forgetting_risk_api():

    try:

        if not session.get("logged_in"):

            return jsonify({
                "success": False,
                "error": "Please login first."
            }), 401

        request_data = request.get_json()

        if not request_data:

            return jsonify({
                "success": False,
                "error": "No data received."
            }), 400

        result = calculate_forgetting_risk(

            float(
                request_data["current_score"]
            ),

            float(
                request_data["study_hours"]
            ),

            float(
                request_data["accuracy"]
            ),

            float(
                request_data["mock_tests"]
            ),

            float(
                request_data["consistency"]
            )

        )

        return jsonify({

            "success": True,

            "result": result

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# =========================================================
# AI STUDY PLAN PAGE
# =========================================================
#
# BOTH URLs are supported:
#
# /study-plan
# /study-prescription
#
# The HTML file is:
# templates/study_plan.html
# =========================================================

@app.route("/study-plan")
@app.route("/study-prescription")
def study_prescription_page():

    if not session.get("logged_in"):

        return redirect("/login")

    return render_template(
        "study_plan.html"
    )


# =========================================================
# AI STUDY PLAN API
# =========================================================

@app.route(
    "/api/study-prescription",
    methods=["POST"]
)
def study_prescription_api():

    try:

        if not session.get("logged_in"):

            return jsonify({
                "success": False,
                "error": "Please login first."
            }), 401

        request_data = request.get_json()

        if not request_data:

            return jsonify({
                "success": False,
                "error": "No data received."
            }), 400

        result = generate_study_prescription(

            float(
                request_data["current_score"]
            ),

            float(
                request_data["study_hours"]
            ),

            float(
                request_data["accuracy"]
            ),

            float(
                request_data["mock_tests"]
            ),

            float(
                request_data["consistency"]
            )

        )

        return jsonify({

            "success": True,

            "result": result

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# =========================================================
# SCORE PREDICTION API
# =========================================================

@app.route(
    "/predict",
    methods=["POST"]
)
def predict():

    try:

        if not session.get("logged_in"):

            return jsonify({
                "success": False,
                "error": "Please login first."
            }), 401

        request_data = request.get_json()

        if not request_data:

            return jsonify({
                "success": False,
                "error": "No data received."
            }), 400

        prediction = predict_score(

            float(
                request_data["study_hours"]
            ),

            float(
                request_data["accuracy"]
            ),

            float(
                request_data["mock_tests"]
            ),

            float(
                request_data["consistency"]
            )

        )

        return jsonify({

            "success": True,

            "predicted_score": prediction

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error": str(e)

        }), 400


# =========================================================
# ASPIRANT CONTROL ROOM (PHASE 2)
# =========================================================

@app.route("/control-room")
def control_room():

    if not session.get("logged_in"):
        return redirect("/login")

    user_id = session.get("user_id", 1)
    profile = get_or_create_user_profile(user_id)
    gamification = update_gamification(user_id)

    predicted_score = predict_score(
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    readiness_score = calculate_readiness_score(
        predicted_score,
        profile.get("accuracy", 75.0),
        profile.get("consistency", 80.0),
        profile.get("mock_tests", 3.0)
    )

    score_gap = round(profile.get("target_score", 85.0) - predicted_score, 2)

    twin_data = create_digital_twin(
        profile.get("current_score", 65.0),
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    risk_data = calculate_forgetting_risk(
        profile.get("current_score", 65.0),
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    return render_template(
        "control_room.html",
        user_name=session.get("user_name", "Aspirant"),
        user_email=session.get("user_email", ""),
        profile=profile,
        gamification=gamification,
        predicted_score=predicted_score,
        readiness_score=readiness_score,
        score_gap=score_gap,
        twin=twin_data,
        risk=risk_data
    )


# =========================================================
# EXAM READINESS AUDIT REPORT (PHASE 13)
# =========================================================

@app.route("/report")
def report():

    if not session.get("logged_in"):
        return redirect("/login")

    user_id = session.get("user_id", 1)
    profile = get_or_create_user_profile(user_id)

    predicted_score = predict_score(
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    readiness_score = calculate_readiness_score(
        predicted_score,
        profile.get("accuracy", 75.0),
        profile.get("consistency", 80.0),
        profile.get("mock_tests", 3.0)
    )

    twin_data = create_digital_twin(
        profile.get("current_score", 65.0),
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    strategy_data = create_exam_strategy(
        profile.get("current_score", 65.0),
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    risk_data = calculate_forgetting_risk(
        profile.get("current_score", 65.0),
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    prescription_data = generate_study_prescription(
        profile.get("current_score", 65.0),
        profile.get("study_hours", 5.0),
        profile.get("accuracy", 75.0),
        profile.get("mock_tests", 3.0),
        profile.get("consistency", 80.0)
    )

    return render_template(
        "report.html",
        user_name=session.get("user_name", "Aspirant"),
        user_email=session.get("user_email", ""),
        profile=profile,
        predicted_score=predicted_score,
        readiness_score=readiness_score,
        twin=twin_data,
        strategy=strategy_data,
        risk=risk_data,
        prescription=prescription_data
    )


# =========================================================
# PROFILE & PROGRESS LOGGING APIS (PHASE 9)
# =========================================================

@app.route("/api/profile", methods=["GET", "POST"])
def api_profile():

    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    user_id = session.get("user_id", 1)

    if request.method == "POST":
        data_json = request.get_json() or {}
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("""
            UPDATE aspirant_profiles
            SET target_exam = ?, current_score = ?, target_score = ?, study_hours = ?, accuracy = ?, mock_tests = ?, consistency = ?, days_remaining = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (
            data_json.get("target_exam", "General Competitive"),
            float(data_json.get("current_score", 65.0)),
            float(data_json.get("target_score", 85.0)),
            float(data_json.get("study_hours", 5.0)),
            float(data_json.get("accuracy", 75.0)),
            float(data_json.get("mock_tests", 3.0)),
            float(data_json.get("consistency", 80.0)),
            int(data_json.get("days_remaining", 30)),
            user_id
        ))
        connection.commit()
        connection.close()
        return jsonify({"success": True, "message": "Profile updated successfully."})

    profile = get_or_create_user_profile(user_id)
    return jsonify({"success": True, "profile": profile})


@app.route("/api/log-progress", methods=["POST"])
def api_log_progress():

    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    user_id = session.get("user_id", 1)
    data_json = request.get_json() or {}

    predicted = float(data_json.get("predicted_score", 0.0))
    study_hrs = float(data_json.get("study_hours", 0.0))
    acc = float(data_json.get("accuracy", 0.0))
    mocks = float(data_json.get("mock_tests", 0.0))
    cons = float(data_json.get("consistency", 0.0))
    source = data_json.get("source", "Manual Log")

    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("""
        INSERT INTO preparation_logs (user_id, predicted_score, study_hours, accuracy, mock_tests, consistency, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, predicted, study_hrs, acc, mocks, cons, source))
    connection.commit()
    connection.close()

    return jsonify({"success": True, "message": "Progress logged successfully."})


@app.route("/api/progress-history", methods=["GET"])
def api_progress_history():

    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401

    user_id = session.get("user_id", 1)
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute("""
        SELECT predicted_score, study_hours, accuracy, mock_tests, consistency, source, logged_at
        FROM preparation_logs
        WHERE user_id = ?
        ORDER BY logged_at ASC
        LIMIT 30
    """, (user_id,))
    logs = [dict(row) for row in cursor.fetchall()]
    connection.close()
    return jsonify({"success": True, "logs": logs})


# =========================================================
# ERROR HANDLERS (PHASE 14)
# =========================================================

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(e):
    return render_template("500.html"), 500


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )