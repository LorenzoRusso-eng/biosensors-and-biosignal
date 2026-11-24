"""Fusione EEG–fEMG al cue con pulizia IQR del fEMG."""

import argparse
import csv
from pathlib import Path

import numpy as np

import features
import plots
from mat_data import (
    FUSION_SUBJECTS, SubjectEpochs, align_fusion_epochs, load_subject,
)
from slda import Peak, make_folds, scan_windows


RESULTS = Path(__file__).resolve().parents[1] / "results" / "classification" / "mat-iqr" / "cue"
DURATIONS = (0.5, 1.0)
DEFAULT_SEED = 42


def analyze_fusion(subject: SubjectEpochs, duration: float, seed: int) -> Peak:
    """Valuta la fusione nelle finestre complete dell'intervallo comune al cue."""
    eeg, emg = subject.eeg, subject.emg
    if emg is None or subject.pairs is None:
        raise ValueError("La fusione richiede trial EEG e fEMG accoppiati")
    eeg_values, env, start = align_fusion_epochs(eeg, emg, subject.pairs)
    labels = eeg.labels[subject.pairs.eeg]
    eeg_win, emg_win = round(duration * eeg.fs), round(duration * emg.fs)
    eeg_ends, emg_ends = features.fusion_ends(eeg_values.shape[1], env.shape[1], eeg.fs, emg.fs, eeg_win, emg_win)
    if not eeg_ends.size:
        raise ValueError(f"Nessuna finestra di {duration:g} s comune alle coppie EEG–fEMG")
    windows = (
        features.fuse_features(emg_window, features.bandpower_features(eeg_values, eeg.fs, end, eeg_win))
        for end, emg_window in zip(eeg_ends, features.femg_windows(env, emg_ends, emg_win), strict=True)
    )
    return scan_windows(windows, labels, make_folds(labels, seed), start, eeg.fs, eeg_win, eeg_ends)


def analyze_subject(subject: SubjectEpochs, seed: int) -> dict[tuple[str, float], Peak]:
    """Classifica le coppie EEG–fEMG per le due durate di finestra."""
    peaks: dict[tuple[str, float], Peak] = {}

    for duration in DURATIONS:
        peak = analyze_fusion(subject, duration, seed)
        peaks["Fusione", duration] = peak
        print(f"  Fusione {duration:g} s · {peak.accuracy:.2%}", flush=True)

    return peaks


def write_tables(peaks_by_subject, output):
    """Scrive i risultati per soggetto e le medie dei tempi rispetto al cue."""
    with (output / "accuracies.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("subject", "method", "window_s", "n_trials", "accuracy_percent", "tmax_s", "time_reference"))
        for subject, peaks in peaks_by_subject.items():
            for (method, duration), peak in peaks.items():
                writer.writerow((subject, method, duration, len(peak.labels), 100 * peak.accuracy, peak.time_s, "cue"))

    with (output / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("method", "window_s", "n_subjects", "mean_accuracy_percent", "sd_percent", "mean_tmax_s", "time_reference"))
        for duration in DURATIONS:
            peaks = [p["Fusione", duration] for p in peaks_by_subject.values()]
            accuracies = np.array([100 * peak.accuracy for peak in peaks])
            sd = accuracies.std(ddof=1) if len(peaks) > 1 else ""
            mean_tmax = np.mean([peak.time_s for peak in peaks])
            writer.writerow(("Fusione", duration, len(peaks), accuracies.mean(), sd, mean_tmax, "cue"))


def main() -> None:
    """Carica un soggetto per volta dai MAT e salva le tabelle e le figure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subjects", type=int, nargs="*", default=[5], help="numeri dei soggetti (default: 5)")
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
        peaks_by_subject[subject] = analyze_subject(epochs, args.seed)
        del epochs

    if not peaks_by_subject:
        parser.exit(1, "Nessuna coppia EEG–fEMG disponibile per i soggetti richiesti.\n")

    folder = "all" if set(peaks_by_subject) == set(FUSION_SUBJECTS) else "-".join(f"Sub{s}" for s in peaks_by_subject)
    output = RESULTS / folder
    output.mkdir(parents=True, exist_ok=True)
    print("Salvataggio delle tabelle e delle figure", flush=True)
    write_tables(peaks_by_subject, output)
    confusion_subjects = [s for s in FUSION_SUBJECTS if s in peaks_by_subject]
    if confusion_subjects:
        for duration in DURATIONS:
            plots.plot_confusions(peaks_by_subject, confusion_subjects, output, duration=duration)
    if 5 in peaks_by_subject:
        plots.plot_tsne(peaks_by_subject[5], args.seed, output)
    print(output, flush=True)


if __name__ == "__main__":
    main()
