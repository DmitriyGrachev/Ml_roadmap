"""One real CPU trajectory on invented shapes. No test split, cache or network."""

from __future__ import annotations

import json
from importlib import import_module
from typing import Any


def run_demo() -> list[dict[str, Any]]:
    import torch

    example = import_module("labs.02_huggingface_models.example")
    model, tokenizer = example.make_local_components(num_labels=2)
    texts = [
        f"{color} {shape}"
        for color in ("red", "blue")
        for shape in ("circle", "square", "triangle", "small square", "large circle")
    ]
    dev = ["small red triangle", "large blue triangle", "small blue circle", "large red square"]
    validation = tokenizer(dev, padding=True, return_tensors="pt")
    labels = torch.tensor([0, 1, 1, 0])
    generator = torch.Generator().manual_seed(7)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003)
    seen: list[int] = []
    trace = []
    step = 0
    for _ in range(2):
        order = torch.randperm(len(texts), generator=generator).tolist()
        for start in range(0, len(order), 4):
            ids = order[start : start + 4]
            model.train()
            batch = tokenizer([texts[i] for i in ids], padding=True, return_tensors="pt")
            optimizer.zero_grad(set_to_none=True)
            loss = model(**batch, labels=torch.tensor([i // 5 for i in ids])).loss
            loss.backward()
            optimizer.step()
            seen.extend(ids)
            step += 1
            if step in (2, 3, 6):
                model.eval()
                with torch.inference_mode():
                    scores = model(**validation, labels=labels)
                    hits = (scores.logits.argmax(dim=-1) == labels).sum().item()
                trace.append(
                    {
                        "step": step,
                        "visits": len(seen),
                        "distinct": len(set(seen)),
                        "validation_accuracy": hits / len(dev),
                        "validation_loss": scores.loss.item(),
                    }
                )
    return trace


if __name__ == "__main__":
    import torch

    torch.set_num_threads(1)
    print(json.dumps(run_demo(), indent=2))
