"""A small extractive preview. No account is ever changed or contacted."""

from .contracts import ARTICLES
from .first_model.demo import classify, fit


def main() -> None:
    model = fit()
    for question in ("switch to my other account", "delete my account", "I want a refund"):
        intent, score = classify(model, question)
        print(f"\n{question} | {intent} | {score:.3f}")
        if intent == "delete_account" or score < 0.35:
            print("Operator review")
            continue
        for article in ARTICLES:
            if article.intent == intent and article.current and article.public:
                print(f"Operator draft [{article.key}] {article.body}")
                break


if __name__ == "__main__":
    main()
