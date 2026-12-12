"""Check three predictions against four observed outcomes, in natural log units."""

from math import log


def total_loss(q: float) -> float:
    """One event and three non-events, always with the same predicted probability."""
    return -log(q) - 3 * log(1 - q)


def examples() -> list[tuple[float, float, float, float]]:
    rows = []
    for q in (0.1, 0.25, 0.5):
        likelihood = q * (1 - q) ** 3
        avg_loss = total_loss(q) / 4
        excess = avg_loss - total_loss(0.25) / 4
        rows.append((q, likelihood, avg_loss, excess))
    return rows


if __name__ == "__main__":
    print("q      likelihood    mean_loss    excess")
    for row in examples():
        print("  ".join(f"{n:.6f}" for n in row))
