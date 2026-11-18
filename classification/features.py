"""Feature della baseline, con gli assi trial, canale e tempo."""

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d


MRCP_FS = 16
BANDS = {
    "Delta": (0.5, 4),
    "Theta": (4, 7),
    "Alpha": (8, 12),
    "Beta": (13, 30),
    "Gamma": (30, 70),
}


def mrcp(eeg: np.ndarray, fs: int) -> np.ndarray:
    lowpass = signal.butter(4, 5, "lowpass", fs=fs, output="sos")
    filtered = signal.sosfiltfilt(lowpass, eeg, axis=-1)
    return signal.resample_poly(filtered, 1, fs // MRCP_FS, axis=-1).astype(np.float32)


def band_power(eeg_car: np.ndarray, fs: int) -> list[np.ndarray]:
    power = []
    for low, high in BANDS.values():
        bandpass = signal.butter(4, (low, high), "bandpass", fs=fs, output="sos")
        filtered = signal.sosfiltfilt(bandpass, eeg_car, axis=-1).astype(np.float32)
        power.append(np.square(filtered, out=filtered))
    return power


def moving_mean(data: np.ndarray, size: int) -> np.ndarray:
    # Le differenze delle somme cumulative danno la media di tutte le finestre.
    cumulative = np.cumulative_sum(data, axis=-1, dtype=np.float64, include_initial=True)
    return ((cumulative[..., size:] - cumulative[..., :-size]) / size).astype(np.float32)


def emg_windows(emg: np.ndarray, fs: int, size: int) -> np.ndarray:
    mean = moving_mean(emg, size)
    n_windows = mean.shape[-1]
    maximum = maximum_filter1d(emg, size, axis=-1)[..., size // 2 : size // 2 + n_windows]
    slope = (emg[..., size - 1 :] - emg[..., :n_windows]) * (fs / (size - 1))
    variance = np.maximum(moving_mean(emg**2, size) - mean**2, 0)
    return np.concatenate((mean, maximum, slope, variance), axis=1).transpose(2, 0, 1).copy()


def bp_windows(power: list[np.ndarray], size: int) -> np.ndarray:
    n_trials, n_channels, n_samples = power[0].shape
    windows = np.empty((n_samples - size + 1, n_trials, n_channels * len(BANDS)), dtype=np.float32)
    for band, values in enumerate(power):
        columns = slice(band * n_channels, (band + 1) * n_channels)
        windows[:, :, columns] = moving_mean(values, size).transpose(2, 0, 1)
    return windows
