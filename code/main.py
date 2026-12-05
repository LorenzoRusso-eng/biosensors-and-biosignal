"""Classificazione al cue sui trial comuni a EEG e fEMG."""

import argparse
import csv
from functools import partial
from pathlib import Path

import numpy as np

import features
import plots
from mat_data import (
    FUSION_SUBJECTS, SubjectEpochs, align_fusion_epochs, load_subject,
)
from slda import (
    Peak,
    make_folds,
    predict,
    predict_eeg_latent_fusion,
    predict_late_fusion,
    predict_mid_fusion,
    scan_windows,
)


RESULTS = Path(__file__).resolve().parents[1] / "results" / "classification" / "mat-iqr" / "cue"
DURATIONS = (0.5, 1.0)
DEFAULT_SEED = 42
FUSION_METHODS = {
    "early": "Fusione",
    "mid": "Mid fusion",
    "late": "Late fusion",
    "eeg-latent": "Fusione con latenti EEG",
}
MODALITIES = {"eeg": "Solo EEG", "emg": "Solo fEMG"}
METHOD_NAMES = {**FUSION_METHODS, **MODALITIES}


def analyze_paired_windows(
    subject: SubjectEpochs, duration: float, seed: int, *, mode: str,
) -> Peak:
    """Usa le coppie e la griglia temporale della fusione per ogni modalità."""
    eeg, emg = subject.eeg, subject.emg
    eeg_values, env, start = align_fusion_epochs(eeg, emg, subject.pairs)
    labels = eeg.labels[subject.pairs.eeg]
    eeg_win, emg_win = round(duration * eeg.fs), round(duration * emg.fs)
    eeg_ends, emg_ends = features.fusion_ends(eeg_values.shape[1], env.shape[1], eeg.fs, emg.fs, eeg_win, emg_win)

    if mode == "emg":
        windows = features.femg_windows(env, emg_ends, emg_win)
    else:
        eeg_windows = (
            features.bandpower_features(eeg_values, eeg.fs, end, eeg_win) for end in eeg_ends
        )
        windows = eeg_windows
        if mode != "eeg":
            emg_windows = features.femg_windows(env, emg_ends, emg_win)
            windows = (
                features.fuse_features(emg_window, eeg_window)
                for emg_window, eeg_window in zip(emg_windows, eeg_windows, strict=True)
            )

    n_femg_features = 4 * env.shape[0]
    predict_fold = predict
    if mode == "mid":
        predict_fold = partial(predict_mid_fusion, n_femg_features=n_femg_features)
    elif mode == "late":
        predict_fold = partial(predict_late_fusion, n_femg_features=n_femg_features)
    elif mode == "eeg-latent":
        predict_fold = partial(predict_eeg_latent_fusion, n_femg_features=n_femg_features)

    return scan_windows(
        windows, labels, make_folds(labels, seed), start, eeg.fs, eeg_win, eeg_ends,
        predict_fold=predict_fold,
    )


def analyze_fusion(
    subject: SubjectEpochs, duration: float, seed: int, *, fusion: str = "early",
) -> Peak:
    """Valuta la fusione nelle finestre complete dell'intervallo comune al cue."""
    return analyze_paired_windows(subject, duration, seed, mode=fusion)


def analyze_subject(
    subject: SubjectEpochs, seed: int, *, fusion: str = "early", modality: str | None = None,
) -> dict[tuple[str, float], Peak]:
    """Classifica i trial comuni per le due durate di finestra."""
    mode = modality or fusion
    method = METHOD_NAMES[mode]
    peaks: dict[tuple[str, float], Peak] = {}

    for duration in DURATIONS:
        peak = analyze_paired_windows(subject, duration, seed, mode=mode)
        peaks[method, duration] = peak
        print(f"  {method} {duration:g} s · {peak.accuracy:.2%}", flush=True)

    return peaks


def write_tables(peaks_by_subject, output, *, method: str = FUSION_METHODS["early"]):
    """Scrive i risultati per soggetto e le medie dei tempi rispetto al cue."""
    with (output / "accuracies.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("subject", "method", "window_s", "n_trials", "accuracy_percent", "tmax_s", "time_reference"))
        for subject, peaks in peaks_by_subject.items():
            for (peak_method, duration), peak in peaks.items():
                writer.writerow((subject, peak_method, duration, len(peak.labels), 100 * peak.accuracy, peak.time_s, "cue"))

    with (output / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("method", "window_s", "n_subjects", "mean_accuracy_percent", "sd_percent", "mean_tmax_s", "time_reference"))
        for duration in DURATIONS:
            peaks = [subject_peaks[method, duration] for subject_peaks in peaks_by_subject.values()]
            accuracies = np.array([100 * peak.accuracy for peak in peaks])
            sd = accuracies.std(ddof=1) if len(peaks) > 1 else ""
            mean_tmax = np.mean([peak.time_s for peak in peaks])
            writer.writerow((method, duration, len(peaks), accuracies.mean(), sd, mean_tmax, "cue"))


def main() -> None:
    """Carica un soggetto per volta dai MAT e salva le tabelle e le figure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subjects", type=int, nargs="*", default=[5], help="numeri dei soggetti (default: 5)")
    methods = parser.add_mutually_exclusive_group()
    methods.add_argument("--fusion", choices=FUSION_METHODS, default="early", help="tipo di fusione (default: early)")
    methods.add_argument("--modality", choices=MODALITIES, help="usa solo le feature EEG o fEMG dei trial comuni")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="seme dei fold e del t-SNE")
    args = parser.parse_args()

    peaks_by_subject = {}

    for subject in dict.fromkeys(args.subjects):
        if subject == 2:
            print("Sub2 escluso per assenza di XDF con fEMG disponibile", flush=True)
            continue

        epochs = load_subject(subject)
        n_emg = len(epochs.emg.labels) if epochs.emg is not None else 0
        n_paired = len(epochs.pairs.eeg) if epochs.pairs is not None else 0
        print(f"Sub{subject} (cue), EEG {len(epochs.eeg.labels)}, fEMG {n_emg}, coppie {n_paired}", flush=True)
        if n_paired == 0:
            print(f"Sub{subject} escluso per assenza di coppie EEG–fEMG", flush=True)
            continue
        peaks_by_subject[subject] = analyze_subject(epochs, args.seed, fusion=args.fusion, modality=args.modality)
        del epochs

    if not peaks_by_subject:
        parser.exit(1, "Nessuna coppia EEG–fEMG disponibile per i soggetti richiesti.\n")

    folder = "all" if set(peaks_by_subject) == set(FUSION_SUBJECTS) else "-".join(f"Sub{s}" for s in peaks_by_subject)
    mode = args.modality or args.fusion
    results_root = RESULTS if mode == "early" else RESULTS / mode
    output = results_root / folder
    method = METHOD_NAMES[mode]
    output.mkdir(parents=True, exist_ok=True)
    print("Salvataggio delle tabelle e delle figure", flush=True)
    write_tables(peaks_by_subject, output, method=method)
    confusion_subjects = [s for s in FUSION_SUBJECTS if s in peaks_by_subject]
    if confusion_subjects:
        for duration in DURATIONS:
            plots.plot_confusions(peaks_by_subject, confusion_subjects, output, duration=duration, method=method)
    if 5 in peaks_by_subject:
        plots.plot_tsne(peaks_by_subject[5], args.seed, output, method=method)
    print(output, flush=True)


if __name__ == "__main__":
    main()
