"""sLDA multiclass e ricerca di tmax con le partizioni del §7.6."""

from dataclasses import dataclass

import numpy as np
from scipy.linalg import solve
from sklearn.model_selection import StratifiedKFold


PHONEMES = ("/sh/", "/ee/", "/oo/", "/p/", "/ar/")
CLASSES = np.arange(1, len(PHONEMES) + 1)
SHRINKAGE = 0.1


@dataclass
class Peak:
    accuracy: float
    time_s: float
    features: np.ndarray
    labels: np.ndarray
    predicted: np.ndarray


def make_folds(labels: np.ndarray, seed: int):
    """Genera cinque fold stratificati Python sui trial dello stesso soggetto."""
    return list(StratifiedKFold(n_splits=5, shuffle=True, random_state=seed).split(labels, labels))


def predict(train: np.ndarray, labels: np.ndarray, test: np.ndarray) -> np.ndarray:
    """Valuta il fold con sLDA Python, shrinkage fisso e prior empiriche.

    `lda_train.m` usa QIS. Qui la stima del modello resta quella Python,
    con standardizzazione appresa sui soli trial di training.
    """
    center = train.mean(axis=0)
    scale = train.std(axis=0)
    scale[scale == 0] = 1
    train = (train - center) / scale
    test = (test - center) / scale

    means = np.stack([train[labels == phoneme].mean(axis=0) for phoneme in CLASSES])
    residuals = train - means[labels - 1]
    diagonal = SHRINKAGE * np.mean(residuals**2)
    residuals *= np.sqrt((1 - SHRINKAGE) / len(train))

    if train.shape[1] > len(train):
        # Identità di Woodbury: stesso sistema regolarizzato nello spazio dei trial.
        covariance = residuals @ residuals.T
        covariance.flat[:: len(train) + 1] += diagonal
        projected = solve(covariance, residuals @ means.T, assume_a="pos", check_finite=False)
        weights = (means.T - residuals.T @ projected) / diagonal
    else:
        covariance = residuals.T @ residuals
        covariance.flat[:: train.shape[1] + 1] += diagonal
        weights = solve(covariance, means.T, assume_a="pos", check_finite=False)

    log_priors = np.log(np.bincount(labels)[1:] / len(train))
    scores = test @ weights - 0.5 * (means * weights.T).sum(axis=1) + log_priors
    return CLASSES[scores.argmax(axis=1)]


def scan_windows(windows, labels, folds, origin_s, fs, win, end_samples) -> Peak:
    """Classifica le finestre fornite e misura il centro fra i due estremi inclusi.

    `end_samples` contiene gli indici finali da zero. Il miglior risultato
    usa la media delle accuracy dei fold e, a parità, la prima finestra.
    """
    best = None
    for end, window in zip(end_samples, windows, strict=True):
        features = window.reshape(len(labels), -1)
        if not np.isfinite(features).all():
            raise ValueError(f"Feature non finite nella finestra che termina al campione {end + 1}")
        predicted = np.empty_like(labels)
        fold_accuracy = []
        for train, test in folds:
            predicted[test] = predict(features[train], labels[train], features[test])
            fold_accuracy.append(np.mean(predicted[test] == labels[test]))
        accuracy = float(np.mean(fold_accuracy))
        if best is None or accuracy > best.accuracy:
            center_s = origin_s + (end - win / 2) / fs
            best = Peak(accuracy, center_s, features.copy(), labels, predicted)
    if best is None:
        raise ValueError("Nessuna finestra completa da classificare")
    return best
