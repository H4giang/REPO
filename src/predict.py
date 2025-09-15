# src/predict.py
import joblib
from .feature_extractor import extract_features_from_path

def load_model(path="models/model_v1.pkl"):
    d = joblib.load(path)
    return d["model"], d["features"]

def predict_file(path, model_path="models/model_v1.pkl"):
    model, features = load_model(model_path)
    f = extract_features_from_path(path)
    X = [f.get(col, 0) for col in features]
    prob = model.predict_proba([X])[0,1]
    pred = int(prob > 0.5)
    return {"pred": pred, "prob": float(prob)}

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python -m src.predict path/to/file")
    else:
        print(predict_file(sys.argv[1]))
