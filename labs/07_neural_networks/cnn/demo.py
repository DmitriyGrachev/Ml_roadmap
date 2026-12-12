"""Train an 8x8 classifier, select by dev loss, optionally inspect test errors."""

import argparse
from copy import deepcopy

import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import Tensor, nn

from ..optimization.demo import cpu_trial


def data() -> tuple[Tensor, Tensor, Tensor, Tensor, Tensor]:
    digits = load_digits()
    x = torch.tensor(digits.images, dtype=torch.float32).unsqueeze(1) / 16.0
    y = torch.tensor(digits.target, dtype=torch.long)
    pool, test = train_test_split(
        range(len(y)), test_size=0.2, stratify=digits.target, random_state=19
    )
    train, dev = train_test_split(
        pool, test_size=0.25, stratify=digits.target[pool], random_state=21
    )
    return x, y, torch.tensor(train), torch.tensor(dev), torch.tensor(test)


def train(*, epochs: int = 8, learner: bool = False, final: bool = False) -> dict[str, object]:
    if epochs <= 0:
        raise ValueError("epochs must be positive")
    x, y, fit, dev, test = data()
    with cpu_trial(27):
        if learner:
            from .starter import build_classifier

            model = build_classifier(10)
        else:
            model = nn.Sequential(
                nn.Conv2d(1, 8, kernel_size=3, padding=1),
                nn.ReLU(),
                nn.MaxPool2d(2),
                nn.Flatten(),
                nn.Linear(8 * 4 * 4, 10),
            )
        opt = torch.optim.AdamW(model.parameters(), lr=0.01)
        loss = nn.CrossEntropyLoss()
        generator = torch.Generator().manual_seed(7)
        history = []
        best_loss = float("inf")
        best = None
        for epoch in range(1, epochs + 1):
            model.train()
            shuffled = fit[torch.randperm(len(fit), generator=generator)]
            for start in range(0, len(fit), 64):
                ids = shuffled[start : start + 64]
                opt.zero_grad(set_to_none=True)
                loss(model(x[ids]), y[ids]).backward()
                opt.step()
            model.eval()
            with torch.no_grad():
                logits = model(x[dev])
                ce = loss(logits, y[dev]).item()
                accuracy = (logits.argmax(1) == y[dev]).float().mean().item()
            history.append((epoch, ce, accuracy))
            if ce < best_loss:
                best = deepcopy(model.state_dict())
                best_loss = ce
        if best is None:
            raise FloatingPointError("no finite validation checkpoint")
        model.load_state_dict(best)
        report: dict[str, object] = {
            "history": history,
            "best_epoch": min(history, key=lambda row: row[1])[0],
        }
        if final:
            with torch.inference_mode():
                predicted = model(x[test]).argmax(1)
            truth = y[test]
            report["test_accuracy"] = (predicted == truth).float().mean().item()
            report["first_errors_id_true_pred"] = torch.stack((test, truth, predicted), dim=1)[
                truth != predicted
            ][:8].tolist()
            if learner:
                from .starter import confusion_counts

                report["counts"] = confusion_counts(truth, predicted, 10).tolist()
        return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--learner", action="store_true")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--epochs", type=int, default=8)
    print(train(**vars(parser.parse_args())))
