import pickle
import numpy as np
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# Load model bundle once at startup
with open("model.pkl", "rb") as f:
    bundle = pickle.load(f)

model    = bundle["model"]
scaler   = bundle["scaler"]
le_cond  = bundle["le_cond"]
le_sim   = bundle["le_sim"]
CONDITIONS = bundle["conditions"]
SIMULATORS = bundle["simulators"]
NOISE_MAP  = bundle["noise_map"]

# RMSE lookup (pre-computed from project analysis)
RMSE_TABLE = {
    "Normal":     {"speed": 0.50, "steering": 0.75},
    "Night":      {"speed": 1.80, "steering": 2.70},
    "Fog":        {"speed": 2.00, "steering": 3.00},
    "Heavy Rain": {"speed": 2.50, "steering": 3.75},
    "Glare":      {"speed": 2.20, "steering": 3.30},
    "Snow":       {"speed": 3.00, "steering": 4.50},
}
NORMAL_RMSE = 0.50

@app.route("/")
def index():
    return render_template(
        "index.html",
        conditions=CONDITIONS,
        simulators=SIMULATORS,
    )

@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    try:
        gt_speed    = float(data["gt_speed"])
        gt_steering = float(data["gt_steering"])
        condition   = data["condition"]
        simulator   = data["simulator"]

        if condition not in CONDITIONS:
            return jsonify({"error": "Invalid condition"}), 400
        if simulator not in SIMULATORS:
            return jsonify({"error": "Invalid simulator"}), 400
        if not (0 <= gt_speed <= 30):
            return jsonify({"error": "Speed must be between 0 and 30 m/s"}), 400
        if not (-35 <= gt_steering <= 35):
            return jsonify({"error": "Steering must be between -35 and 35 degrees"}), 400

        X = np.array([[
            gt_speed,
            gt_steering,
            le_cond.transform([condition])[0],
            le_sim.transform([simulator])[0],
        ]])
        X_scaled = scaler.transform(X)
        pred_speed = float(model.predict(X_scaled)[0])

        rmse       = RMSE_TABLE[condition]["speed"]
        degradation = round((rmse - NORMAL_RMSE) / NORMAL_RMSE * 100, 1)
        speed_error = round(pred_speed - gt_speed, 4)

        # Confidence band
        lower = round(pred_speed - rmse, 3)
        upper = round(pred_speed + rmse, 3)

        return jsonify({
            "predicted_speed":  round(pred_speed, 4),
            "speed_error":      speed_error,
            "rmse":             rmse,
            "degradation_pct":  degradation,
            "confidence_lower": lower,
            "confidence_upper": upper,
            "condition":        condition,
            "simulator":        simulator,
        })

    except (KeyError, ValueError) as e:
        return jsonify({"error": str(e)}), 400

@app.route("/rmse_data")
def rmse_data():
    """Return RMSE data for all conditions — used by the dashboard chart."""
    labels = list(RMSE_TABLE.keys())
    speed_rmse    = [RMSE_TABLE[c]["speed"]    for c in labels]
    steering_rmse = [RMSE_TABLE[c]["steering"] for c in labels]
    normal_rmse   = NORMAL_RMSE
    degradation   = [
        round((RMSE_TABLE[c]["speed"] - normal_rmse) / normal_rmse * 100, 1)
        for c in labels
    ]
    return jsonify({
        "labels":        labels,
        "speed_rmse":    speed_rmse,
        "steering_rmse": steering_rmse,
        "degradation":   degradation,
    })

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(debug=False)
