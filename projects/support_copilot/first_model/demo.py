"""Fit a small ticket classifier on the CPU. No downloads or external accounts."""

from __future__ import annotations

import argparse

from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

LABELS = ("create_account", "delete_account", "edit_account", "switch_account")
TRAIN = (
    (
        "create a new account",
        "open a second profile",
        "where can I register",
        "I want to sign up",
        "create my first user",
        "how do I get started",
    ),
    (
        "close my account",
        "remove my profile",
        "permanently delete my account",
        "I want to erase my user",
        "request account deletion",
        "delete all my data",
    ),
    (
        "edit my name",
        "change the email on my profile",
        "correct a typo in my name",
        "update profile details",
        "where can I edit my account",
        "replace my email",
    ),
    (
        "switch to my other account",
        "go back to my work profile",
        "choose another user",
        "switch between profiles",
        "use a different account",
        "select my personal profile",
    ),
)
DEV = (
    ("can I sign up today", 0),
    ("open a new account for me", 0),
    ("I want to delete my profile", 1),
    ("please close this account", 1),
    ("update my email please", 2),
    ("my name has a typo", 2),
    ("switch from my personal login to work", 3),
    ("use my other profile", 3),
    ("how do I change accounts", 3),
    ("remove the typo from my email", 2),
)


def fit(train: tuple[tuple[str, ...], ...] = TRAIN) -> Pipeline:
    texts = [text for group in train for text in group]
    target = [i for i, group in enumerate(train) for _ in group]
    model = Pipeline(
        [
            ("words", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
            ("router", LogisticRegression(max_iter=300, random_state=17)),
        ]
    )
    model.fit(texts, target)
    return model


def classify(model: Pipeline, text: str) -> tuple[str, float]:
    scores = model.predict_proba([text])[0]
    best = int(scores.argmax())
    return LABELS[int(model.classes_[best])], float(scores[best])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", default="I need a refund")
    parser.add_argument("--student", action="store_true", help="use your mistake counter")
    args = parser.parse_args()
    model = fit()
    train_labels = [i for i, group in enumerate(TRAIN) for _ in group]
    dummy = DummyClassifier(strategy="most_frequent").fit([[0]] * len(train_labels), train_labels)
    actual = [LABELS[i] for _, i in DEV]
    guesses = [classify(model, text)[0] for text, _ in DEV]
    reference = [LABELS[i] for i in dummy.predict([[0]] * len(DEV))]
    for (text, _), truth, guess in zip(DEV, actual, guesses, strict=True):
        print(f"{'ok' if truth == guess else '!!'} {text} | gold={truth} | guess={guess}")
    for method, predicted in (("constant", reference), ("TF-IDF", guesses)):
        if args.student:
            from .starter import mistake_count

            errors = mistake_count(actual, predicted)
            print(f"{method} | mistakes={errors}")
        else:
            hits = sum(a == b for a, b in zip(actual, predicted, strict=True))
            print(f"{method} | correct={hits}/{len(DEV)}")
    label, score = classify(model, args.text)
    print(f"{args.text!r} -> {label}, model score={score:.3f} (preview only)")


if __name__ == "__main__":
    main()
