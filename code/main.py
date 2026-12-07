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
    AllWindowsResult,
    NestedTmaxResult,
    Peak,
    evaluate_all_windows,
    evaluate_nested_tmax,
    make_folds,
    predict,
    predict_eeg_latent_fusion,
    predict_late_fusion,
    predict_mid_fusion,
    scan_windows,
)


RESULTS = Path(__file__).resolve().parents[1] / "results" / "classification"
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
EvaluationResult = Peak | AllWindowsResult | NestedTmaxResult


def analyze_paired_windows(
    subject: SubjectEpochs,
    duration: float,
    seed: int,
    *,
    mode: str,
    all_windows: bool = False,
    nested_tmax: bool = False,
) -> EvaluationResult:
    """Classifica i trial comuni sulla griglia temporale del metodo."""
    eeg, emg = subject.eeg, subject.emg
    labels = eeg.labels[subject.pairs.eeg]
    eeg_win = round(duration * eeg.fs)

    if mode == "eeg" and not nested_tmax:
        eeg_values = eeg.values[:, :, subject.pairs.eeg]
        start = eeg.start_s
        eeg_ends = np.arange(eeg_win, eeg_values.shape[1])
    else:
        eeg_values, env, start = align_fusion_epochs(eeg, emg, subject.pairs)
        emg_win = round(duration * emg.fs)
        eeg_ends, emg_ends = features.fusion_ends(
            eeg_values.shape[1], env.shape[1], eeg.fs, emg.fs, eeg_win, emg_win,
        )
        n_femg_features = 4 * env.shape[0]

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

    predict_fold = predict
    if mode == "mid":
        predict_fold = partial(predict_mid_fusion, n_femg_features=n_femg_features)
    elif mode == "late":
        predict_fold = partial(predict_late_fusion, n_femg_features=n_femg_features)
    elif mode == "eeg-latent":
        predict_fold = partial(predict_eeg_latent_fusion, n_femg_features=n_femg_features)

    evaluate = evaluate_all_windows if all_windows else scan_windows
    if nested_tmax:
        evaluate = partial(evaluate_nested_tmax, seed=seed)
    return evaluate(
        windows, labels, make_folds(labels, seed), start, eeg.fs, eeg_win, eeg_ends,
        predict_fold=predict_fold,
    )


def analyze_subject(
    subject: SubjectEpochs,
    seed: int,
    *,
    fusion: str = "early",
    modality: str | None = None,
    all_windows: bool = False,
    nested_tmax: bool = False,
) -> dict[tuple[str, float], EvaluationResult]:
    """Classifica i trial comuni per le due durate di finestra."""
    mode = modality or fusion
    method = METHOD_NAMES[mode]
    results: dict[tuple[str, float], EvaluationResult] = {}

    for duration in DURATIONS:
        result = analyze_paired_windows(
            subject, duration, seed, mode=mode, all_windows=all_windows, nested_tmax=nested_tmax,
        )
        results[method, duration] = result
        print(f"  {method} {duration:g} s · {result.accuracy:.2%}", flush=True)

    return results


def write_tables(
    peaks_by_subject,
    output,
    *,
    method: str = FUSION_METHODS["early"],
    all_windows: bool = False,
    nested_tmax: bool = False,
) -> None:
    """Scrive le accuracy per soggetto e gli aggregati per durata."""
    include_counts = all_windows or nested_tmax
    result_column = "n_predictions" if include_counts else "tmax_s"
    with (output / "accuracies.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow((
            "subject", "method", "window_s", "n_trials", "accuracy_percent", result_column, "time_reference",
        ))
        for subject, results in peaks_by_subject.items():
            for (result_method, duration), result in results.items():
                value = result.predicted.size if include_counts else result.time_s
                writer.writerow((
                    subject, result_method, duration, len(result.labels), 100 * result.accuracy, value, "cue",
                ))

    summary_columns = ("n_trials", "n_predictions") if include_counts else ("mean_tmax_s",)
    with (output / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow((
            "method", "window_s", "n_subjects", "mean_accuracy_percent", "sd_percent",
            *summary_columns, "time_reference",
        ))
        for duration in DURATIONS:
            results = [subject_results[method, duration] for subject_results in peaks_by_subject.values()]
            accuracies = np.array([100 * result.accuracy for result in results])
            sd = accuracies.std(ddof=1) if len(results) > 1 else ""
            if include_counts:
                summary_values = (
                    sum(len(result.labels) for result in results),
                    sum(result.predicted.size for result in results),
                )
            else:
                summary_values = (np.mean([result.time_s for result in results]),)
            writer.writerow((method, duration, len(results), accuracies.mean(), sd, *summary_values, "cue"))


def write_window_predictions(results_by_subject, output: Path) -> None:
    """Scrive una riga per finestra fuori campione."""
    with (output / "window_predictions.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow((
            "subject", "method", "window_s", "trial_index", "fold", "center_cue_s", "label", "predicted",
        ))
        for subject, results in results_by_subject.items():
            for (method, duration), result in results.items():
                trials = zip(result.labels, result.fold_by_trial, result.predicted, strict=True)
                for trial_index, (label, fold, predictions) in enumerate(trials, start=1):
                    writer.writerows(
                        (subject, method, duration, trial_index, fold, center_s, label, predicted)
                        for center_s, predicted in zip(result.centers_s, predictions, strict=True)
                    )


def write_nested_results(results_by_subject, output: Path) -> None:
    """Salva il centro scelto per fold e le predizioni dei trial esterni."""
    with (
        (output / "tmax_by_fold.csv").open("w", newline="", encoding="utf-8") as fold_file,
        (output / "trial_predictions.csv").open("w", newline="", encoding="utf-8") as trial_file,
    ):
        fold_writer = csv.writer(fold_file)
        fold_writer.writerow((
            "subject", "method", "window_s", "fold", "tmax_s", "n_test_trials",
            "inner_accuracy_percent", "test_accuracy_percent",
        ))
        trial_writer = csv.writer(trial_file)
        trial_writer.writerow((
            "subject", "method", "window_s", "trial_index", "fold", "center_cue_s",
            "label", "predicted",
        ))
        for subject, results in results_by_subject.items():
            for (method, duration), result in results.items():
                scores = zip(result.tmax_s, result.inner_accuracies, result.test_accuracies, strict=True)
                for fold, (center, inner, test) in enumerate(scores, start=1):
                    n_test = np.count_nonzero(result.fold_by_trial == fold)
                    fold_writer.writerow((
                        subject, method, duration, fold, center, n_test, 100 * inner, 100 * test,
                    ))

                trials = zip(result.labels, result.predicted, result.fold_by_trial, strict=True)
                for trial_index, (label, predicted, fold) in enumerate(trials, start=1):
                    trial_writer.writerow((
                        subject, method, duration, trial_index, fold,
                        result.tmax_s[fold - 1], label, predicted,
                    ))


def main() -> None:
    """Carica un soggetto per volta dai MAT e salva le tabelle e le figure."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subjects", type=int, nargs="*", default=[5], help="numeri dei soggetti (default: 5)")
    methods = parser.add_mutually_exclusive_group()
    methods.add_argument("--fusion", choices=FUSION_METHODS, default="early", help="tipo di fusione (default: early)")
    methods.add_argument("--modality", choices=MODALITIES, help="usa solo le feature EEG o fEMG dei trial comuni")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help="seme dei fold e del t-SNE")
    parser.add_argument(
        "--exclude-trials",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="applica lo scarto EEG per ampiezza e fEMG per IQR (attivo di default)",
    )
    evaluations = parser.add_mutually_exclusive_group()
    evaluations.add_argument(
        "--all-windows", action="store_true", help="addestra e valuta tutte le finestre nei fold per trial",
    )
    evaluations.add_argument(
        "--nested-tmax", action="store_true", help="sceglie tmax nei fold interni sull'intervallo comune al cue",
    )
    args = parser.parse_args()

    results_by_subject = {}

    for subject in dict.fromkeys(args.subjects):
        if subject == 2:
            print("Sub2 escluso per assenza di XDF con fEMG disponibile", flush=True)
            continue

        epochs = load_subject(subject=subject, exclude_trials=args.exclude_trials)
        n_emg = len(epochs.emg.labels) if epochs.emg is not None else 0
        n_paired = len(epochs.pairs.eeg) if epochs.pairs is not None else 0
        print(f"Sub{subject} (cue), EEG {len(epochs.eeg.labels)}, fEMG {n_emg}, coppie {n_paired}", flush=True)
        if n_paired == 0:
            print(f"Sub{subject} escluso per assenza di coppie EEG–fEMG", flush=True)
            continue
        results_by_subject[subject] = analyze_subject(
            epochs, args.seed,
            fusion=args.fusion, modality=args.modality,
            all_windows=args.all_windows, nested_tmax=args.nested_tmax,
        )
        del epochs

    if not results_by_subject:
        parser.exit(1, "Nessuna coppia EEG–fEMG disponibile per i soggetti richiesti.\n")

    folder = (
        "all" if set(results_by_subject) == set(FUSION_SUBJECTS)
        else "-".join(f"Sub{s}" for s in results_by_subject)
    )
    mode = args.modality or args.fusion
    results_root = RESULTS / ("mat-iqr" if args.exclude_trials else "mat-no-exclusion") / "cue"
    if mode != "early":
        results_root /= mode
    if args.all_windows:
        results_root /= "all-windows"
    elif args.nested_tmax:
        results_root /= "nested-tmax"
    output = results_root / folder
    method = METHOD_NAMES[mode]
    output.mkdir(parents=True, exist_ok=True)
    print("Salvataggio delle tabelle e delle figure", flush=True)
    write_tables(
        results_by_subject, output, method=method,
        all_windows=args.all_windows, nested_tmax=args.nested_tmax,
    )
    if args.all_windows:
        write_window_predictions(results_by_subject, output)
    elif args.nested_tmax:
        write_nested_results(results_by_subject, output)
    confusion_subjects = [s for s in FUSION_SUBJECTS if s in results_by_subject]
    if confusion_subjects:
        for duration in DURATIONS:
            plots.plot_confusions(
                results_by_subject, confusion_subjects, output,
                duration=duration, method=method, all_windows=args.all_windows,
            )
    if 5 in results_by_subject and not (args.all_windows or args.nested_tmax):
        plots.plot_tsne(results_by_subject[5], args.seed, output, method=method)
    print(output, flush=True)


if __name__ == "__main__":
    main()
