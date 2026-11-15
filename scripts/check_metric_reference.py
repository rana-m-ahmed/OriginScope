"""Optional QA only: compare ranking metrics with installed scikit-learn; never an accuracy experiment."""

import json
import random

from sklearn import __version__
from sklearn.metrics import roc_auc_score

from services.worker.benchmarks.metrics import auc_and_pauc


def main():
    rng, largest = random.Random(1729), 0.0
    for _ in range(250):
        labels = [0, 1] + [rng.randrange(2) for _ in range(rng.randrange(2, 100))]
        scores = [rng.randrange(11) / 10 for _ in labels]
        actual = auc_and_pauc(
            [{"label": label, "sigmoid_score": score} for label, score in zip(labels, scores, strict=True)]
        )
        expected = (roc_auc_score(labels, scores), roc_auc_score(labels, scores, max_fpr=0.05))
        largest = max(largest, *(abs(a - b) for a, b in zip(actual, expected, strict=True)))
    assert largest <= 1e-12, largest
    print(
        json.dumps(
            {
                "status": "REFERENCE_PARITY_PASSED",
                "cases": 250,
                "seed": 1729,
                "sklearn_version": __version__,
                "max_absolute_error": largest,
                "scope": "AUROC and standardized pAUC arithmetic on generated score/label arrays including ties. No images, model accuracy, thresholds, or independent dataset validation.",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
