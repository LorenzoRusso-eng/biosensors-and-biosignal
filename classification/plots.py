"""Figure 7.2–7.7 della baseline."""

import matplotlib
import mne
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from sklearn.manifold import TSNE
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix
from sklearn.preprocessing import StandardScaler

from features import BANDS
from mat_data import MRCP_FS
from slda import CLASSES, PHONEMES


COLORS = ("#bb3535", "#d35598", "#398038", "#17899f", "#3e58a9")
METHOD_WINDOWS = (("fEMG", 1.0), ("EEG-MRCP", 0.5), ("EEG-BP", 1.0), ("Fusione", 1.0))


def save(figure, path):
    """Esporta il PNG a risoluzione uniforme e libera la figura."""
    figure.savefig(path, dpi=155)
    plt.close(figure)


def plot_mrcp_traces(averages, channels, xy, origin_s, reference, output):
    """Disegna le medie MRCP [canale, campione, fonema] delle figure 7.2 e 7.3."""
    times = origin_s + np.arange(averages.shape[1]) / MRCP_FS
    for per_phoneme, filename in (
        (False, "fig_7_2_mrcp_medio.png"),
        (True, "fig_7_3_mrcp_fonemi.png"),
    ):
        waves = averages[:, :, :-1] if per_phoneme else averages[:, :, -1:]
        figure = plt.figure(figsize=(12, 11))
        title = "MRCP medi per fonema" if per_phoneme else "MRCP medio"
        figure.suptitle(title, fontsize=17)
        limit = np.abs(waves).max() * 1.1
        colors = COLORS if per_phoneme else (COLORS[-1],)
        for channel, name in enumerate(channels):
            x, y = xy[channel]
            axis = figure.add_axes([0.5 + 0.84 * x - 0.033, 0.49 + 0.76 * y - 0.024, 0.066, 0.052])
            axis.axvline(0, color="0.65", linewidth=0.7)
            axis.axhline(0, color="0.8", linewidth=0.6)
            for phoneme, color in enumerate(colors):
                axis.plot(times, waves[channel, :, phoneme], color=color, linewidth=0.9)
            axis.set(xlim=(times[0], times[-1]), ylim=(-limit, limit))
            axis.set_axis_off()
            axis.text(0, 0, name, transform=axis.transAxes, fontsize=7)
        if per_phoneme:
            handles = [plt.Line2D([], [], color=color, label=label) for color, label in zip(COLORS, PHONEMES)]
            figure.legend(handles=handles, loc="lower center", ncols=5, frameon=False, bbox_to_anchor=(0.5, 0.045))
        figure.text(0.5, 0.025, f"Da {origin_s:g} a {times[-1]:+g} s · {reference} a 0 s · Scala comune ±{limit:.1f} µV", ha="center")
        save(figure, output / filename)


def topomap(values, xy, axis, vlim, cmap):
    """Disegna una mappa del cuoio capelluto su coordinate scalate per MNE."""
    positions = xy * (0.095 / np.linalg.norm(xy, axis=1).max())
    image, _ = mne.viz.plot_topomap(
        values, positions, axes=axis, sphere=(0, 0, 0, 0.095), vlim=vlim, cmap=cmap,
        sensors=True, contours=0, res=48, show=False,
    )
    return image


def plot_mrcp_topographies(averages, xy, origin_s, reference, output):
    """Disegna i campioni MRCP da −0,5 a +1 s ogni 0,125 s, come in figura 7.4."""
    times = np.arange(-4, 9) / 8
    samples = np.rint((times - origin_s) * MRCP_FS).astype(int)
    maps = averages[:, samples, :]
    limit = np.abs(maps).max()
    figure, axes = plt.subplots(maps.shape[2], len(times), figsize=(17, 8), layout="constrained")
    figure.suptitle(f"Mappe MRCP · {reference} a 0 s")
    for row, label in enumerate((*PHONEMES, "Tutti")):
        for col, time in enumerate(times):
            axis = axes[row, col]
            image = topomap(maps[:, col, row], xy, axis, (-limit, limit), "RdBu_r")
            if row == 0:
                axis.set_title(f"{time:g} s", fontsize=9)
        axes[row, 0].text(-0.12, 0.5, label, transform=axes[row, 0].transAxes, ha="right", va="center")
    figure.colorbar(image, ax=axes, label="µV", shrink=0.85, pad=0.02)
    save(figure, output / "fig_7_4_mappe_mrcp.png")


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


def plot_confusions(peaks_by_subject, subjects, output):
    """Somma i conteggi dei test per modalità sui soggetti della figura 7.6."""
    figure, axes = plt.subplots(2, 2, figsize=(10, 9), layout="constrained")
    figure.suptitle("Matrici di confusione · " + ", ".join(f"Sub{s}" for s in subjects))
    for axis, (method, duration) in zip(axes.flat, METHOD_WINDOWS):
        matrix = np.zeros((len(CLASSES), len(CLASSES)), dtype=int)
        for subject in subjects:
            peak = peaks_by_subject[subject].get((method, duration))
            if peak is not None:
                matrix += confusion_matrix(peak.labels, peak.predicted, labels=CLASSES)
        if not matrix.any():
            axis.set_axis_off()
            continue
        ConfusionMatrixDisplay(matrix, display_labels=PHONEMES).plot(ax=axis, colorbar=False, cmap="Blues")
        axis.set(title=f"{method} · {duration:g} s", xlabel="Predetto", ylabel="Reale")
    save(figure, output / "fig_7_6_confusione.png")


def plot_tsne(peaks, seed, output):
    """Visualizza in 2D le feature di Sub5, come nella figura 7.7."""
    figure, axes = plt.subplots(2, 2, figsize=(10, 8), layout="constrained")
    figure.suptitle("t-SNE delle feature · Sub5")
    legend_axis = None
    for axis, (method, duration) in zip(axes.flat, METHOD_WINDOWS):
        peak = peaks.get((method, duration))
        if peak is None:
            axis.set_axis_off()
            continue
        standardized = StandardScaler().fit_transform(peak.features)
        embedding = TSNE(perplexity=30, init="pca", random_state=seed, n_jobs=1).fit_transform(standardized)
        for label, name, color in zip(CLASSES, PHONEMES, COLORS):
            x, y = embedding[peak.labels == label].T
            axis.scatter(x, y, color=color, label=name, s=14, alpha=0.8)
        axis.set(title=f"{method} · {duration:g} s", xlabel="Dimensione 1", ylabel="Dimensione 2")
        if legend_axis is None:
            legend_axis = axis
    if legend_axis is not None:
        legend_axis.legend(frameon=False, fontsize=8, ncols=2)
    save(figure, output / "fig_7_7_tsne_sub5.png")
