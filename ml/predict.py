import joblib

# Load trained model
model = joblib.load("model/disease_model.pkl")

# Load symptom names
symptom_columns = joblib.load("model/symptom_columns.pkl")

# Load disease label encoder
label_encoder = joblib.load("model/label_encoder.pkl")


def predict_disease(symptoms):
    """
    symptoms = {
        "Fever":1,
        "Cough":0,
        ...
    }
    """

    input_data = []

    for symptom in symptom_columns:
        input_data.append(symptoms.get(symptom, 0))

    prediction = model.predict([input_data])[0]

    disease = label_encoder.inverse_transform([prediction])[0]

    return disease