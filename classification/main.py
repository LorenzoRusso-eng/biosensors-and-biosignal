"""Classificazione per soggetto sulle epoche MATLAB distribuite."""

import argparse
import csv
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import features
import plots
from mat_data import FUSION_SUBJECTS, SCALP_CHANNELS, SubjectEpochs, align_fusion_epochs, load_montage, load_subject
from slda import CLASSES, Peak, make_folds, scan_windows


RESULTS = Path(__file__).resolve().parents[1] / "results" / "classification" / "mat"
DURATIONS = (0.5, 1.0)


def average_by_phoneme(values: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """Sostituisce l'asse dei trial con le medie per fonema e la media totale."""
    means = [values[:, :, labels == label].mean(axis=2) for label in CLASSES]
    return np.stack([*means, values.mean(axis=2)], axis=2)


def analyze_fusion(subject: SubjectEpochs, duration: float, seed: int) -> Peak:
    """Valuta `classifydata_emg_eeg.m` sulle coppie e sulle finestre ammissibili.

    Il chiamante prepara un'origine comune per tutte le coppie. Da questa
    origine gli indici seguono le conversioni MATLAB. La griglia dei tempi
    `t` è scelta qui perché la funzione MATLAB la riceve in ingresso.
    """
    eeg, emg = subject.eeg, subject.emg
    if emg is None or subject.pairs is None:
        raise ValueError("La fusione richiede trial EEG e fEMG accoppiati")
    eeg_values, env, start = align_fusion_epochs(eeg, emg, subject.pairs)
    labels = eeg.labels[subject.pairs.eeg]
    eeg_win, emg_win = round(duration * eeg.fs), round(duration * emg.fs)
    eeg_ends, emg_ends = features.fusion_ends(eeg_values.shape[1], env.shape[1], eeg.fs, emg.fs, eeg_win, emg_win)
    windows = (
        features.fuse_features(emg_window, features.bandpower_features(eeg_values, eeg.fs, end, eeg_win))
        for end, emg_window in zip(eeg_ends, features.femg_windows(env, emg_ends, emg_win), strict=True)
    )
    return scan_windows(windows, labels, make_folds(labels, seed), start, eeg.fs, eeg_win, eeg_ends)


def analyze_subject(subject: SubjectEpochs, seed: int) -> tuple[dict[tuple[str, float], Peak], np.ndarray, np.ndarray]:
    """Applica le finestre dei classificatori MATLAB alle epoche del soggetto.

    Riprende il ritaglio MRCP `Fsmrcp+1:5*Fsmrcp` da `combine_data2.m`.
    Per EEG-BP usa l'unico estremo di `classifydata_bp2.m`. Le figure MRCP
    usano le epoche complete e le mappe EEG-BP usano le potenze in scala lineare.
    """
    eeg, mrcp, emg = subject.eeg, subject.mrcp, subject.emg
    eeg_folds = make_folds(eeg.labels, seed)
    if emg is not None:
        emg_folds = make_folds(emg.labels, seed)
    mrcp_values = mrcp.values[:, mrcp.fs : 5 * mrcp.fs, :]
    mrcp_start = mrcp.start_s + 1
    bp_end = features.fixed_bandpower_end(eeg.fs)
    peaks: dict[tuple[str, float], Peak] = {}

    for duration in DURATIONS:
        print(f"  Finestra {duration:g} s", flush=True)
        mrcp_win = round(duration * mrcp.fs)
        mrcp_ends = features.sliding_ends(mrcp_values.shape[1], mrcp_win)
        mrcp_windows = (features.mrcp_features(mrcp_values, end, mrcp_win) for end in mrcp_ends)
        peaks["EEG-MRCP", duration] = scan_windows(
            mrcp_windows, mrcp.labels, eeg_folds, mrcp_start, mrcp.fs, mrcp_win, mrcp_ends,
        )
        print(f"    EEG-MRCP {peaks['EEG-MRCP', duration].accuracy:.2%}", flush=True)

        eeg_win = round(duration * eeg.fs)
        bandpower = features.bandpower_features(eeg.values, eeg.fs, bp_end, eeg_win)
        peaks["EEG-BP", duration] = scan_windows(
            (bandpower,), eeg.labels, eeg_folds, eeg.start_s, eeg.fs, eeg_win, (bp_end,),
        )
        print(f"    EEG-BP   {peaks['EEG-BP', duration].accuracy:.2%}", flush=True)

        if emg is not None:
            emg_win = round(duration * emg.fs)
            emg_ends = features.sliding_ends(emg.values.shape[1], emg_win)
            emg_windows = features.femg_windows(emg.values, emg_ends, emg_win)
            peaks["fEMG", duration] = scan_windows(
                emg_windows, emg.labels, emg_folds, emg.start_s, emg.fs, emg_win, emg_ends,
            )
            print(f"    fEMG     {peaks['fEMG', duration].accuracy:.2%}", flush=True)
        if subject.pairs is not None:
            peaks["Fusione", duration] = analyze_fusion(subject, duration, seed)
            print(f"    Fusione  {peaks['Fusione', duration].accuracy:.2%}", flush=True)

    log_power = peaks["EEG-BP", 1.0].features
    n_channels, _, n_trials = eeg.values.shape
    # Ogni banda occupa un blocco di canali adiacenti nelle feature.
    absolute_power = (10.0 ** log_power.T).reshape(n_channels, len(features.BANDS), n_trials, order="F")
    relative_power = absolute_power / absolute_power.sum(axis=1, keepdims=True)
    mrcp_mean = average_by_phoneme(mrcp.values[SCALP_CHANNELS], mrcp.labels)
    bp_mean = average_by_phoneme(relative_power[SCALP_CHANNELS], eeg.labels)
    return peaks, mrcp_mean, bp_mean


def time_reference(subject: int, method: str, alignment: str) -> str:
    """Indica il riferimento in cui è espressa la posizione della finestra."""
    if method == "fEMG":
        return "onset" if subject in FUSION_SUBJECTS else "fEMG-MAT"
    return alignment


def write_tables(peaks_by_subject, alignment, output):
    """Scrive i risultati per soggetto e media i tempi con lo stesso riferimento."""
    with (output / "accuracies.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("subject", "method", "window_s", "n_trials", "accuracy_percent", "tmax_s", "time_reference"))
        for subject, peaks in peaks_by_subject.items():
            for (method, duration), peak in peaks.items():
                reference = time_reference(subject, method, alignment)
                writer.writerow((subject, method, duration, len(peak.labels), 100 * peak.accuracy, peak.time_s, reference))

    with (output / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("method", "window_s", "n_subjects", "mean_accuracy_percent", "sd_percent", "mean_tmax_s", "time_reference"))
        for method, _ in plots.METHOD_WINDOWS:
            for duration in DURATIONS:
                available = {subject: p[method, duration] for subject, p in peaks_by_subject.items() if (method, duration) in p}
                peaks = list(available.values())
                if peaks:
                    accuracies = np.array([100 * peak.accuracy for peak in peaks])
                    sd = accuracies.std(ddof=1) if len(peaks) > 1 else ""
                    references = {time_reference(subject, method, alignment) for subject in available}
                    reference = references.pop() if len(references) == 1 else "mixed"
                    mean_tmax = np.mean([p.time_s for p in peaks]) if reference != "mixed" else ""
                    writer.writerow((method, duration, len(peaks), accuracies.mean(), sd, mean_tmax, reference))


def main() -> None:
    """Carica un soggetto per volta dai MAT e salva le tabelle e le figure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subjects", type=int, nargs="*", default=[5], help="numeri dei soggetti (default: 5)")
    parser.add_argument("--alignment", choices=("cue", "onset"), default="cue", help="onset legge le epoche EEG _mo")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    peaks_by_subject, mrcp_means, bp_means = {}, [], []

    with threadpool_limits(limits=1):
        for subject in dict.fromkeys(args.subjects):
            try:
                epochs = load_subject(subject, args.alignment)
            except FileNotFoundError as error:
                print(error, flush=True)
                continue
            n_emg = len(epochs.emg.labels) if epochs.emg is not None else 0
            n_paired = len(epochs.pairs.eeg) if epochs.pairs is not None else 0
            print(f"Sub{subject} ({args.alignment}), EEG {len(epochs.eeg.labels)}, fEMG {n_emg}, coppie {n_paired}", flush=True)
            peaks, mrcp_mean, bp_mean = analyze_subject(epochs, args.seed)
            origin = epochs.mrcp.start_s
            del epochs
            peaks_by_subject[subject] = peaks
            mrcp_means.append(mrcp_mean)
            bp_means.append(bp_mean)

        if not peaks_by_subject:
            parser.exit(1, "Nessuna epoca MATLAB disponibile per i soggetti richiesti.\n")

        folder = "all" if set(peaks_by_subject) == set(range(1, 10)) else "-".join(f"Sub{s}" for s in peaks_by_subject)
        output = RESULTS / args.alignment / folder
        output.mkdir(parents=True, exist_ok=True)
        channels, xy = load_montage()
        print("Salvataggio delle tabelle e delle figure", flush=True)
        write_tables(peaks_by_subject, args.alignment, output)
        mrcp_mean = np.mean(mrcp_means, axis=0)
        reference = "cue" if args.alignment == "cue" else "onset EMG"
        plots.plot_mrcp_traces(mrcp_mean, channels, xy, origin, reference, output)
        plots.plot_mrcp_topographies(mrcp_mean, xy, origin, reference, output)
        plots.plot_bp_topographies(np.mean(bp_means, axis=0), xy, output)
        confusion_subjects = [s for s in FUSION_SUBJECTS if s in peaks_by_subject]
        if confusion_subjects:
            plots.plot_confusions(peaks_by_subject, confusion_subjects, output)
        if 5 in peaks_by_subject:
            plots.plot_tsne(peaks_by_subject[5], args.seed, output)
        print(output, flush=True)


if __name__ == "__main__":
    main()
