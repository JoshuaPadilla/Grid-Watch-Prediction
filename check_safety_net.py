def check(data):
    """
    Checks input data against hard safety limits derived from training data.
    Returns a result dict if a safety rule is triggered, else None.
    """
    print(data)
    voltage = data.get("voltage", 0)
    current = data.get("current", 0)
    temp = data.get("temperature", 0)

    reasons = []
    severity = "Normal"
    risk_score = 0.0

    # 1. CURRENT SAFETY NET (Max seen: 50A)
    # Any current significantly above 50A is likely a short circuit or overload.
    if current > 55:
        reasons.append(f"CRITICAL: Current {current}A exceeds safe limit (55A)")
        severity = "Critical Failure"
        risk_score = 1.0

    # 2. TEMPERATURE SAFETY NET (Max seen: 40C)
    # Electronics usually degrade above 40-50C. 85C is definitely a fire risk.
    if temp > 45:
        reasons.append(f"CRITICAL: Temperature {temp}°C indicates overheating")
        severity = "Critical Failure"
        risk_score = max(risk_score, 1.0)

    # 3. VOLTAGE SAFETY NET (Range seen: 207V - 252V)
    if voltage > 255:
        reasons.append(f"DANGER: Voltage {voltage}V is dangerously high")
        severity = "Critical Failure"
        risk_score = max(risk_score, 1.0)
    elif voltage < 180 and voltage > 100:
        reasons.append(f"WARNING: Voltage {voltage}V is below operating range")
        if severity != "Critical Failure":
            severity = "Warning"
            risk_score = max(risk_score, 0.7)
    elif voltage < 100 and voltage >= 50:
        reasons.append(f"WARNING: Voltage {voltage}V is below operating range")
        if severity != "Critical Failure":
            severity = "Critical Warning"
            risk_score = max(risk_score, 0.8)
    elif voltage == 0:
        reasons.append(f"Outage: Voltage {voltage}V no Power")
        severity = "Critical Failure"
        risk_score = max(risk_score, 1.0)

    # If any safety rule triggered, return the override result
    if reasons:
        return {
            "deviceId": data.get("deviceId"),
            "prediction": severity,
            "risk_score": risk_score,
            "details": "; ".join(reasons),
            "source": "Safety Net Rule",  # To distinguish from AI prediction
        }

    return None  # No rules triggered, proceed to AI model
