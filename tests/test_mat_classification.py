from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import Mock, patch

import numpy as np
from scipy.io import savemat

# Usa gli stessi import locali del comando `uv run code/main.py`.
with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "code"), *sys.path]):
    import main as classification
    import features
    import mat_data
    import slda


class MatlabFeatureTests(unittest.TestCase):
    """Confronti con le formule MATLAB espresse direttamente su piccoli input."""

    def test_femg_sliding_ends_exclude_final_sample(self):
        self.assertEqual(list(features.sliding_ends(6, 3)), [3, 4])

    def test_femg_matches_mean_max_difference_and_sample_variance(self):
        rng = np.random.default_rng(42)
        epochs = rng.uniform(size=(3, 17, 4))
        for win in (2, 3):
            ends = features.sliding_ends(epochs.shape[1], win)
            for end, actual in zip(ends, features.femg_windows(epochs, ends, win), strict=True):
                segment = epochs[:, end - win : end + 1, :]
                expected = np.column_stack((
                    segment.mean(axis=1).T, segment.max(axis=1).T,
                    (segment[:, -1, :] - segment[:, 0, :]).T, segment.var(axis=1, ddof=1).T,
                ))
                np.testing.assert_allclose(actual, expected, rtol=1e-12, atol=1e-14)

    def test_bandpower_matches_hamming_dft_and_nearest_bins(self):
        rng = np.random.default_rng(42)
        fs = 256
        epochs = rng.normal(size=(2, 300, 3)) + 1.0
        self.assertEqual(features.fixed_bandpower_end(fs), 956)
        for win in (128, 256):
            size = win + 1
            end = 275
            samples = epochs[:, end - win : end + 1, :]
            indices = np.arange(size)
            weights = 0.54 - 0.46 * np.cos(2 * np.pi * indices / win)
            dft = np.exp((-2j * np.pi / size) * np.outer(indices, np.arange(size // 2 + 1)))
            transformed = np.einsum("cst,sf->tcf", samples, weights[:, None] * dft)
            density = np.abs(transformed)**2 / (fs * (weights @ weights))
            density[..., 1:] *= 2
            frequencies = np.arange(size // 2 + 1) * fs / size
            expected = []
            for low, high in ((0.5, 4), (4, 8), (8, 13), (13, 30), (30, 70)):
                left = np.argmin(np.abs(frequencies - low))
                right = np.argmin(np.abs(frequencies - high))
                expected.append(np.log10(density[..., left : right + 1].sum(axis=-1) * fs / size))
            actual = features.bandpower_features(epochs, fs, end, win)
            np.testing.assert_allclose(actual, np.column_stack(expected), rtol=1e-12, atol=1e-12)

    def test_fusion_converts_elapsed_time_and_keeps_feature_order(self):
        eeg_ends, emg_ends = features.fusion_ends(1025, 9601, 256, 2400, 128, 1200)
        self.assertEqual((eeg_ends[0], eeg_ends[-1]), (128, 1024))
        self.assertEqual((emg_ends[0], emg_ends[-1]), (1200, 9600))
        self.assertEqual(emg_ends[3], 1228)  # 131 * 2400 / 256, arrotondato al campione
        np.testing.assert_array_equal(
            features.fuse_features(np.array([[3, 2], [1, 6]]), np.array([[7, 9], [8, 0]])),
            [[3, 2, 7, 9], [1, 6, 8, 0]],
        )


class PairedClassificationTests(unittest.TestCase):
    def test_single_modalities_use_paired_trials_and_mode_specific_windows(self):
        rng = np.random.default_rng(42)
        labels = np.tile(slda.CLASSES, 5)
        eeg_labels = np.r_[3, labels, 4]
        emg_labels = np.r_[1, 2, labels[::-1]]
        eeg = mat_data.Epochs(rng.normal(size=(2, 1793, len(eeg_labels))), eeg_labels, 256, -3.0)
        emg = mat_data.Epochs(rng.random(size=(1, 9601, len(emg_labels))), emg_labels, 2400, -2.0)
        pairs = mat_data.TrialPairs(np.arange(1, 26), np.arange(26, 1, -1))
        subject = mat_data.SubjectEpochs(eeg, emg, pairs)

        with patch.object(classification, "scan_windows", side_effect=lambda windows, *args, **kwargs: list(windows)) as scan:
            fused = classification.analyze_fusion(subject, 1.0, 42)
            eeg_only = classification.analyze_paired_windows(subject, 1.0, 42, mode="eeg")
            emg_only = classification.analyze_paired_windows(subject, 1.0, 42, mode="emg")

        # La prima finestra della fusione inizia a −2 s, 256 campioni dopo l'inizio EEG.
        eeg_overlap = eeg_only[256:1025]
        np.testing.assert_array_equal(np.concatenate((emg_only, eeg_overlap), axis=2), fused)
        expected_eeg = features.bandpower_features(eeg.values[:, :, pairs.eeg], 256, 256, 256)
        expected_emg = next(features.femg_windows(emg.values[:, :, pairs.emg], [2400], 2400))
        np.testing.assert_array_equal(eeg_only[0], expected_eeg)
        np.testing.assert_array_equal(emg_only[0], expected_emg)

        expected_folds = slda.make_folds(labels, 42)
        common_grid = (-2.0, np.arange(256, 1025))
        full_eeg_grid = (-3.0, np.arange(256, 1793))
        for call, (expected_start, expected_ends) in zip(
            scan.call_args_list, (common_grid, full_eeg_grid, common_grid), strict=True,
        ):
            _, actual_labels, folds, start, fs, win, ends = call.args
            np.testing.assert_array_equal(actual_labels, labels)
            np.testing.assert_array_equal(ends, expected_ends)
            self.assertEqual((start, fs, win), (expected_start, 256, 256))
            self.assertIs(call.kwargs["predict_fold"], slda.predict)
            for (train, test), (expected_train, expected_test) in zip(folds, expected_folds, strict=True):
                np.testing.assert_array_equal(train, expected_train)
                np.testing.assert_array_equal(test, expected_test)

    def test_all_windows_groups_trials_and_restores_prediction_order(self):
        labels = np.tile(slda.CLASSES, 5)
        trial_ids = np.arange(len(labels))
        ends = np.arange(128, 131)
        windows = [np.column_stack((trial_ids, np.full(len(labels), index))) for index in range(len(ends))]
        folds = [(train[::-1], test[::-1]) for train, test in slda.make_folds(labels, 42)]
        coverage = np.zeros((len(labels), len(ends)), dtype=int)

        def predict_fold(train, train_labels, test):
            train_trials = train[:, 0]
            test_trials, test_windows = test.T
            self.assertEqual(np.intersect1d(train_trials, test_trials).size, 0)
            np.testing.assert_array_equal(train_labels, labels[train_trials])
            np.add.at(coverage, (test_trials, test_windows), 1)
            return (labels[test_trials] - 1 + test_windows) % len(slda.CLASSES) + 1

        predictor = Mock(side_effect=predict_fold)
        result = slda.evaluate_all_windows(windows, labels, folds, -2.0, 256, 128, ends, predict_fold=predictor)

        self.assertEqual(predictor.call_count, len(folds))
        np.testing.assert_array_equal(coverage, 1)
        expected = (labels[:, None] - 1 + np.arange(len(ends))) % len(slda.CLASSES) + 1
        np.testing.assert_array_equal(result.predicted, expected)
        for fold, (_, test) in enumerate(folds, start=1):
            np.testing.assert_array_equal(result.fold_by_trial[test], fold)
        np.testing.assert_allclose(result.centers_s, -1.75 + np.arange(len(ends)) / 256)
        self.assertAlmostEqual(result.accuracy, 1 / len(ends))


class MatlabSldaTests(unittest.TestCase):
    @staticmethod
    def qis_reference(values):
        """Formula di QIS.m con autodecomposizione completa di Y'Y/n."""
        n, p = values.shape
        ratio = p / n
        bandwidth = min(ratio**2, 1 / ratio**2)**0.35 / p**0.35
        eigenvalues, vectors = np.linalg.eigh(values.T @ values / n)
        inverse = 1 / eigenvalues[-min(n, p):]
        inverse_columns = np.broadcast_to(inverse, (inverse.size, inverse.size))
        differences = inverse_columns - inverse_columns.T
        denominator = differences**2 + bandwidth**2 * inverse_columns**2
        theta = np.mean(inverse_columns * differences / denominator, axis=1)
        h_theta = np.mean(bandwidth * inverse_columns**2 / denominator, axis=1)
        amplitude = theta**2 + h_theta**2
        if p <= n:
            delta = 1 / (inverse * ((1 - ratio)**2 + 2 * ratio * (1 - ratio) * theta + ratio**2 * amplitude))
        else:
            null = np.full(p - n, 1 / ((ratio - 1) * inverse.mean()))
            delta = np.r_[null, 1 / (inverse * amplitude)]
        delta *= eigenvalues.sum() / delta.sum()
        return vectors @ np.diag(delta) @ vectors.T

    def test_qis_estimator_matches_weighted_matlab_formula(self):
        rng = np.random.default_rng(42)
        for n, p in ((9, 5), (5, 5), (5, 9)):
            with self.subTest(n=n, p=p):
                values = rng.normal(size=(n, p)) + 2
                n_trials, n_classes = 2 * n + 1, 2
                estimator = slda.MatlabQIS(n_trials, n_classes).fit(values)
                # Il prior uniforme applicato dalla LDA completa il peso MATLAB.
                actual = estimator.covariance_ / n_classes
                weight = (n - 1) / (n_trials - n_classes)
                np.testing.assert_allclose(actual, weight * self.qis_reference(values), rtol=1e-12, atol=1e-12)
                np.testing.assert_allclose(np.trace(actual), weight * np.sum(values**2) / n, rtol=1e-12)

    def test_qis_estimator_accepts_small_positive_eigenvalue(self):
        for values in (
            np.array([[1.0, 0.0], [0.0, 1e-8], [1.0, 0.0], [0.0, 1e-8]]),
            np.array([[1.0, 0.0, 0.0], [0.0, 1e-8, 0.0]]),
        ):
            with self.subTest(shape=values.shape):
                estimator = slda.MatlabQIS(n_trials=2 * len(values), n_classes=2).fit(values)
                np.testing.assert_allclose(
                    estimator.covariance_, self.qis_reference(values), rtol=1e-12, atol=0
                )

    def test_qis_recovers_positive_eigenvalue_lost_in_gram_matrix(self):
        spectral_values = np.array([[1.0, 0.0], [0.0, 1e-9], [1.0, 0.0], [0.0, 1e-9]])
        directions = np.array([[1.0, 1.0], [1.0, -1.0]]) / np.sqrt(2)
        values = spectral_values @ directions
        expected = directions.T @ self.qis_reference(spectral_values) @ directions

        np.testing.assert_allclose(slda._qis_covariance(values), expected, rtol=1e-12, atol=1e-12)

    def test_classifier_matches_matlab_weights_and_scores_with_unequal_class_sizes(self):
        rng = np.random.default_rng(17)
        labels = np.repeat([1, 3, 5], [5, 7, 9])
        classes = np.unique(labels)
        for p in (3, 9, 25):
            with self.subTest(p=p):
                scales = np.linspace(1, 4, p)
                train = (rng.normal(size=(labels.size, p)) + labels[:, None]) * scales
                test = (rng.normal(size=(12, p)) + 3) * scales
                groups = [train[labels == label] for label in classes]
                means = np.stack([group.mean(axis=0) for group in groups])
                pooled = sum((len(group) - 1) * self.qis_reference(group) for group in groups)
                pooled /= len(train) - len(classes)
                weights = np.linalg.solve(pooled, means.T)
                bias = -0.5 * (means * weights.T).sum(axis=1) + np.log(1 / len(classes))
                expected_scores = test @ weights + bias

                model = slda._fit(train, labels)
                np.testing.assert_array_equal(model.classes_, classes)
                np.testing.assert_allclose(model.coef_.T, weights, rtol=1e-11, atol=1e-12)
                np.testing.assert_allclose(model.intercept_, bias, rtol=1e-11, atol=1e-12)
                np.testing.assert_allclose(model.decision_function(test), expected_scores, rtol=1e-11, atol=1e-12)
                np.testing.assert_array_equal(slda.predict(train, labels, test), classes[expected_scores.argmax(axis=1)])


class MidFusionTests(unittest.TestCase):
    def test_latents_preserve_score_contrasts_on_test_trials(self):
        rng = np.random.default_rng(42)
        labels = np.repeat(slda.CLASSES, 10)
        train = rng.normal(size=(len(labels), 12))
        test = rng.normal(size=(7, 12))
        latent_train, latent_test = slda.slda_latents(train, labels, test)
        self.assertEqual(latent_train.shape, (len(train), 4))
        self.assertEqual(latent_test.shape, (len(test), 4))

        model = slda._fit(train, labels)
        train_scores = model.decision_function(train)
        test_scores = model.decision_function(test)
        train_with_intercept = np.column_stack((latent_train, np.ones(len(train))))
        test_with_intercept = np.column_stack((latent_test, np.ones(len(test))))
        reconstructed_weights = np.linalg.lstsq(
            train_with_intercept, train_scores[:, 1:] - train_scores[:, :1], rcond=None,
        )[0]
        np.testing.assert_allclose(
            test_with_intercept @ reconstructed_weights,
            test_scores[:, 1:] - test_scores[:, :1],
            atol=1e-12,
        )

    def test_mid_fusion_fits_each_modality_then_the_combined_latents(self):
        rng = np.random.default_rng(42)
        labels = np.repeat(slda.CLASSES, 10)
        train = rng.normal(size=(len(labels), 18))
        test = rng.normal(size=(7, 18))
        n_femg_features = 6
        with patch.object(slda, "_fit", wraps=slda._fit) as fit:
            predicted = slda.predict_mid_fusion(train, labels, test, n_femg_features=n_femg_features)

        femg_fit, eeg_fit, latent_fit = fit.call_args_list
        np.testing.assert_array_equal(femg_fit.args[0], train[:, :n_femg_features])
        np.testing.assert_array_equal(eeg_fit.args[0], train[:, n_femg_features:])
        self.assertEqual(latent_fit.args[0].shape, (len(train), 8))
        for call in fit.call_args_list:
            np.testing.assert_array_equal(call.args[1], labels)
        self.assertEqual(predicted.shape, (len(test),))
        self.assertTrue(np.isin(predicted, slda.CLASSES).all())


class EegLatentFusionTests(unittest.TestCase):
    def test_projects_only_eeg_and_classifies_with_original_femg(self):
        labels = np.repeat(slda.CLASSES, 2)
        train = np.arange(labels.size * 9).reshape(-1, 9)
        test = np.arange(100, 127).reshape(3, 9)
        n_femg_features = 4
        eeg_train = np.arange(len(train) * 4).reshape(-1, 4) / 10
        eeg_test = np.arange(len(test) * 4).reshape(-1, 4) / 20
        expected = np.array([3, 2, 2])

        with (
            patch.object(slda, "slda_latents", return_value=(eeg_train, eeg_test)) as project,
            patch.object(slda, "predict", return_value=expected) as classify,
        ):
            predicted = slda.predict_eeg_latent_fusion(
                train, labels, test, n_femg_features=n_femg_features,
            )

        project.assert_called_once()
        train_eeg, project_labels, test_eeg = project.call_args.args
        np.testing.assert_array_equal(train_eeg, train[:, n_femg_features:])
        np.testing.assert_array_equal(test_eeg, test[:, n_femg_features:])
        np.testing.assert_array_equal(project_labels, labels)

        classify.assert_called_once()
        fused_train, classify_labels, fused_test = classify.call_args.args
        np.testing.assert_array_equal(fused_train, np.column_stack((train[:, :n_femg_features], eeg_train)))
        np.testing.assert_array_equal(fused_test, np.column_stack((test[:, :n_femg_features], eeg_test)))
        np.testing.assert_array_equal(classify_labels, labels)
        np.testing.assert_array_equal(predicted, expected)


class LateFusionTests(unittest.TestCase):
    def test_predicts_from_mean_probabilities_of_two_modality_models(self):
        labels = np.repeat(slda.CLASSES, 2)
        train = np.arange(labels.size * 9).reshape(-1, 9)
        test = np.arange(100, 127).reshape(3, 9)
        femg = Mock(classes_=slda.CLASSES)
        eeg = Mock(classes_=slda.CLASSES)
        femg.predict_proba.return_value = np.array([
            [0.53, 0.03, 0.42, 0.01, 0.01],
            [0.60, 0.35, 0.03, 0.01, 0.01],
            [0.34, 0.61, 0.03, 0.01, 0.01],
        ])
        eeg.predict_proba.return_value = np.array([
            [0.03, 0.53, 0.42, 0.01, 0.01],
            [0.34, 0.61, 0.03, 0.01, 0.01],
            [0.60, 0.35, 0.03, 0.01, 0.01],
        ])

        with patch.object(slda, "_fit", side_effect=[femg, eeg]) as fit:
            predicted = slda.predict_late_fusion(train, labels, test, n_femg_features=4)

        for model, call, columns in zip((femg, eeg), fit.call_args_list, (slice(4), slice(4, None)), strict=True):
            np.testing.assert_array_equal(call.args[0], train[:, columns])
            np.testing.assert_array_equal(call.args[1], labels)
            np.testing.assert_array_equal(model.predict_proba.call_args.args[0], test[:, columns])
        np.testing.assert_array_equal(predicted, [3, 2, 2])


class MatLoaderTests(unittest.TestCase):
    """Esercita il caricamento dei MAT, lo screening e il pairing dei trial."""

    def test_loads_sub1_and_keeps_ground_out_of_screening(self):
        with TemporaryDirectory() as temp:
            recordings = Path(temp) / "data"
            folder = recordings / "Sub1"
            folder.mkdir(parents=True)
            rng = np.random.default_rng(42)
            eeg = rng.normal(size=(64, 1793, 3))
            eeg[31, :, :] = 5000
            eeg[0, 200, 1] = 200
            savemat(folder / "EEGextracted.mat", {
                "MATclasseeg": eeg, "markers": [1, 2, 3],
            })
            savemat(folder / "EMG_preproc.mat", {
                "MATclass_env": np.zeros((8, 2049, 3)), "markers": [1, 2, 3],
                "trial_blocks": [1, 1, 1], "Fs": 512,
            })
            loaded = mat_data.load_subject(1, recordings=recordings)

        np.testing.assert_array_equal(loaded.eeg.labels, [1, 3])
        self.assertEqual(loaded.eeg.values.shape, (64, 1793, 2))
        np.testing.assert_array_equal(loaded.emg.labels, [1, 2, 3])
        self.assertEqual(loaded.emg.values.shape, (8, 2049, 3))
        self.assertEqual((loaded.eeg.fs, loaded.emg.fs), (256, 512))
        self.assertEqual((loaded.eeg.start_s, loaded.emg.start_s), (-3.0, -2.0))
        np.testing.assert_array_equal(loaded.pairs.eeg, [0, 1])
        np.testing.assert_array_equal(loaded.pairs.emg, [0, 2])

    def test_iqr_pairs_original_rows_of_second_block_after_eeg_screening(self):
        labels = np.tile(np.arange(1, 6), 60)
        eeg = np.zeros((64, 2, 300))
        eeg[0, 0, 160] = 200
        env = np.zeros((8, 2, 150))
        env[0, 1, 5] = 1
        with TemporaryDirectory() as temp:
            recordings = Path(temp) / "data"
            emg_preproc_dir = Path(temp) / "emg_preproc"
            folder = recordings / "Sub4"
            emg_folder = emg_preproc_dir / folder.name
            folder.mkdir(parents=True)
            emg_folder.mkdir(parents=True)
            savemat(folder / "EEGextracted2.mat", {
                "MATclasseeg": eeg, "markers": labels,
            })
            savemat(emg_folder / "EMG_preproc.mat", {
                "MATclass_env": env, "markers": labels[150:],
                "trial_blocks": np.full(150, 2), "Fs": 2400,
            })
            loaded = mat_data.load_subject(4, recordings=recordings, emg_preproc_dir=emg_preproc_dir)
            without_exclusion = mat_data.load_subject(
                4, recordings=recordings, emg_preproc_dir=emg_preproc_dir, exclude_trials=False,
            )

        eeg_rows = np.delete(np.arange(300), 160)
        emg_rows = np.delete(np.arange(150, 300), 5)
        paired_rows = np.delete(np.arange(150, 300), [5, 10])
        self.assertEqual(loaded.eeg.values.shape[2], 299)
        np.testing.assert_array_equal(loaded.emg.labels, labels[emg_rows])
        np.testing.assert_array_equal(eeg_rows[loaded.pairs.eeg], paired_rows)
        np.testing.assert_array_equal(emg_rows[loaded.pairs.emg], paired_rows)
        np.testing.assert_array_equal(without_exclusion.pairs.eeg, np.arange(150, 300))
        np.testing.assert_array_equal(without_exclusion.pairs.emg, np.arange(150))
        np.testing.assert_array_equal(without_exclusion.emg.values, env)
        self.assertAlmostEqual(without_exclusion.eeg.values[0, 0, 160], 200 - 200 / 63)

    def test_iqr_pools_sub3_blocks_after_temporal_cutoff(self):
        labels = np.tile(np.arange(1, 6), 60)
        eeg = np.zeros((64, 2, 300))
        env = np.zeros((8, 2, 300))
        # Il taglio temporale rimuove i picchi che alzerebbero la soglia del primo canale.
        env[0, 1, :83] = 1
        env[0, 1, 150] = 1
        # Sul secondo canale il blocco 2 alza la soglia e conserva l'epoca all'indice 85.
        env[1, 1, 85] = 1
        env[1, 1, 150:] = 0.5
        cues = np.r_[np.linspace(700.0, 902.5, 83), np.linspace(903.0, 1090.0, 67)]
        xdf = [
            {"info": {"name": ["EEGstreamANTNeuro 000013"]}, "time_stamps": np.array([1000.0])},
            {"info": {"name": ["Stringstream"]}, "time_series": labels[:150].reshape(-1, 1),
             "time_stamps": 1000 + cues},
        ]
        with TemporaryDirectory() as temp, patch.object(mat_data, "load_xdf", return_value=(xdf, {})) as load:
            recordings = Path(temp) / "data"
            emg_preproc_dir = Path(temp) / "emg_preproc"
            folder = recordings / "Sub3"
            emg_folder = emg_preproc_dir / folder.name
            folder.mkdir(parents=True)
            emg_folder.mkdir(parents=True)
            savemat(folder / "EEGextracted2.mat", {
                "MATclasseeg": eeg, "markers": labels,
            })
            savemat(emg_folder / "EMG_preproc.mat", {
                "MATclass_env": env, "markers": labels, "trial_blocks": np.repeat([1, 2], 150), "Fs": 2400,
            })
            loaded = mat_data.load_subject(3, recordings=recordings, emg_preproc_dir=emg_preproc_dir)
            without_exclusion = mat_data.load_subject(
                3, recordings=recordings, emg_preproc_dir=emg_preproc_dir, exclude_trials=False,
            )
            self.assertEqual(load.call_args.args[0], folder / "block1.xdf")

        emg_rows = np.delete(np.arange(83, 300), 150 - 83)
        np.testing.assert_array_equal(loaded.eeg.labels, labels[83:])
        np.testing.assert_array_equal(loaded.emg.values, env[:, :, emg_rows])
        np.testing.assert_array_equal(loaded.pairs.eeg, emg_rows - 83)
        np.testing.assert_array_equal(loaded.pairs.emg, np.arange(emg_rows.size))
        np.testing.assert_array_equal(without_exclusion.emg.values, env[:, :, 83:])
        np.testing.assert_array_equal(without_exclusion.pairs.eeg, np.arange(217))
        np.testing.assert_array_equal(without_exclusion.pairs.emg, np.arange(217))

    def test_iqr_uses_matlab_midpoint_quartiles_and_a_strict_threshold(self):
        env = np.zeros((2, 2, 16))
        env[0, 1, :8] = np.r_[np.arange(7), 39.5] / 64
        env[1, 1, 8:] = np.r_[np.arange(7), 40] / 64
        labels = np.repeat([1, 2], 8)
        keep = mat_data._keep_emg_by_iqr(env, labels)
        np.testing.assert_array_equal(np.flatnonzero(~keep), [15])

    def test_fusion_crops_to_shared_cue_interval_and_keeps_pairs_in_order(self):
        eeg_values = np.arange(2 * 1793 * 3).reshape(2, 1793, 3)
        emg_values = np.arange(3 * 9601 * 2).reshape(3, 9601, 2)
        eeg = mat_data.Epochs(eeg_values, np.array([1, 2, 3]), 256, -3.0)
        emg = mat_data.Epochs(emg_values, np.array([3, 1]), 2400, -2.0)
        pairs = mat_data.TrialPairs(np.array([0, 2]), np.array([1, 0]))
        eeg_crops, emg_crops, start = mat_data.align_fusion_epochs(eeg, emg, pairs)
        self.assertEqual(start, -2.0)
        np.testing.assert_array_equal(eeg_crops, eeg_values[:, 256:1281, [0, 2]])
        np.testing.assert_array_equal(emg_crops, emg_values[:, :, [1, 0]])
