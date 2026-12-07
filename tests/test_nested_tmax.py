from pathlib import Path
import sys
import unittest
from unittest.mock import patch

import numpy as np

with patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "code"), *sys.path]):
    import main as classification
    import mat_data
    import slda


class NestedTmaxTests(unittest.TestCase):
    def setUp(self):
        self.labels = np.tile(slda.CLASSES, 10)
        self.folds = slda.make_folds(self.labels, 42)
        trial_ids = np.arange(len(self.labels))
        self.wrong_labels = self.labels % len(slda.CLASSES) + 1
        self.windows = []
        for fold_index in (0, 1):
            window_labels = self.wrong_labels.copy()
            correct = np.concatenate((self.folds[fold_index][1], self.folds[2][1]))
            window_labels[correct] = self.labels[correct]
            self.windows.append(np.column_stack((trial_ids, window_labels)))

    @staticmethod
    def predict_fold(train, labels, test):
        return test[:, 1]

    def evaluate(self, labels, predict_fold):
        return slda.evaluate_nested_tmax(
            iter(self.windows), labels, self.folds, -2.0, 256, 128, [128, 130],
            seed=42, predict_fold=predict_fold,
        )

    def test_selects_windows_by_fold_and_predicts_each_trial_once(self):
        coverage = np.zeros(len(self.labels), dtype=int)

        def predict_fold(train, labels, test):
            np.testing.assert_array_equal(labels, self.labels[train[:, 0]])
            self.assertEqual(np.intersect1d(train[:, 0], test[:, 0]).size, 0)
            if len(train) == len(self.folds[0][0]):
                np.add.at(coverage, test[:, 0], 1)
            return self.predict_fold(train, labels, test)

        result = self.evaluate(self.labels, predict_fold)

        np.testing.assert_array_equal(coverage, 1)
        np.testing.assert_allclose(result.tmax_s, -1.75 + np.array([2, 0, 0, 0, 0]) / 256)
        np.testing.assert_allclose(result.inner_accuracies, [0.5, 0.5, 0.25, 0.5, 0.5])
        np.testing.assert_allclose(result.test_accuracies, [0, 0, 1, 0, 0])
        self.assertAlmostEqual(result.accuracy, 0.2)
        for fold, (_, test) in enumerate(self.folds, start=1):
            np.testing.assert_array_equal(result.fold_by_trial[test], fold)
        expected = self.wrong_labels.copy()
        expected[self.folds[2][1]] = self.labels[self.folds[2][1]]
        np.testing.assert_array_equal(result.predicted, expected)

    def test_outer_test_labels_do_not_change_that_folds_selection(self):
        original = self.evaluate(self.labels, self.predict_fold)
        changed = self.labels.copy()
        test = self.folds[0][1]
        changed[test] = self.wrong_labels[test]
        rerun = self.evaluate(changed, self.predict_fold)
        self.assertEqual(rerun.tmax_s[0], original.tmax_s[0])
        self.assertEqual(rerun.inner_accuracies[0], original.inner_accuracies[0])
        self.assertEqual(rerun.test_accuracies[0], 1.0)

    def test_baseline_scan_keeps_first_window_at_a_tie(self):
        peak = slda.scan_windows(
            iter(self.windows), self.labels, self.folds, -2.0, 256, 128, [128, 130],
            predict_fold=self.predict_fold,
        )
        self.assertEqual(peak.time_s, -1.75)
        self.assertAlmostEqual(peak.accuracy, 0.4)
        np.testing.assert_array_equal(peak.predicted, self.windows[0][:, 1])

    def test_all_methods_have_same_nested_grid_and_partitions(self):
        labels = self.labels
        eeg = mat_data.Epochs(np.zeros((2, 1793, len(labels))), labels, 256, -3.0)
        emg = mat_data.Epochs(np.zeros((1, 9601, len(labels))), labels[::-1], 2400, -2.0)
        pairs = mat_data.TrialPairs(np.arange(len(labels)), np.arange(len(labels) - 1, -1, -1))
        subject = mat_data.SubjectEpochs(eeg, emg, pairs)

        for duration in classification.DURATIONS:
            expected_win = round(duration * eeg.fs)
            for mode in classification.METHOD_NAMES:
                with self.subTest(mode=mode, duration=duration):
                    with patch.object(classification, "evaluate_nested_tmax") as evaluate:
                        classification.analyze_paired_windows(
                            subject, duration, 42, mode=mode, nested_tmax=True,
                        )

                    _, used_labels, used_folds, origin, fs, win, ends = evaluate.call_args.args
                    np.testing.assert_array_equal(used_labels, labels)
                    self.assertEqual((origin, fs, win), (-2.0, 256, expected_win))
                    np.testing.assert_array_equal(ends, np.arange(expected_win, 1025))
                    self.assertEqual(evaluate.call_args.kwargs["seed"], 42)
                    for (train, test), (expected_train, expected_test) in zip(
                        used_folds, self.folds, strict=True,
                    ):
                        np.testing.assert_array_equal(train, expected_train)
                        np.testing.assert_array_equal(test, expected_test)


if __name__ == "__main__":
    unittest.main()
