from pathlib import Path

import joblib
import numpy as np
from django.shortcuts import render

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_PATH = BASE_DIR / "svr_model.joblib"
DATASET_FEATURE_NAMES = [
    "CO(GT)",
    "PT08.S1(CO)",
    "PT08.S2(NMHC)",
    "NOx(GT)",
    "PT08.S3(NOx)",
    "NO2(GT)",
    "PT08.S4(NO2)",
    "PT08.S5(O3)",
    "T",
    "RH",
    "AH",
]
FAKE_CITY_DATA = {
    "moscow": [
        [3.4, 1480.0, 1180.0, 210.0, 920.0, 135.0, 1805.0, 1402.0, 10.5, 58.0, 0.7201],
        [2.8, 1395.0, 1050.0, 170.0, 980.0, 118.0, 1690.0, 1250.0, 9.8, 60.3, 0.7054],
    ],
    "baku": [
        [2.7, 1350.0, 1020.0, 160.0, 1005.0, 110.0, 1620.0, 1205.0, 18.5, 65.0, 0.7802],
        [2.3, 1280.0, 980.0, 140.0, 1040.0, 98.0, 1500.0, 1100.0, 19.2, 67.5, 0.7921],
    ],
    "washington": [
        [1.2, 980.0, 720.0, 80.0, 1200.0, 65.0, 1100.0, 700.0, 16.0, 55.0, 0.6500],
        [1.5, 1020.0, 800.0, 95.0, 1150.0, 72.0, 1200.0, 820.0, 17.3, 57.2, 0.6623],
    ],
    "warsaw": [
        [1.9, 1220.0, 900.0, 125.0, 1070.0, 85.0, 1420.0, 880.0, 11.5, 52.0, 0.6950],
        [2.3, 1310.0, 995.0, 158.0, 1005.0, 102.0, 1610.0, 1110.0, 12.6, 50.0, 0.7102],
    ],
}


def _load_model():
    try:
        return joblib.load(MODEL_PATH), None
    except Exception as exc:  # pragma: no cover - fallback for missing model
        return None, str(exc)


def predict_view(request):
    model, model_error = _load_model()
    model_feature_names = list(getattr(model, "feature_names_in_", DATASET_FEATURE_NAMES))
    feature_count = getattr(model, "n_features_in_", len(model_feature_names)) if model else len(model_feature_names)
    feature_keys = [f"f_{i}" for i in range(feature_count)]
    prediction = None
    error = model_error
    city_options = list(FAKE_CITY_DATA.keys())
    selected_city = request.POST.get("city_preset", city_options[0] if city_options else "")
    if selected_city not in FAKE_CITY_DATA and city_options:
        selected_city = city_options[0]
    submitted_values = {key: "" for key in feature_keys}

    if request.method == "POST":
        values = []
        for key in feature_keys:
            raw_value = request.POST.get(key, "").strip()
            submitted_values[key] = raw_value
            try:
                values.append(float(raw_value))
            except ValueError:
                error = f"Field {key} must be a number."
                break

        if not error and model:
            try:
                result = model.predict(np.array([values], dtype=float))
                prediction = round(float(result[0]), 3)
            except Exception as exc:  # pragma: no cover - model safety
                error = f"Prediction error: {exc}"

    context = {
        "feature_keys": feature_keys,
        "feature_labels": {
            key: model_feature_names[index] if index < len(model_feature_names) else key
            for index, key in enumerate(feature_keys)
        },
        "feature_count": feature_count,
        "prediction": prediction,
        "error": error,
        "submitted_values": submitted_values,
        "fake_city_data": {
            city: [row[:feature_count] for row in rows]
            for city, rows in FAKE_CITY_DATA.items()
        },
        "city_options": city_options,
        "selected_city": selected_city,
    }
    return render(request, "predictor/index.html", context)
