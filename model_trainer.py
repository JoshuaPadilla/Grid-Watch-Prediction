import pandas as pd
import pickle  # <-- Added import
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# ... (Steps 1 and 2: Load Data, Train Model - unchanged) ...

# 1. Load and Prepare the Data
df = pd.read_csv("smart_grid_dataset.csv")
df["Outage"] = df["Overload Condition"] | df["Transformer Fault"]
feature_columns = ["Voltage (V)", "Current (A)", "Temperature (°C)"]
X = df[feature_columns]
y = df["Outage"]

# 2. Train the Model
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
model = RandomForestClassifier(
    n_estimators=100, class_weight="balanced", random_state=42
)
model.fit(X_train, y_train)

# (Optional) Evaluate the model
print("Model Evaluation:")
print(classification_report(y_test, model.predict(X_test)))

# 3. SAVE THE MODEL FOR DEPLOYMENT
# ---------------------------------------------------------
# Save the trained model object to a file named 'outage_model.pkl'
with open("outage_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("\nModel trained and saved as 'outage_model.pkl' successfully.")

# pm2 start "$PWD/.venv/bin/gunicorn" --name gridwatch-prediction --interpreter none --cwd "$PWD" -- -w 2 -b 0.0.0.0:3012 flask_outage_api:app
