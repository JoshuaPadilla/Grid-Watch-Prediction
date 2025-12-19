from flask import Flask, request, jsonify
import pickle
import pandas as pd
import json
import os
from check_safety_net import check

app = Flask(__name__)

# Define the exact feature names used in training
FEATURE_COLUMNS = ["Voltage (V)", "Current (A)", "Temperature (°C)"]
MODEL_FILE = "outage_model.pkl"

# --- MODEL LOADING (Run once on server start) ---
try:
    with open(MODEL_FILE, "rb") as file:
        model = pickle.load(file)
    print(f"Prediction model '{MODEL_FILE}' loaded successfully.")
except FileNotFoundError:
    print(
        f"Error: Model file '{MODEL_FILE}' not found. Please run the trainer script first."
    )
    model = None


# --- ENDPOINT DEFINITION ---
@app.route("/predict_outage", methods=["POST"])
def predict():
    if model is None:
        return jsonify({"error": "ML Model not initialized"}), 503

    # 1. Get the JSON data sent from NestJS
    # Expected structure: {"deviceId": "...", "voltage": 200, "current": 20, "temperature": 23, ...}
    try:
        data = request.get_json()
        print(data)

    except Exception:
        return jsonify({"error": "Invalid JSON format in request body"}), 400

    # 2. Input validation and data preparation
    try:

        safety_result = check(data)

        if safety_result:
            # If safety net catches something, return it immediately
            print("Safety Net Triggered:", safety_result)

            return safety_result
        # Create a dictionary where keys match the exact feature names
        input_data_dict = {
            "Voltage (V)": data["voltage"],
            "Current (A)": data["current"],
            "Temperature (°C)": data["temperature"],
        }

        # Convert to Pandas DataFrame, ready for the model
        input_df = pd.DataFrame([input_data_dict])

    except KeyError as e:
        return jsonify({"error": f"Missing required key in request: {e.args[0]}"}), 400

    # 3. Make the prediction
    is_outage = model.predict(input_df)[0]
    probability = model.predict_proba(input_df)[0][
        1
    ]  # Probability of the positive class (1=Outage)

    # 4. Return the result as JSON
    response = {
        "deviceId": data.get("deviceId"),
        "prediction": "Outage Risk" if is_outage == 1 else "Normal",
        "risk_score": round(
            float(probability), 4
        ),  # Ensure it's a standard float for JSON
    }

    return jsonify(response)


# --- RUN SERVER ---
if __name__ == "__main__":
    app.run(port=3001, debug=True)
