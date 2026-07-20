"""
train_model.py
----------------
Trains an advanced intent-classification model for the Student Assistance AI system.

Pipeline:
    raw text -> preprocess() -> N-gram TF-IDF Vectorization -> Logistic Regression Classifier

Saves the trained vectorizer, classifier, and intents dataset into 'model.pkl'.
"""

import json
import pickle
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

from preprocess import preprocess


def load_training_data(path="intents.json"):
    """Load intent training data and preprocess all pattern phrases."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    texts, labels = [], []
    for intent in data["intents"]:
        tag = intent["tag"]
        if tag == "fallback":
            continue  # fallback has no patterns; handled via confidence threshold
        for pattern in intent["patterns"]:
            cleaned = preprocess(pattern)
            if cleaned.strip():
                texts.append(cleaned)
                labels.append(tag)
            else:
                # Keep raw token if preprocess removed everything
                texts.append(pattern.lower())
                labels.append(tag)

    return texts, labels, data


def train():
    print("Loading training dataset from intents.json...")
    texts, labels, data = load_training_data()
    print(f"Total training samples: {len(texts)} across {len(set(labels))} active intents.")

    # Upgraded TF-IDF vectorizer with unigrams + bigrams and sublinear scaling
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=1
    )
    X = vectorizer.fit_transform(texts)
    y = labels

    # Perform stratified split for model evaluation
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42, stratify=y
    )

    clf_eval = LogisticRegression(C=2.0, max_iter=1000, solver="lbfgs")
    clf_eval.fit(X_train, y_train)

    preds = clf_eval.predict(X_test)
    acc = accuracy_score(y_test, preds)
    print(f"\n[Validation Result] Held-out accuracy: {acc * 100:.1f}%")
    print(classification_report(y_test, preds, zero_division=0))

    # Fit classifier on full dataset for maximum deployment accuracy
    clf_full = LogisticRegression(C=2.0, max_iter=1000, solver="lbfgs")
    clf_full.fit(X, y)

    model_payload = {
        "vectorizer": vectorizer,
        "classifier": clf_full,
        "intents_data": data,
        "accuracy": round(float(acc), 4),
        "total_patterns": len(texts),
        "intents_count": len(set(labels)),
    }

    with open("model.pkl", "wb") as f:
        pickle.dump(model_payload, f)

    print("Model training complete! Artifact saved to model.pkl")
    return model_payload


if __name__ == "__main__":
    train()
