from flask import Flask, render_template, request, redirect, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import create_tables, get_db_connection
from ml.predict import predict_disease
import joblib
from ml.medical_info import DISEASE_INFO

app = Flask(__name__)


app.secret_key = "mediai_secret_key"

DISEASE_INFO = {

    "Common Cold": {
        "description": "A viral infection affecting the nose and throat.",
        "medicine": "Paracetamol, Cetirizine, Cough Syrup",
        "diet": "Warm soup, citrus fruits, honey, ginger tea",
        "advice": "Take adequate rest, drink plenty of fluids."
    },

    "Flu": {
        "description": "Influenza is a viral respiratory infection.",
        "medicine": "Paracetamol, Oseltamivir (if prescribed)",
        "diet": "Warm liquids, fruits rich in Vitamin C",
        "advice": "Rest well and stay hydrated."
    },

    "COVID-19": {
        "description": "A contagious respiratory disease caused by coronavirus.",
        "medicine": "Paracetamol (consult doctor)",
        "diet": "Protein-rich food, fruits, plenty of water",
        "advice": "Isolate yourself and consult a doctor if symptoms worsen."
    },

    "Malaria": {
        "description": "A mosquito-borne infectious disease.",
        "medicine": "Antimalarial medicines prescribed by doctor",
        "diet": "High-protein diet, coconut water, fruits",
        "advice": "Complete the prescribed medicine course."
    },

    "Typhoid": {
        "description": "A bacterial infection caused by Salmonella.",
        "medicine": "Antibiotics prescribed by doctor",
        "diet": "Soft food, boiled vegetables, ORS",
        "advice": "Drink boiled water and avoid outside food."
    },

    "Dengue": {
        "description": "A mosquito-borne viral disease.",
        "medicine": "Paracetamol only (avoid Ibuprofen/Aspirin unless advised by a doctor)",
        "diet": "Papaya leaf juice, kiwi, pomegranate, coconut water",
        "advice": "Drink plenty of fluids and monitor platelet count."
    },

    "Food Poisoning": {
        "description": "Illness caused by contaminated food.",
        "medicine": "ORS, probiotics (consult doctor if severe)",
        "diet": "Banana, rice, toast, curd",
        "advice": "Stay hydrated and seek medical care if symptoms are severe."
    },

    "Migraine": {
        "description": "A neurological condition causing severe headaches.",
        "medicine": "Pain relievers or migraine medicines prescribed by doctor",
        "diet": "Avoid caffeine and processed food if they trigger symptoms",
        "advice": "Sleep properly and reduce stress."
    },

    "Pneumonia": {
        "description": "An infection that inflames the air sacs in one or both lungs.",
        "medicine": "Antibiotics or antiviral medicines as prescribed by doctor",
        "diet": "Protein-rich food, warm soup, fluids",
        "advice": "Consult a doctor immediately and complete the prescribed treatment."
    }

}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    profile = conn.execute(
        "SELECT * FROM patient_profiles WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    return render_template(
        "dashboard.html",
        fullname=session["fullname"],
        profile=profile
    )

@app.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully!", "success")

    return redirect("/login")

@app.route("/profile", methods=["GET", "POST"])
def profile():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    if request.method == "POST":

        fullname = request.form["fullname"]
        age = request.form["age"]
        gender = request.form["gender"]
        date_of_birth = request.form["date_of_birth"]
        phone = request.form["phone"]
        address = request.form["address"]
        city = request.form["city"]
        state = request.form["state"]
        pincode = request.form["pincode"]

        height = float(request.form["height"] or 0)
        weight = float(request.form["weight"] or 0)

        blood_group = request.form["blood_group"]
        blood_pressure = request.form["blood_pressure"]
        sugar_level = request.form["sugar_level"]
        heart_rate = request.form["heart_rate"]
        oxygen_level = request.form["oxygen_level"]

        allergies = request.form["allergies"]
        medical_history = request.form["medical_history"]
        current_medication = request.form["current_medication"]
        family_history = request.form["family_history"]

        smoking = request.form["smoking"]
        alcohol = request.form["alcohol"]
        exercise = request.form["exercise"]

        emergency_contact = request.form["emergency_contact"]

        bmi = 0

        if height > 0:
            bmi = round(weight / ((height / 100) ** 2), 2)

        existing = conn.execute(
            "SELECT id FROM patient_profiles WHERE user_id=?",
            (session["user_id"],)
        ).fetchone()

        if existing:

            conn.execute("""
            UPDATE patient_profiles SET

                fullname=?,
                age=?,
                gender=?,
                date_of_birth=?,
                phone=?,
                address=?,
                city=?,
                state=?,
                pincode=?,
                height=?,
                weight=?,
                bmi=?,
                blood_group=?,
                blood_pressure=?,
                sugar_level=?,
                heart_rate=?,
                oxygen_level=?,
                allergies=?,
                medical_history=?,
                current_medication=?,
                family_history=?,
                smoking=?,
                alcohol=?,
                exercise=?,
                emergency_contact=?

            WHERE user_id=?
            """,
            (
                fullname,
                age,
                gender,
                date_of_birth,
                phone,
                address,
                city,
                state,
                pincode,
                height,
                weight,
                bmi,
                blood_group,
                blood_pressure,
                sugar_level,
                heart_rate,
                oxygen_level,
                allergies,
                medical_history,
                current_medication,
                family_history,
                smoking,
                alcohol,
                exercise,
                emergency_contact,
                session["user_id"]
            ))

        else:

            conn.execute("""
            INSERT INTO patient_profiles(

                user_id,
                fullname,
                age,
                gender,
                date_of_birth,
                phone,
                address,
                city,
                state,
                pincode,
                height,
                weight,
                bmi,
                blood_group,
                blood_pressure,
                sugar_level,
                heart_rate,
                oxygen_level,
                allergies,
                medical_history,
                current_medication,
                family_history,
                smoking,
                alcohol,
                exercise,
                emergency_contact

            )

            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                session["user_id"],
                fullname,
                age,
                gender,
                date_of_birth,
                phone,
                address,
                city,
                state,
                pincode,
                height,
                weight,
                bmi,
                blood_group,
                blood_pressure,
                sugar_level,
                heart_rate,
                oxygen_level,
                allergies,
                medical_history,
                current_medication,
                family_history,
                smoking,
                alcohol,
                exercise,
                emergency_contact
            ))

        conn.commit()
        print("Profile saved into database successfully")
        conn.close()

        flash("Profile saved successfully!", "success")

        return redirect("/dashboard")

    profile = conn.execute(
        "SELECT * FROM patient_profiles WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    return render_template(
        "profile.html",
        profile=profile
    )

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        fullname = request.form["fullname"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        confirm = request.form["confirmPassword"]

        if password != confirm:
            flash("Passwords do not match!", "danger")
            return redirect("/signup")

        conn = get_db_connection()

        existing = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()

        if existing:
            conn.close()
            flash("Email already registered.", "warning")
            return redirect("/signup")

        hashed_password = generate_password_hash(password)

        conn.execute(
            """
            INSERT INTO users(fullname,email,password)
            VALUES(?,?,?)
            """,
            (fullname, email, hashed_password)
        )

        conn.commit()
        conn.close()

        flash("Registration Successful!", "success")

        return redirect("/login")

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["fullname"] = user["fullname"]

            flash("Welcome back!", "success")

            return redirect("/dashboard")

        flash("Invalid Email or Password", "danger")

    return render_template("login.html")

@app.route("/disease_prediction", methods=["GET", "POST"])
def disease_prediction():

    if "user_id" not in session:
        return redirect("/login")

    disease = None

    if request.method == "POST":

        symptoms = {
            "Fever": 1 if request.form.get("Fever") else 0,
            "Cough": 1 if request.form.get("Cough") else 0,
            "Headache": 1 if request.form.get("Headache") else 0,
            "Vomiting": 1 if request.form.get("Vomiting") else 0,
            "Fatigue": 1 if request.form.get("Fatigue") else 0,
            "BodyPain": 1 if request.form.get("BodyPain") else 0,
            "SoreThroat": 1 if request.form.get("SoreThroat") else 0,
            "RunnyNose": 1 if request.form.get("RunnyNose") else 0,
            "Nausea": 1 if request.form.get("Nausea") else 0,
            "Diarrhea": 1 if request.form.get("Diarrhea") else 0,
        }

        disease = predict_disease(symptoms)

    return render_template(
        "disease_prediction.html",
        disease=disease
    )

@app.route("/predict", methods=["GET", "POST"])
def predict():

    if "user_id" not in session:
        return redirect("/login")

    prediction = None
    disease_info = None

    if request.method == "POST":

        symptoms = [

            int(request.form.get("fever", 0)),
            int(request.form.get("cough", 0)),
            int(request.form.get("headache", 0)),
            int(request.form.get("vomiting", 0)),
            int(request.form.get("fatigue", 0)),
            int(request.form.get("bodypain", 0)),
            int(request.form.get("sorethroat", 0)),
            int(request.form.get("runnynose", 0)),
            int(request.form.get("nausea", 0)),
            int(request.form.get("diarrhea", 0))

        ]

        model = joblib.load("model/disease_model.pkl")
        encoder = joblib.load("model/label_encoder.pkl")

        result = model.predict([symptoms])[0]

        prediction = encoder.inverse_transform([result])[0]

        # Save prediction into database
        conn = get_db_connection()

        conn.execute(
            """
            INSERT INTO prediction_history(user_id, disease)
            VALUES(?, ?)
            """,
            (
                session["user_id"],
                prediction
            )
        )

        conn.commit()
        conn.close()

        disease_info = DISEASE_INFO.get(prediction)

    return render_template(
        "predict.html",
        prediction=prediction,
        disease_info=disease_info
    )

@app.route("/history")
def history():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    history = conn.execute(
        """
        SELECT *
        FROM prediction_history
        WHERE user_id=?
        ORDER BY prediction_time DESC
        """,
        (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "history.html",
        history=history
    )

from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from flask import send_file
import os

@app.route("/download_report")
def download_report():

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()

    profile = conn.execute(
        """
        SELECT *
        FROM patient_profiles
        WHERE user_id=?
        """,
        (session["user_id"],)
    ).fetchone()

    prediction = conn.execute(
        """
        SELECT disease, prediction_time
        FROM prediction_history
        WHERE user_id=?
        ORDER BY prediction_time DESC
        LIMIT 1
        """,
        (session["user_id"],)
    ).fetchone()

    conn.close()

    pdf_file = "Patient_Report.pdf"

    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()

    story = []

    story.append(Paragraph("<b>MediAI Patient Health Report</b>", styles["Title"]))

    story.append(Paragraph(f"Name: {profile['fullname']}", styles["Normal"]))
    story.append(Paragraph(f"Age: {profile['age']}", styles["Normal"]))
    story.append(Paragraph(f"Gender: {profile['gender']}", styles["Normal"]))
    story.append(Paragraph(f"Blood Group: {profile['blood_group']}", styles["Normal"]))
    story.append(Paragraph(f"Height: {profile['height']} cm", styles["Normal"]))
    story.append(Paragraph(f"Weight: {profile['weight']} kg", styles["Normal"]))
    story.append(Paragraph(f"BMI: {profile['bmi']}", styles["Normal"]))
    story.append(Paragraph(f"Blood Pressure: {profile['blood_pressure']}", styles["Normal"]))
    story.append(Paragraph(f"Sugar Level: {profile['sugar_level']}", styles["Normal"]))
    story.append(Paragraph(f"Heart Rate: {profile['heart_rate']} BPM", styles["Normal"]))

    story.append(Paragraph("<br/><b>Medical History</b>", styles["Heading2"]))
    story.append(Paragraph(profile["medical_history"] or "N/A", styles["Normal"]))

    if prediction:

        story.append(Paragraph("<br/><b>Latest AI Prediction</b>", styles["Heading2"]))
        story.append(Paragraph(f"Disease: {prediction['disease']}", styles["Normal"]))
        story.append(Paragraph(f"Date: {prediction['prediction_time']}", styles["Normal"]))

    doc.build(story)

    return send_file(pdf_file, as_attachment=True)


# Create database tables when the app starts
create_tables()

if __name__ == "__main__":
    app.run(debug=True)