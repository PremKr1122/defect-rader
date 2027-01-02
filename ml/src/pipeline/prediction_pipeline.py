import sys
import joblib

MODEL_PATH = "ml/models/sentiment.joblib"


def is_complaint(texts):
    model = joblib.load(MODEL_PATH)
    return [bool(p) for p in model.predict(texts)]


if __name__ == "__main__":
    print(is_complaint(sys.argv[1:] or ["It leaks badly", "Works great"]))
