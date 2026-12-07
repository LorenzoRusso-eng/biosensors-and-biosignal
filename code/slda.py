"""sLDA, proiezioni discriminanti e valutazione delle finestre con fold per trial."""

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


@dataclass
class AllWindowsResult:
    """Predizioni fuori campione con assi trial × finestra."""

    labels: np.ndarray
    predicted: np.ndarray
    fold_by_trial: np.ndarray
    centers_s: np.ndarray

    @property
    def accuracy(self) -> float:
        """Frazione di finestre di test classificate correttamente."""
        return float(np.mean(self.predicted == self.labels[:, None]))


@dataclass
class NestedTmaxResult:
    """Una predizione per trial e una finestra selezionata per fold esterno."""

    labels: np.ndarray
    predicted: np.ndarray
    fold_by_trial: np.ndarray
    tmax_s: np.ndarray
    inner_accuracies: np.ndarray
    test_accuracies: np.ndarray

    @property
    def accuracy(self) -> float:
        """Media delle accuracy dei fold esterni."""
        return float(np.mean(self.test_accuracies))


def make_folds(labels: np.ndarray, seed: int, *, n_splits: int = 5):
    """Genera fold stratificati sui trial dello stesso soggetto."""
    return list(
        StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed).split(labels, labels)
    )


def _reference_qis(values: np.ndarray) -> np.ndarray:
    """Usa la SVD se il prodotto Y'Y perde un autovalore positivo."""
    with np.errstate(divide="ignore", invalid="ignore"):
        covariance = nonlinear_shrinkage(values, k=0)
    if np.isfinite(covariance).all():
        return covariance

    full_basis = values.shape[0] < values.shape[1]
    _, singular_values, directions = np.linalg.svd(values, full_matrices=full_basis)
    spectral_values = np.zeros_like(values)
    np.fill_diagonal(spectral_values, singular_values)
    spectral_covariance = nonlinear_shrinkage(spectral_values, k=0)
    return directions.T @ spectral_covariance @ directions


def _qis_covariance(values: np.ndarray) -> np.ndarray:
    """Calcola QIS(Y, 0) con SVD ridotta quando le feature superano le righe."""
    n_trials, n_features = values.shape
    if not 0 < n_trials < n_features:
        return _reference_qis(values)

    _, singular_values, directions = np.linalg.svd(values, full_matrices=False)
    if singular_values[-1] <= 1e-4 * singular_values[0]:
        # Mantiene il calcolo di riferimento per gli spettri quasi singolari.
        return _reference_qis(values)

    eigenvalues = singular_values**2 / n_trials
    inverse = 1 / eigenvalues
    ratio = n_features / n_trials
    bandwidth = (1 / ratio**2)**0.35 / n_features**0.35
    columns = inverse[:, None]
    differences = columns - inverse
    denominator = differences**2 + (columns * bandwidth)**2
    theta = np.mean(columns * differences / denominator, axis=0)
    htheta = np.mean(bandwidth * columns**2 / denominator, axis=0)

    null_eigenvalue = 1 / ((ratio - 1) * inverse.mean())
    shrunk = 1 / (inverse * (theta**2 + htheta**2))
    trace_scale = eigenvalues.sum() / ((n_features - n_trials) * null_eigenvalue + shrunk.sum())

    # Le direzioni omesse dalla SVD condividono lo stesso autovalore QIS.
    covariance = (directions.T * (trace_scale * (shrunk - null_eigenvalue))) @ directions
    covariance.flat[::n_features + 1] += trace_scale * null_eigenvalue
    return covariance


class MatlabQIS(BaseEstimator):
    """Stima QIS(Y, 0) per fonema con il peso di pooling di lda_train.m."""

    def __init__(self, n_trials: int, n_classes: int) -> None:
        self.n_trials = n_trials
        self.n_classes = n_classes

    def fit(self, values: np.ndarray, y=None) -> "MatlabQIS":
        n_class_trials = len(values)
        # La LDA applica poi il prior uniforme 1 / n_classes.
        pooling_factor = self.n_classes * (n_class_trials - 1) / (self.n_trials - self.n_classes)
        self.covariance_ = pooling_factor * _qis_covariance(values)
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


def slda_latents(
    train: np.ndarray, labels: np.ndarray, test: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Proietta train e test nello spazio discriminante dei cinque fonemi."""
    model = _fit(train, labels)
    contrasts = model.coef_[1:] - model.coef_[0]
    _, singular_values, axes = np.linalg.svd(contrasts, full_matrices=False)
    tolerance = (
        singular_values[0] * max(contrasts.shape) * np.finfo(singular_values.dtype).eps
    )
    projection = axes[singular_values > tolerance].T
    center = model.priors_ @ model.means_
    return (train - center) @ projection, (test - center) @ projection


def predict_mid_fusion(
    train: np.ndarray, labels: np.ndarray, test: np.ndarray, *, n_femg_features: int,
) -> np.ndarray:
    """Proietta i blocchi fEMG ed EEG separatamente e classifica i latenti uniti."""
    femg_train, femg_test = slda_latents(
        train[:, :n_femg_features], labels, test[:, :n_femg_features],
    )
    eeg_train, eeg_test = slda_latents(
        train[:, n_femg_features:], labels, test[:, n_femg_features:],
    )
    latent_train = np.column_stack((femg_train, eeg_train))
    latent_test = np.column_stack((femg_test, eeg_test))
    return predict(latent_train, labels, latent_test)


def predict_eeg_latent_fusion(
    train: np.ndarray, labels: np.ndarray, test: np.ndarray, *, n_femg_features: int,
) -> np.ndarray:
    """Classifica le feature fEMG originali e i latenti EEG appresi sul training del fold."""
    eeg_train, eeg_test = slda_latents(
        train[:, n_femg_features:], labels, test[:, n_femg_features:],
    )
    fused_train = np.column_stack((train[:, :n_femg_features], eeg_train))
    fused_test = np.column_stack((test[:, :n_femg_features], eeg_test))
    return predict(fused_train, labels, fused_test)


def predict_late_fusion(
    train: np.ndarray, labels: np.ndarray, test: np.ndarray, *, n_femg_features: int,
) -> np.ndarray:
    """Combina le probabilità delle sLDA fEMG ed EEG con pesi uguali."""
    femg = _fit(train[:, :n_femg_features], labels)
    eeg = _fit(train[:, n_femg_features:], labels)
    p_femg = femg.predict_proba(test[:, :n_femg_features])
    p_eeg = eeg.predict_proba(test[:, n_femg_features:])
    mean_proba = (p_femg + p_eeg) / 2
    return femg.classes_[mean_proba.argmax(axis=1)]


def _cross_validate_window(
    features: np.ndarray, labels: np.ndarray, folds, predict_fold,
) -> tuple[float, np.ndarray]:
    """Calcola le predizioni fuori campione e la media delle accuracy per fold."""
    predicted = np.empty_like(labels)
    fold_accuracies = []
    for train, test in folds:
        predicted[test] = predict_fold(features[train], labels[train], features[test])
        fold_accuracies.append(np.mean(predicted[test] == labels[test]))
    return float(np.mean(fold_accuracies)), predicted


def scan_windows(
    windows, labels, folds, origin_s, fs, win, end_samples, *, predict_fold=predict,
) -> Peak:
    """Classifica le finestre fornite e misura il centro fra i due estremi inclusi.

    `end_samples` contiene gli indici finali da zero. Il miglior risultato
    usa la media delle accuracy dei fold e, a parità, la prima finestra.
    """
    best = None
    for end, window in zip(end_samples, windows, strict=True):
        features = window.reshape(len(labels), -1)
        accuracy, predicted = _cross_validate_window(features, labels, folds, predict_fold)
        if best is None or accuracy > best.accuracy:
            center_s = origin_s + (end - win / 2) / fs
            best = Peak(accuracy, center_s, features.copy(), labels, predicted)
    return best


def evaluate_nested_tmax(
    windows, labels, folds, origin_s, fs, win, end_samples, *, seed: int, predict_fold=predict,
) -> NestedTmaxResult:
    """Seleziona il centro sui fold interni e valuta sui trial esterni."""
    train_labels = [labels[train] for train, _ in folds]
    inner_folds = [make_folds(y, seed, n_splits=4) for y in train_labels]
    best_features = [None] * len(folds)
    inner_accuracies = np.full(len(folds), -np.inf)
    tmax_s = np.empty(len(folds))

    for end, window in zip(end_samples, windows, strict=True):
        features = window.reshape(len(labels), -1)
        for fold_index, (train, _) in enumerate(folds):
            accuracy, _ = _cross_validate_window(
                features[train], train_labels[fold_index], inner_folds[fold_index], predict_fold,
            )
            if accuracy > inner_accuracies[fold_index]:
                inner_accuracies[fold_index] = accuracy
                tmax_s[fold_index] = origin_s + (end - win / 2) / fs
                best_features[fold_index] = features.copy()

    predicted = np.empty_like(labels)
    fold_by_trial = np.empty(len(labels), dtype=int)
    test_accuracies = np.empty(len(folds))
    for fold_index, (train, test) in enumerate(folds):
        features = best_features[fold_index]
        predicted[test] = predict_fold(features[train], train_labels[fold_index], features[test])
        fold_by_trial[test] = fold_index + 1
        test_accuracies[fold_index] = np.mean(predicted[test] == labels[test])

    return NestedTmaxResult(labels, predicted, fold_by_trial, tmax_s, inner_accuracies, test_accuracies)


def evaluate_all_windows(
    windows, labels, folds, origin_s, fs, win, end_samples, *, predict_fold=predict,
) -> AllWindowsResult:
    """Addestra per fold su tutte le finestre dei soli trial di training."""
    windows = iter(windows)
    first_window = next(windows)
    n_trials, n_features = first_window.shape
    n_windows = len(end_samples)
    features = np.empty((n_trials, n_windows, n_features), dtype=first_window.dtype)
    features[:, 0] = first_window
    for index, window in zip(range(1, n_windows), windows, strict=True):
        features[:, index] = window

    predicted = np.empty((n_trials, n_windows), dtype=labels.dtype)
    fold_by_trial = np.empty(n_trials, dtype=int)
    for fold, (train, test) in enumerate(folds, start=1):
        predictions = predict_fold(
            features[train].reshape(-1, n_features),
            np.repeat(labels[train], n_windows),
            features[test].reshape(-1, n_features),
        )
        predicted[test] = predictions.reshape(len(test), n_windows)
        fold_by_trial[test] = fold

    centers_s = origin_s + (np.asarray(end_samples) - win / 2) / fs
    return AllWindowsResult(labels, predicted, fold_by_trial, centers_s)
