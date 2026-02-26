import os
import pickle

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

FEATURE_PATH = os.path.join(BASE_DIR, "models", "feature_importance.pkl")

def load_feature_importance():
    if not os.path.exists(FEATURE_PATH):
        return None

    with open(FEATURE_PATH, "rb") as f:
        return pickle.load(f)
