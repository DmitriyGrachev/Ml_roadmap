"""Two student boundaries. Read the model and HTTP contracts in README first."""

from pathlib import Path
from typing import Any


def load_predictor(checkpoint: Path) -> tuple[Any, Any]:
    """Return (CPU classifier in eval mode, local tokenizer) for the four account intents."""
    raise NotImplementedError("Load a verified local checkpoint and validate the label mapping")


def predict_intent(model: Any, tokenizer: Any, text: str, *, max_length: int) -> tuple[int, float]:
    """Return (label index, max softmax probability) for one nonempty raw request."""
    raise NotImplementedError("Normalize, tokenize, infer and map one account request")
