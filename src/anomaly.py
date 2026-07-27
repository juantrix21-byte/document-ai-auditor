from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


FEATURES = ["total", "line_count", "average_price", "tax_ratio", "maximum_quantity"]


@dataclass(frozen=True)
class AnomalyResult:
    score: float
    is_anomaly: bool
    features: dict[str, float]


def synthetic_reference(seed: int = 41, rows: int = 2500) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    line_count = rng.integers(1, 18, size=rows)
    average_price = np.maximum(2, rng.lognormal(mean=3.2, sigma=0.65, size=rows))
    maximum_quantity = np.maximum(1, rng.lognormal(mean=2.0, sigma=0.55, size=rows))
    subtotal = line_count * average_price * rng.uniform(1.2, 5.5, size=rows)
    tax_ratio = np.clip(rng.normal(0.18, 0.008, size=rows), 0.12, 0.24)
    total = subtotal * (1 + tax_ratio)
    return pd.DataFrame(
        {
            "total": total,
            "line_count": line_count,
            "average_price": average_price,
            "tax_ratio": tax_ratio,
            "maximum_quantity": maximum_quantity,
        }
    )


def document_features(document: dict) -> dict[str, float]:
    lines = document.get("lines") or []
    prices = [
        float(line["unit_price"])
        for line in lines
        if line.get("unit_price") is not None
    ]
    quantities = [
        float(line["quantity"])
        for line in lines
        if line.get("quantity") is not None
    ]
    subtotal = float(document.get("subtotal") or 0)
    tax = float(document.get("tax") or 0)
    return {
        "total": float(document.get("total") or 0),
        "line_count": float(len(lines)),
        "average_price": float(np.mean(prices)) if prices else 0.0,
        "tax_ratio": tax / subtotal if subtotal > 0 else 0.0,
        "maximum_quantity": max(quantities) if quantities else 0.0,
    }


def assess_anomaly(document: dict, seed: int = 41) -> AnomalyResult:
    reference = synthetic_reference(seed=seed)
    model = IsolationForest(
        n_estimators=160,
        contamination=0.04,
        random_state=seed,
    )
    model.fit(reference[FEATURES])
    features = document_features(document)
    frame = pd.DataFrame([features], columns=FEATURES)
    raw_score = float(model.decision_function(frame)[0])
    prediction = int(model.predict(frame)[0])
    normalized_risk = float(1 / (1 + np.exp(raw_score * 16)))
    return AnomalyResult(
        score=round(normalized_risk, 4),
        is_anomaly=prediction == -1,
        features=features,
    )

