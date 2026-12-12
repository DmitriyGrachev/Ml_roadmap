"""One pre-LN decoder block. Train and generate locally without model downloads."""

from __future__ import annotations

import argparse
import string
from collections.abc import Callable

import torch
from torch import Tensor, nn
from torch.nn import functional as F

ALPHABET = " " + string.ascii_lowercase + ":."
TRAIN = (
    "ticket: reset password.",
    "ticket: reset access.",
    "ticket: check payment.",
    "ticket: check status.",
    "order: check delivery.",
    "order: check status.",
    "order: change address.",
    "order: reset payment.",
)
DEV = ("ticket: change address.", "order: reset password.")
CONTEXT = 24


def batch(lines: tuple[str, ...]) -> tuple[Tensor, Tensor]:
    """Right pad with space, retaining lengths so padding never becomes a target."""
    ids = torch.zeros(len(lines), max(map(len, lines)), dtype=torch.long)
    for i, line in enumerate(lines):
        ids[i, : len(line)] = torch.tensor([ALPHABET.index(c) for c in line])
    return ids, torch.tensor(list(map(len, lines)))


def causal(q: Tensor, k: Tensor, v: Tensor) -> Tensor:
    scores = q @ k.transpose(-2, -1) / q.size(-1) ** 0.5
    future = torch.ones_like(scores, dtype=torch.bool).triu(diagonal=1)
    weights = scores.masked_fill(future, -torch.inf).softmax(dim=-1)
    return torch.matmul(weights, v)


class Decoder(nn.Module):
    def __init__(
        self,
        width: int = 32,
        heads: int = 4,
        attention: Callable[[Tensor, Tensor, Tensor], Tensor] = causal,
    ) -> None:
        super().__init__()
        if heads <= 0 or width <= 0 or width % heads:
            raise ValueError("width must be positive and divisible by heads")
        self.heads = heads
        self.attention = attention
        self.tokens = nn.Embedding(len(ALPHABET), width)
        self.positions = nn.Embedding(CONTEXT, width)
        self.norm1 = nn.LayerNorm(width)
        self.qkv = nn.Linear(width, 3 * width)
        self.mix = nn.Linear(width, width)
        self.norm2 = nn.LayerNorm(width)
        self.ffn = nn.Sequential(
            nn.Linear(width, width * 2), nn.GELU(), nn.Linear(width * 2, width)
        )
        self.output = nn.Sequential(nn.LayerNorm(width), nn.Linear(width, len(ALPHABET)))

    def forward(self, ids: Tensor) -> Tensor:
        b, t = ids.shape
        if not 1 <= t <= CONTEXT:
            raise ValueError("invalid context length")
        x = self.tokens(ids) + self.positions(torch.arange(t, device=ids.device))
        projected = self.qkv(self.norm1(x)).reshape(b, t, 3, self.heads, -1)
        q, k, v = projected.permute(2, 0, 3, 1, 4).unbind(0)
        attended = self.attention(q, k, v).transpose(1, 2).reshape(b, t, -1)
        x = x + self.mix(attended)
        x = x + self.ffn(self.norm2(x))
        logits: Tensor = self.output(x)
        return logits


def objective(logits: Tensor, ids: Tensor, lengths: Tensor) -> Tensor:
    labels = ids[:, 1:].clone()
    padding = torch.arange(1, ids.size(1), device=ids.device) >= lengths[:, None]
    labels[padding] = -100
    return F.cross_entropy(logits[:, :-1].transpose(1, 2), labels)


def train(
    steps: int = 60, *, learner: bool = False, window: int = 6
) -> tuple[Decoder, float, float]:
    """Single fixed full-batch run. No selection using dev."""
    loss_fn = objective
    attention = causal
    if learner:
        from .starter import next_token_loss, window_attention

        def attention(q: Tensor, k: Tensor, v: Tensor) -> Tensor:
            return window_attention(q, k, v, window)

        loss_fn = next_token_loss
    with torch.random.fork_rng(devices=[]):
        torch.default_generator.manual_seed(19)
        model = Decoder(attention=attention)
        optimizer = torch.optim.AdamW(model.parameters(), lr=0.01)
        tokens, lengths = batch(TRAIN)
        with torch.no_grad():
            initial = float(objective(model(tokens), tokens, lengths))
        for _ in range(steps):
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(tokens), tokens, lengths)
            torch.autograd.backward(loss)
            optimizer.step()
        model.eval()
        with torch.no_grad():
            final = float(objective(model(tokens), tokens, lengths))
        return model, initial, final


@torch.inference_mode()
def generate(model: Decoder, text: str, limit: int = 24) -> str:
    if not text or limit < 0:
        raise ValueError("provide a prefix and a nonnegative limit")
    for _ in range(limit):
        ids, _ = batch((text[-CONTEXT:],))
        index = int(model(ids)[0, -1].argmax())
        text += ALPHABET[index]
        if text.endswith("."):
            break
    return text


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--learner", action="store_true")
    parser.add_argument("--window", type=int)
    args = parser.parse_args()
    if args.window is not None and (not args.learner or args.window <= 0):
        parser.error("--window needs --learner and a positive integer")
    torch.set_num_threads(1)
    model, before, after = train(learner=args.learner, window=args.window or 6)
    x, lengths = batch(DEV)
    with torch.inference_mode():
        dev = float(objective(model(x), x, lengths))
    print(f"train NLL {before:.4f} -> {after:.4f} | dev NLL {dev:.4f}")
    for prompt in ("ticket: ", "order: reset "):
        print(generate(model, prompt))


if __name__ == "__main__":
    main()
