from ml.predict import predict_disease

symptoms = {
    "Fever": 1,
    "Cough": 1,
    "Headache": 1,
    "Vomiting": 0,
    "Fatigue": 1,
    "BodyPain": 1,
    "SoreThroat": 1,
    "RunnyNose": 1,
    "Nausea": 0,
    "Diarrhea": 0
}

result = predict_disease(symptoms)

print("Predicted Disease:", result)