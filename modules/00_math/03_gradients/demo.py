"""Check a single squared-error update for one observation."""


def point_loss(w: float, b: float) -> float:
    return float((2 * w + b - 5) ** 2)


def trace(rate: float) -> dict[str, float]:
    w, b = 1.0, 1.0
    error = 2 * w + b - 5
    dw, db = 2 * error * 2, 2 * error
    h = 1e-5
    return {
        "before": point_loss(w, b),
        "dw": dw,
        "db": db,
        "numerical_dw": (point_loss(w + h, b) - point_loss(w - h, b)) / (2 * h),
        "numerical_db": (point_loss(w, b + h) - point_loss(w, b - h)) / (2 * h),
        "after": point_loss(w - rate * dw, b - rate * db),
    }


if __name__ == "__main__":
    for eta in (0.05, 0.1, 0.5):
        print("learning rate", eta, trace(eta))
