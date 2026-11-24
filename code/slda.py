"""sLDA dei sorgenti MATLAB e ricerca di tmax con le partizioni del §7.6."""

from dataclasses import dataclass

import numpy as np
from shrinkage.nonlinear import nonlinear_shrinkage
from sklearn.base import BaseEstimator
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import StratifiedKFold


PHONEMES = ("/sh/", "/ee/", "/oo/", "/p/", "/ar/")
CLASSES = np.arange(1, len(PHONEMES) + 1)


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


class MatlabQIS(BaseEstimator):
    """Stima QIS(Y, 0) per fonema con il peso di pooling di lda_train.m."""

    def __init__(self, n_trials: int, n_classes: int) -> None:
        self.n_trials = n_trials
        self.n_classes = n_classes

    def fit(self, values: np.ndarray, y=None) -> "MatlabQIS":
        n_class_trials = len(values)
        # La LDA applica poi il prior uniforme 1 / n_classes.
        pooling_factor = self.n_classes * (n_class_trials - 1) / (self.n_trials - self.n_classes)
        self.covariance_ = pooling_factor * nonlinear_shrinkage(values, k=0)
        return self


def _fit(train: np.ndarray, labels: np.ndarray) -> LinearDiscriminantAnalysis:
    """Addestra la sLDA con QIS per fonema e prior uguali."""
    n_classes = np.unique(labels).size
    model = LinearDiscriminantAnalysis(
        solver="lsqr",
        priors=np.full(n_classes, 1 / n_classes),
        covariance_estimator=MatlabQIS(len(train), n_classes),
    )
    return model.fit(train, labels)


def predict(train: np.ndarray, labels: np.ndarray, test: np.ndarray) -> np.ndarray:
    """Classifica le feature del fold sulla loro scala con prior di classe uguali."""
    return _fit(train, labels).predict(test)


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
