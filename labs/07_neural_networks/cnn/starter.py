"""Build a convolutional classifier and account for every prediction."""

from torch import Tensor, nn


def build_classifier(classes: int) -> nn.Module:
    """Map a float32 batch [N, 1, 8, 8] to unnormalized logits [N, classes]."""
    raise NotImplementedError("Build the two-stage CNN specified in README")


def confusion_counts(truth: Tensor, prediction: Tensor, classes: int) -> Tensor:
    """Rows are actual classes. Columns are predicted classes. Preserve absent classes."""
    raise NotImplementedError("Validate labels and aggregate integer counts")
