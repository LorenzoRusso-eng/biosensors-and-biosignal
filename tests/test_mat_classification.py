from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
from scipy.io import savemat

from classification import features, mat_data


class MatlabFeatureTests(unittest.TestCase):
    """Confronti con le formule MATLAB espresse direttamente su piccoli input."""

    def test_mrcp_preserves_matlab_column_order(self):
        matlab = np.arange(3 * 6 * 2).reshape(3, 6, 2, order="F")
        matlab_window = matlab[:, 1:5, :].transpose(2, 0, 1)
        expected = matlab_window.reshape(2, -1, order="F")
        actual = features.mrcp_features(matlab, end=4, win=3)
        np.testing.assert_array_equal(actual, expected)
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

    def test_fusion_rounds_matlab_indices_and_keeps_feature_order(self):
        eeg_ends, emg_ends = features.fusion_ends(1025, 9601, 256, 2400, 128, 1200)
        self.assertEqual((eeg_ends[0], eeg_ends[-1]), (128, 1023))
        self.assertEqual(emg_ends[3], 1237)  # MATLAB round(132 * 2400 / 256) = 1238
        np.testing.assert_array_equal(
            features.fuse_features(np.array([[3, 2], [1, 6]]), np.array([[7, 9], [8, 0]])),
            [[3, 2, 7, 9], [1, 6, 8, 0]],
        )


class MatLoaderTests(unittest.TestCase):
    """Esercita il percorso dei MAT e la provenienza delle righe ridotte."""

    def test_loads_sub1_and_keeps_ground_out_of_screening(self):
        with TemporaryDirectory() as temp:
            recordings = Path(temp)
            folder = recordings / "Sub1"
            folder.mkdir()
            eeg = np.zeros((64, 1793, 3))
            eeg[31, :, :] = 5000
            eeg[0, 200, 1] = 200
            mrcp = np.broadcast_to(np.arange(3), (64, 113, 3))
            savemat(folder / "EEGextracted.mat", {"MATclasseeg": eeg, "MATclassmrcp": mrcp, "markers": [1, 2, 3]})
            savemat(folder / "EMGextracted.mat", {
                "MATclass_envrm": np.zeros((8, 2049, 2)), "mark": [3, 1], "markers": [1, 2, 3, 4],
            })
            loaded = mat_data.load_subject(1, recordings=recordings)

        np.testing.assert_array_equal(loaded.eeg.labels, [1, 3])
        self.assertEqual(loaded.eeg.values.shape, (64, 1793, 2))
        self.assertEqual(loaded.mrcp.values.shape, (64, 113, 2))
        np.testing.assert_array_equal(loaded.mrcp.values[0, 0, :], [0, 2])
        np.testing.assert_array_equal(loaded.emg.labels, [3, 1])
        self.assertEqual(loaded.emg.values.shape, (8, 2049, 2))
        self.assertEqual((loaded.eeg.fs, loaded.mrcp.fs, loaded.emg.fs), (256, 16, 512))
        self.assertEqual((loaded.eeg.start_s, loaded.emg.start_s), (-3.0, -2.0))
        self.assertIsNone(loaded.pairs)

    def test_recovers_original_emg_rows_by_waveform(self):
        rng = np.random.default_rng(42)
        full = rng.uniform(size=(8, 101, 6))
        keep = [0, 2, 5]
        reduced = full[:, :, keep] * rng.uniform(0.5, 2, size=(8, 1, 3))
        np.testing.assert_array_equal(mat_data.recover_emg_rows(full, reduced), keep)
        full[:, :, 1] = full[:, :, 0]
        with self.assertRaisesRegex(ValueError, "ambigua"):
            mat_data.recover_emg_rows(full, reduced)

    def test_onset_shift_recovers_matlab_translation(self):
        rng = np.random.default_rng(42)
        continuous = rng.normal(size=(64, 2049, 2))
        cue = continuous[:, 128 : 128 + 1793, :]
        onset = np.stack((continuous[:, :1793, 0], continuous[:, 256:, 1]), axis=2)
        np.testing.assert_array_equal(mat_data.recover_onset_samples(cue, onset), [-128, 128])
        onset[63, 3, 1] += 1
        with self.assertRaisesRegex(ValueError, "sovrapposizione"):
            mat_data.recover_onset_samples(cue, onset)

    def test_fusion_crops_start_per_trial_without_changing_samples(self):
        eeg_values = np.arange(2 * 1793 * 3).reshape(2, 1793, 3)
        emg_values = np.arange(3 * 9601 * 2).reshape(3, 9601, 2)
        eeg = mat_data.Epochs(eeg_values, np.array([1, 2, 3]), 256, -3.0)
        emg = mat_data.Epochs(emg_values, np.array([3, 1]), 2400, -2.0)
        pairs = mat_data.TrialPairs(np.array([0, 2]), np.array([1, 0]), np.array([-0.5, 0.5]))
        x, env, start = mat_data.align_fusion_epochs(eeg, emg, pairs)
        self.assertEqual(start, -1.5)
        np.testing.assert_array_equal(x, eeg_values[:, 384:, [0, 2]])
        self.assertEqual(env.shape, (3, 7201, 2))
        np.testing.assert_array_equal(env[:, :, 0], emg_values[:, 2400:, 1])
        np.testing.assert_array_equal(env[:, :, 1], emg_values[:, :7201, 0])
