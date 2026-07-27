import pandas as pd
import joblib

print("Step 1: Imported pandas and joblib")

from sklearn.ensemble import RandomForestClassifier
print("Step 2: Imported RandomForest")

from sklearn.preprocessing import LabelEncoder
print("Step 3: Imported LabelEncoder")

print("Step 4: Reading dataset...")
df = pd.read_csv("dataset/disease_dataset.csv")
print(df.head())

print("Step 5: Creating features...")
X = df.drop("Disease", axis=1)
y = df["Disease"]

print("Step 6: Encoding labels...")
encoder = LabelEncoder()
y_encoded = encoder.fit_transform(y)

print("Step 7: Creating model...")
model = RandomForestClassifier(
    n_estimators=20,
    random_state=42
)

print("Step 8: Training...")
model.fit(X, y_encoded)

print("Step 9: Saving model...")
joblib.dump(model, "model/disease_model.pkl")
joblib.dump(list(X.columns), "model/symptom_columns.pkl")
joblib.dump(encoder, "model/label_encoder.pkl")

print("🎉 SUCCESS! Everything completed.")