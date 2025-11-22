from pathlib import Path
import pickle
import numpy as np

MODEL_DIR = Path(__file__).parent / "saved_model"

def load_artifacts():
    with open(MODEL_DIR / "vectorizer.pkl", "rb") as f:
        vectorizer = pickle.load(f)
    with open(MODEL_DIR / "classifier.pkl", "rb") as f:
        d = pickle.load(f)
    return vectorizer, d["model"], d["mlb"]

def predict_ipcs(text, vectorizer, model, mlb, threshold=0.0):
    X = vectorizer.transform([text])
    decisions = model.decision_function(X)
    decisions = decisions[0]
    min_d, max_d = decisions.min(), decisions.max()
    if max_d - min_d == 0:
        scores = np.zeros_like(decisions)
    else:
        scores = (decisions - min_d) / (max_d - min_d)
    results = []
    classes = mlb.classes_
    for i, score in enumerate(scores):
        if score >= threshold:
            results.append({"ipc": classes[i], "score": float(score)})
    results.sort(key=lambda x: x["score"], reverse=True)
    return results
