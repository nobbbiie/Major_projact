import os
import joblib
import pandas as pd

MODEL_PATH = "quiz_level_model.pkl"


def load_model(model_path: str = MODEL_PATH):
    """Load the trained model from disk and do some basic sanity checks."""
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")

    size_bytes = os.path.getsize(model_path)
    if size_bytes < 1000:
        # very small file usually means it's corrupted / not a real model
        raise IOError(
            f"Model file seems too small ({size_bytes} bytes). "
            "Make sure you ran train_level_model.py successfully."
        )

    print(f"Loading model from {model_path} (size: {size_bytes} bytes)...")
    model = joblib.load(model_path)
    return model


def predict_user_level(model, domain: str, quiz_answers: dict) -> int:
    """
    Predict the user's level based on domain and quiz answers.

    Parameters
    ----------
    model:
        The trained scikit-learn Pipeline loaded from disk.
    domain: str
        e.g. "web_dev", "data_science", "ai_ml"
    quiz_answers: dict
        Dictionary with keys 'q1'..'q5', values as ints.

    Returns
    -------
    int
        Predicted level class (0, 1, 2, or 3).
    """
    required_keys = ["q1", "q2", "q3", "q4", "q5"]
    missing = [k for k in required_keys if k not in quiz_answers]
    if missing:
        raise ValueError(f"Missing quiz answers for keys: {missing}")

    row = {
        "domain": domain,
        "q1": quiz_answers["q1"],
        "q2": quiz_answers["q2"],
        "q3": quiz_answers["q3"],
        "q4": quiz_answers["q4"],
        "q5": quiz_answers["q5"],
    }

    df = pd.DataFrame([row])
    level = int(model.predict(df)[0])
    return level


if __name__ == "__main__":
    # Load model
    model = load_model()

    # Example: user interested in data science
    domain = "data_science"
    quiz_answers = {
        "q1": 3,  # rating 1-5
        "q2": 4,
        "q3": 1,  # yes/no as 1/0
        "q4": 1,
        "q5": 0,
    }

    level = predict_user_level(model, domain, quiz_answers)
    print(f"Predicted level for domain '{domain}': {level}")
