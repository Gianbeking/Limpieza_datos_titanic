import os

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request
from sklearn.metrics import accuracy_score, confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "titanic_clean.csv")
MODEL_PATHS = {
    "rf": os.path.join(BASE_DIR, "model_rf.joblib"),
    "lr": os.path.join(BASE_DIR, "model_lr.joblib"),
}
MODEL_LABELS = {"rf": "Random Forest", "lr": "Regresión Logística"}
FEATURES = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]
models = {}

app = Flask(__name__)


def load_models():
    """Carga los pipelines disponibles y los conserva en memoria."""
    errors = {}
    for model_key, model_path in MODEL_PATHS.items():
        if model_key in models:
            continue
        if not os.path.exists(model_path):
            errors[model_key] = f"No existe el archivo {os.path.basename(model_path)}"
            continue
        try:
            models[model_key] = joblib.load(model_path)
        except (OSError, ValueError, ImportError) as error:
            errors[model_key] = str(error)
    return errors


def get_models():
    errors = load_models()
    missing = [key for key in MODEL_PATHS if key not in models]
    if missing:
        details = "; ".join(f"{key}: {errors.get(key, 'no disponible')}" for key in missing)
        raise RuntimeError(f"Modelos no disponibles ({details}). Ejecuta train.py primero.")
    return models["rf"], models["lr"]


def get_metrics():
    df = pd.read_csv(DATA_PATH)
    X_train, X_test, y_train, y_test = train_test_split(
        df[FEATURES],
        df["Survived"],
        test_size=0.2,
        random_state=42,
        stratify=df["Survived"],
    )
    rf_model, lr_model = get_models()
    results = {}

    for key, label, model in (
        ("rf", "Random Forest", rf_model),
        ("lr", "Regresión Logística", lr_model),
    ):
        predictions = model.predict(X_test)
        results[key] = {
            "label": MODEL_LABELS[key],
            "accuracy": round(accuracy_score(y_test, predictions) * 100, 1),
            "precision": round(precision_score(y_test, predictions) * 100, 1),
            "recall": round(recall_score(y_test, predictions) * 100, 1),
            "matrix": confusion_matrix(y_test, predictions).tolist(),
        }

    return results, {
        "rows": len(df),
        "test_rows": len(X_test),
        "survivors": int(df["Survived"].sum()),
    }


@app.get("/health")
def health():
    errors = load_models()
    return jsonify({"status": "ok", "models_loaded": list(models.keys()), "errors": errors})


@app.get("/")
def dashboard():
    metrics, dataset = get_metrics()
    return render_template("index.html", metrics=metrics, dataset=dataset)


@app.post("/predict")
def predict():
    payload = request.get_json(silent=True) or request.form
    try:
        if not payload:
            raise ValueError("No se proporcionaron datos de entrada")

        sex = str(payload.get("Sex", "")).lower()
        embarked = str(payload.get("Embarked", "")).upper()
        if sex not in {"male", "female"}:
            raise ValueError("Sex debe ser 'male' o 'female'")
        if embarked not in {"C", "Q", "S"}:
            raise ValueError("Embarked debe ser 'C', 'Q' o 'S'")

        passenger = pd.DataFrame(
            [
                {
                    "Pclass": int(payload.get("Pclass", 3)),
                    "Sex": sex,
                    "Age": float(payload.get("Age", 28)),
                    "SibSp": int(payload.get("SibSp", 0)),
                    "Parch": int(payload.get("Parch", 0)),
                    "Fare": float(payload.get("Fare", 20)),
                    "Embarked": embarked,
                }
            ]
        )
        if passenger[["Pclass", "Age", "SibSp", "Parch", "Fare"]].isna().any().any():
            raise ValueError("Los valores numéricos no pueden estar vacíos")

        rf_model, lr_model = get_models()
        predictions = {
            "rf": int(rf_model.predict(passenger)[0]),
            "lr": int(lr_model.predict(passenger)[0]),
        }
        probabilities = {
            "rf": round(float(rf_model.predict_proba(passenger)[0][1]) * 100),
            "lr": round(float(lr_model.predict_proba(passenger)[0][1]) * 100),
        }
        return jsonify({"predictions": predictions, "probabilities": probabilities})
    except (TypeError, ValueError, RuntimeError) as error:
        return jsonify({"error": f"Revisa los datos introducidos: {error}"}), 400


if __name__ == "__main__":
    load_models()
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug, host="0.0.0.0", port=port)