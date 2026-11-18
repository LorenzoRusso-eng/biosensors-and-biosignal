"""Baseline sLDA e figure del §7, a partire dalle epoche Python."""

import argparse
import csv
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

import features
import plots
from slda import CLASSES, Peak, make_folds, scan_windows


RESULTS = Path(__file__).resolve().parents[1] / "results"
DURATIONS = (0.5, 1.0)
FUSION_SUBJECTS = (5, 6, 8, 9)


def average_by_phoneme(trials: np.ndarray, labels: np.ndarray) -> np.ndarray:
    means = [trials[labels == label].mean(axis=0) for label in CLASSES]
    return np.stack([*means, trials.mean(axis=0)])


def analyze_subject(epochs, subject, seed):
    eeg = epochs["eeg"]
    emg = epochs["emg"]
    eeg_ids = epochs["eeg_rows"]
    emg_ids = epochs["emg_rows"]
    labels = epochs["labels"]
    eeg_labels = labels[eeg_ids]
    emg_labels = labels[emg_ids]
    eeg_fs, emg_fs = int(epochs["eeg_fs"]), int(epochs["emg_fs"])
    eeg_origin, emg_origin = float(epochs["eeg_start_s"]), float(epochs["emg_start_s"])

    eeg_folds = make_folds(eeg_labels, seed)
    if len(emg):
        emg_folds = make_folds(emg_labels, seed)
    fuse = subject in FUSION_SUBJECTS
    if fuse:
        paired_ids, paired_eeg, paired_emg = np.intersect1d(eeg_ids, emg_ids, return_indices=True)
        paired_labels = labels[paired_ids]
        fusion_folds = make_folds(paired_labels, seed)

    mrcp = features.mrcp(eeg, eeg_fs)
    eeg_car = eeg - eeg.mean(axis=1, keepdims=True)
    power = features.band_power(eeg_car, eeg_fs)
    peaks: dict[tuple[str, float], Peak] = {}

    for duration in DURATIONS:
        print(f"  Finestra {duration:g} s", flush=True)
        mrcp_size = round(duration * features.MRCP_FS)
        mrcp_roll = np.lib.stride_tricks.sliding_window_view(mrcp, mrcp_size, axis=-1).transpose(2, 0, 1, 3)
        peaks["EEG-MRCP", duration] = scan_windows(
            mrcp_roll, eeg_labels, eeg_folds, eeg_origin, features.MRCP_FS, duration,
        )
        print(f"    EEG-MRCP {peaks['EEG-MRCP', duration].accuracy:.2%}", flush=True)

        bp_roll = features.bp_windows(power, round(duration * eeg_fs))
        peaks["EEG-BP", duration] = scan_windows(bp_roll, eeg_labels, eeg_folds, eeg_origin, eeg_fs, duration)
        print(f"    EEG-BP   {peaks['EEG-BP', duration].accuracy:.2%}", flush=True)

        if len(emg):
            emg_roll = features.emg_windows(emg, emg_fs, round(duration * emg_fs))
            peaks["fEMG", duration] = scan_windows(emg_roll, emg_labels, emg_folds, emg_origin, emg_fs, duration)
            print(f"    fEMG     {peaks['fEMG', duration].accuracy:.2%}", flush=True)
            if fuse:
                # La griglia EEG della fusione inizia all'origine della finestra EMG.
                starts = np.arange(round((emg.shape[-1] / emg_fs - duration) * eeg_fs) + 1)
                eeg_starts = starts + round((emg_origin - eeg_origin) * eeg_fs)
                emg_starts = np.rint(starts * emg_fs / eeg_fs).astype(int)
                fusion_roll = (
                    np.concatenate((emg_roll[emg_start, paired_emg], bp_roll[eeg_start, paired_eeg]), axis=1)
                    for eeg_start, emg_start in zip(eeg_starts, emg_starts)
                )
                peaks["Fusione", duration] = scan_windows(
                    fusion_roll, paired_labels, fusion_folds, emg_origin, eeg_fs, duration,
                )
                print(f"    Fusione  {peaks['Fusione', duration].accuracy:.2%}", flush=True)
            del emg_roll
        del bp_roll

    bp_peak = peaks["EEG-BP", 1.0]
    absolute_power = bp_peak.features.reshape(len(eeg), len(features.BANDS), eeg.shape[1])
    relative_power = absolute_power / absolute_power.sum(axis=1, keepdims=True)
    return peaks, average_by_phoneme(mrcp, eeg_labels), average_by_phoneme(relative_power, eeg_labels)


def write_tables(peaks_by_subject, output):
    with (output / "accuracies.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("subject", "method", "window_s", "n_trials", "accuracy_percent", "tmax_s"))
        for subject, peaks in peaks_by_subject.items():
            for (method, duration), peak in peaks.items():
                writer.writerow((subject, method, duration, len(peak.labels), 100 * peak.accuracy, peak.time_s))

    with (output / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("method", "window_s", "n_subjects", "mean_accuracy_percent", "sd_percent", "mean_tmax_s"))
        for method, _ in plots.METHOD_WINDOWS:
            for duration in DURATIONS:
                peaks = [p[method, duration] for p in peaks_by_subject.values() if (method, duration) in p]
                if peaks:
                    accuracies = np.array([100 * peak.accuracy for peak in peaks])
                    sd = accuracies.std(ddof=1) if len(peaks) > 1 else ""
                    writer.writerow((method, duration, len(peaks), accuracies.mean(), sd, np.mean([p.time_s for p in peaks])))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subjects", type=int, nargs="*", default=[5], help="numeri dei soggetti (default: 5)")
    parser.add_argument("--alignment", choices=("cue", "onset"), default="cue")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    folder = "all" if args.subjects == list(range(1, 11)) else "-".join(f"Sub{s}" for s in args.subjects)
    source = RESULTS / "preprocessing" / args.alignment
    output = RESULTS / "classification" / args.alignment / folder
    output.mkdir(parents=True, exist_ok=True)
    peaks_by_subject, mrcp_means, bp_means = {}, [], []

    with threadpool_limits(limits=1):
        for subject in args.subjects:
            if subject == 2 and args.alignment == "onset":
                continue
            print(f"Sub{subject} ({args.alignment})", flush=True)
            with np.load(source / f"Sub{subject}.npz") as epochs:
                peaks, mrcp_mean, bp_mean = analyze_subject(epochs, subject, args.seed)
                channels, xy, origin = epochs["eeg_channels"], epochs["eeg_xy"], float(epochs["eeg_start_s"])
            peaks_by_subject[subject] = peaks
            mrcp_means.append(mrcp_mean)
            bp_means.append(bp_mean)

        if peaks_by_subject:
            print("Salvataggio delle tabelle e delle figure", flush=True)
            write_tables(peaks_by_subject, output)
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
