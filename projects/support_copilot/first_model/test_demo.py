from .demo import DEV, LABELS, TRAIN, classify, fit


def test_training_and_dev_inputs_are_distinct() -> None:
    training = [row for group in TRAIN for row in group]
    assert len(training) == len(set(training)) == 24
    assert set(training).isdisjoint(text for text, _ in DEV)
    assert set(range(len(LABELS))) == {label for _, label in DEV}


def test_router_predicts_four_intents_and_exposes_uncertainty() -> None:
    model = fit()
    for i, text in enumerate(
        ("create a new account", "delete my account", "edit my name", "switch between profiles")
    ):
        name, probability = classify(model, text)
        assert name == LABELS[i]
        assert 0.25 < probability <= 1.0
    assert len(model.predict_proba(["unseen"])[0]) == 4
