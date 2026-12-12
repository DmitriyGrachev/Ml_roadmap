"""Measure persistent tensor storage, prediction quality and warmed CPU latency."""

from __future__ import annotations

import argparse
from copy import deepcopy
from importlib import import_module
from statistics import median
from time import perf_counter_ns

import torch
from torch import Tensor, nn
from torch.nn import functional as F

lm = import_module("..01_causal_lm.demo", __package__)


def quantize_global(weight: Tensor) -> tuple[Tensor, Tensor]:
    """A single symmetric scale for the entire matrix."""
    peak = weight.abs().max()
    scale = peak / 127 if peak > 0 else weight.new_ones(())
    return (weight / scale).round().clamp(-127, 127).to(torch.int8), scale


class StoredLinear(nn.Module):
    """Integer weight buffer, FP32 bias and FP32 matmul after reconstruction."""

    codes: Tensor
    scale: Tensor
    bias: Tensor | None

    def __init__(self, layer: nn.Linear, *, per_row: bool) -> None:
        super().__init__()
        encode = (
            import_module(".starter", __package__).quantize_rows if per_row else quantize_global
        )
        codes, scale = encode(layer.weight.detach())
        self.register_buffer("codes", codes)
        self.register_buffer("scale", scale)
        self.register_buffer("bias", layer.bias.detach() if layer.bias is not None else None)

    def forward(self, x: Tensor) -> Tensor:
        return F.linear(x, self.codes.float() * self.scale, self.bias)


def compress(model: nn.Module, *, per_row: bool = False) -> nn.Module:
    """Replace every independent linear layer in a copy of the demo model."""
    result = deepcopy(model).eval()
    for path, layer in list(result.named_modules()):
        if isinstance(layer, nn.Linear):
            result.set_submodule(path, StoredLinear(layer, per_row=per_row))
    return result


def bytes_used(model: nn.Module) -> int:
    """Logical tensor bytes in this model's state, which has no tied weights."""
    return sum(t.numel() * t.element_size() for t in model.state_dict().values())


@torch.inference_mode()
def latency(model: nn.Module, x: Tensor) -> float:
    measurements = []
    for _ in range(5):
        model(x)
    for _ in range(31):
        start = perf_counter_ns()
        model(x)
        measurements.append(perf_counter_ns() - start)
    return median(measurements) / 1e6


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--learner", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    original, _, _ = lm.train()
    models = {"fp32": original, "int8-global": compress(original)}
    if args.learner:
        models["int8-row"] = compress(original, per_row=True)
    x, lengths = lm.batch(lm.DEV)
    print(f"CPU threads=1 | input={tuple(x.shape)} | valid targets={int((lengths - 1).sum())}")
    with torch.inference_mode():
        baseline = original(x)
        for label, model in models.items():
            logits = model(x)
            nll = float(lm.objective(logits, x, lengths))
            print(
                f"{label:12} state={bytes_used(model)} B | NLL={nll:.5f} | "
                f"median={latency(model, x):.4f} ms/batch"
            )
            if args.learner:
                targets = x[:, 1:].clone()
                targets[torch.arange(1, x.size(1)) >= lengths[:, None]] = -100
                compare = import_module(".starter", __package__).compare_outputs
                print(compare(baseline[:, :-1], logits[:, :-1], targets))


if __name__ == "__main__":
    main()
