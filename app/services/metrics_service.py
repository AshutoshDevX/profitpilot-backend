import pickle
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
METRICS_PATH = os.path.join(BASE_DIR, "models", "model_metrics.pkl")

def load_model_metrics():
    if not os.path.exists(METRICS_PATH):
        return None

    with open(METRICS_PATH, "rb") as f:
        return pickle.load(f)
