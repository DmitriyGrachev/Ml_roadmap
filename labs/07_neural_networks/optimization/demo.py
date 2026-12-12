"""One-factor-at-a-time CPU comparison on fixed noisy two-moons data."""

from collections.abc import Iterator
from contextlib import contextmanager

import torch
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch import Tensor, nn


@contextmanager
def cpu_trial(seed: int) -> Iterator[None]:
    threads = torch.get_num_threads()
    with torch.random.fork_rng(devices=[]):
        torch.set_num_threads(1)
        torch.default_generator.manual_seed(seed)
        try:
            yield
        finally:
            torch.set_num_threads(threads)


def data() -> tuple[Tensor, Tensor, Tensor, Tensor]:
    x, y = make_moons(n_samples=400, noise=0.25, random_state=8)
    a, b, c, d = train_test_split(x, y, stratify=y, test_size=0.2, random_state=31)
    scaler = StandardScaler().fit(a)
    return (
        torch.tensor(scaler.transform(a), dtype=torch.float32),
        torch.tensor(c),
        torch.tensor(scaler.transform(b), dtype=torch.float32),
        torch.tensor(d),
    )


def network(layer: str) -> nn.Sequential:
    options = {"none": nn.Identity(), "batch": nn.BatchNorm1d(16), "layer": nn.LayerNorm(16)}
    dropout = 0.3 if layer == "dropout" else 0.0
    norm = options["none" if layer == "dropout" else layer]
    return nn.Sequential(nn.Linear(2, 16), norm, nn.ReLU(), nn.Dropout(dropout), nn.Linear(16, 2))


def trial(
    name: str, layer: str = "none", *, seed: int = 17, epochs: int = 16, lr: float = 0.01
) -> tuple[float, float, int]:
    x, y, dev_x, dev_y = data()
    with cpu_trial(seed):
        model = network(layer)
        optimizers = {
            "SGD": torch.optim.SGD,
            "Momentum": torch.optim.SGD,
            "Adam": torch.optim.Adam,
            "AdamW": torch.optim.AdamW,
        }
        options = {"momentum": 0.9} if name == "Momentum" else {}
        opt = optimizers[name](model.parameters(), lr=lr, weight_decay=0.01, **options)
        order = torch.Generator().manual_seed(seed + 1)
        loss = nn.CrossEntropyLoss()
        steps = 0
        for _ in range(epochs):
            model.train()
            shuffled = torch.randperm(len(x), generator=order)
            for start in range(0, len(x), 32):
                ids = shuffled[start : start + 32]
                opt.zero_grad(set_to_none=True)
                loss(model(x[ids]), y[ids]).backward()
                opt.step()
                steps += 1
        model.eval()
        with torch.no_grad():
            logits = model(dev_x)
            return (
                loss(logits, dev_y).item(),
                (logits.argmax(1) == dev_y).float().mean().item(),
                steps,
            )


if __name__ == "__main__":
    print("optimizer layer dev_CE dev_acc updates")
    for algorithm, layer_name in [
        ("SGD", "none"),
        ("Momentum", "none"),
        ("Adam", "none"),
        ("AdamW", "none"),
        ("AdamW", "dropout"),
        ("AdamW", "batch"),
        ("AdamW", "layer"),
    ]:
        ce, acc, updates = trial(algorithm, layer_name)
        print(f"{algorithm:10} {layer_name:8} {ce:.4f} {acc:.3f} {updates}")
