# Optional classic ML pipeline (TF-IDF + LinearSVC) for supervised category classification.
# Provide a CSV with columns: 'text', 'label'
import os, joblib, pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report

DATA = os.environ.get("TRAIN_CSV", "data/training.csv")
OUT_DIR = os.environ.get("OUT_DIR", "models/classic")

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    df = pd.read_csv(DATA)
    df = df.dropna(subset=["text", "label"])
    X_train, X_test, y_train, y_test = train_test_split(df["text"], df["label"], test_size=0.2, random_state=42, stratify=df["label"])
    pipe = Pipeline([
        ("tfidf", TfidfVectorizer(min_df=2, ngram_range=(1,2))),
        ("clf", LinearSVC())
    ])
    pipe.fit(X_train, y_train)
    preds = pipe.predict(X_test)
    print(classification_report(y_test, preds))
    joblib.dump(pipe, os.path.join(OUT_DIR, "classifier.joblib"))
    print(f"Saved model to {OUT_DIR}/classifier.joblib")

if __name__ == "__main__":
    main()
