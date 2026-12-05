"""Figure della classificazione e della baseline."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from sklearn.manifold import TSNE
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix
from sklearn.preprocessing import StandardScaler

from features import BANDS
from slda import CLASSES, PHONEMES


COLORS = ("#bb3535", "#d35598", "#398038", "#17899f", "#3e58a9")
FUSION_WINDOW = ("Fusione", 1.0)


def save(figure, path):
    """Esporta il PNG a risoluzione uniforme e libera la figura."""
    figure.savefig(path, dpi=155)
    plt.close(figure)


def topomap(values, xy, axis, vlim, cmap):
    """Disegna una mappa del cuoio capelluto su coordinate scalate per MNE."""
    import mne

    positions = xy * (0.095 / np.linalg.norm(xy, axis=1).max())
    image, _ = mne.viz.plot_topomap(
        values, positions, axes=axis, sphere=(0, 0, 0, 0.095), vlim=vlim, cmap=cmap,
        sensors=True, contours=0, res=48, show=False,
    )
    return image


def plot_bp_topographies(averages, xy, output):
    """Disegna le potenze relative [canale, banda, fonema] nella finestra di 1 s."""
    figure, axes = plt.subplots(averages.shape[2], len(BANDS), figsize=(10, 10), layout="constrained")
    figure.suptitle("Bandpower relativa nella finestra EEG-BP di 1 s")
    for col, band in enumerate(BANDS):
        values = averages[:, col, :]
        vlim = (values.min(), values.max())
        for row, label in enumerate((*PHONEMES, "Tutti")):
            axis = axes[row, col]
            image = topomap(values[:, row], xy, axis, vlim, "viridis")
            if col == 0:
                axis.text(-0.10, 0.5, label, transform=axis.transAxes, ha="right", va="center")
        axes[0, col].set_title(band)
        figure.colorbar(image, ax=axes[:, col], orientation="horizontal", shrink=0.75, pad=0.02)
    save(figure, output / "fig_7_5_mappe_bandpower.png")


def plot_confusions(
    peaks_by_subject,
    subjects,
    output,
    *,
    duration: float = FUSION_WINDOW[1],
    method: str = FUSION_WINDOW[0],
    all_windows: bool = False,
):
    """Somma i conteggi per la durata della finestra sui soggetti elaborati."""
    window = (method, duration)
    figure, axis = plt.subplots(figsize=(5.5, 5), layout="constrained")
    title = "Matrice di confusione per finestra" if all_windows else "Matrice di confusione"
    figure.suptitle(title + " · " + ", ".join(f"Sub{s}" for s in subjects))
    matrix = np.zeros((len(CLASSES), len(CLASSES)), dtype=int)
    for subject in subjects:
        result = peaks_by_subject[subject][window]
        labels = result.labels
        if all_windows:
            labels = np.repeat(labels, result.predicted.shape[1])
        matrix += confusion_matrix(labels, result.predicted.ravel(), labels=CLASSES)
    ConfusionMatrixDisplay(matrix, display_labels=PHONEMES).plot(ax=axis, colorbar=False, cmap="Blues")
    seconds = f"{duration:g}"
    axis.set(title=f"{method} · {seconds.replace('.', ',')} s", xlabel="Predetto", ylabel="Reale")
    duration_label = seconds.replace(".", "p")
    if all_windows:
        filename = f"confusione_finestre_{duration_label}s.png"
    else:
        suffix = "" if duration == FUSION_WINDOW[1] else f"_{duration_label}s"
        filename = f"fig_7_6_confusione{suffix}.png"
    save(figure, output / filename)


def plot_tsne(peaks, seed, output, *, method: str = FUSION_WINDOW[0]):
    """Visualizza in 2D le feature in ingresso di Sub5 nella finestra di 1 s."""
    figure, axis = plt.subplots(figsize=(6, 5), layout="constrained")
    peak = peaks[method, FUSION_WINDOW[1]]
    standardized = StandardScaler().fit_transform(peak.features)
    embedding = TSNE(perplexity=30, init="pca", random_state=seed, n_jobs=1).fit_transform(standardized)
    for label, name, color in zip(CLASSES, PHONEMES, COLORS):
        x, y = embedding[peak.labels == label].T
        axis.scatter(x, y, color=color, label=name, s=14, alpha=0.8)
    axis.set(title=f"t-SNE · {method} · Sub5 · 1 s", xlabel="Dimensione 1", ylabel="Dimensione 2")
    axis.legend(frameon=False, fontsize=8, ncols=2)
    save(figure, output / "fig_7_7_tsne_sub5.png")
