"""Feature dei classificatori MATLAB su epoche [canale, campione, trial]."""

from collections.abc import Iterable, Iterator
from math import floor

import numpy as np
from scipy.signal import periodogram
from scipy.signal.windows import hamming
from scipy.ndimage import maximum_filter1d


BANDS = {
    "Delta": (0.5, 4),
    "Theta": (4, 8),
    "Alpha": (8, 13),
    "Beta": (13, 30),
    "Gamma": (30, 70),
}


def sliding_ends(n_samples: int, win: int) -> range:
    """Traduce `n=win+1:size(data,2)-1` di `classifydata*.m` in indici da zero.

    `win` è la distanza in campioni fra gli estremi. L'ultimo campione
    dell'epoca è escluso dalla scansione di `classifydata.m` e
    `classifydata_emg.m`.
    """
    return range(win, n_samples - 1)


def _window(epochs: np.ndarray, end: int, win: int) -> np.ndarray:
    """Replica `data(:,n-win:n,:)` con entrambi gli estremi inclusi."""
    if win < 0 or not win <= end < epochs.shape[1]:
        raise ValueError(f"Finestra [{end - win}, {end}] fuori dall'epoca")
    return epochs[:, end - win : end + 1, :]


def mrcp_features(epochs: np.ndarray, end: int, win: int) -> np.ndarray:
    """Riproduce `classifydata.m` righe 91–100 sui MRCP salvati a 16 Hz.

    MATLAB fa `permute(X,[3 1 2])` e `X(:,:)`, ottenendo una riga per trial
    e tutte le colonne dei canali del primo campione, poi del secondo e così
    via. Le feature sono i campioni in µV. Il passa-basso a 5 Hz e il
    ricampionamento sono già rappresentati in `MATclassmrcp`.
    """
    samples = _window(epochs, end, win)
    n_channels, n_samples, n_trials = samples.shape
    return samples.reshape(n_channels * n_samples, n_trials, order="F").T


def femg_windows(epochs: np.ndarray, ends: Iterable[int], win: int) -> Iterator[np.ndarray]:
    """Riproduce le quattro funzioni attive di `classifydata_emg.m`.

    Per ogni finestra restituisce una matrice [trial, 4 × canali]. L'ordine
    delle colonne è quello dei blocchi MATLAB `FeatureMean`, `FeatureMax`,
    `FeatureSlope`, `FeatureVar` (righe 50–74 e 116–142). Per canale, le
    formule sono `mean(x,2)`, `max(x,[],2)`, `x(:,end,:)-x(:,1,:)` e
    `var(x,[],2)`. La slope è una differenza di ampiezza. La varianza è
    campionaria con divisore `win`, per `win+1` campioni. Le somme cumulative
    e i massimi mobili riusano il lavoro tra finestre in doppia precisione.
    Lo zero è il limite inferiore della varianza, anche con arrotondamento.
    """
    size = win + 1
    if not 1 <= size <= epochs.shape[1]:
        raise ValueError(f"Larghezza fEMG non valida: {size} campioni")
    env = np.asarray(epochs, dtype=np.float64)
    total = np.cumulative_sum(env, axis=1, include_initial=True)
    squared = np.cumulative_sum(env * env, axis=1, include_initial=True)
    maxima = maximum_filter1d(env, size, axis=1)

    for end in ends:
        if not win <= end < env.shape[1]:
            raise ValueError(f"Finestra fEMG [{end - win}, {end}] fuori dall'epoca")
        start = end - win
        window_sum = total[:, end + 1, :] - total[:, start, :]
        mean = window_sum / size
        maximum = maxima[:, start + size // 2, :]
        slope = env[:, end, :] - env[:, start, :]
        sum_squared = squared[:, end + 1, :] - squared[:, start, :]
        variance = np.maximum(sum_squared - window_sum * mean, 0) / win if win else np.zeros_like(mean)
        yield np.concatenate((mean, maximum, slope, variance), axis=0).T


def fixed_bandpower_end(fs: int) -> int:
    """Restituisce `n=round(3.74*Fs)` di `classifydata_bp2.m`, con indice da zero."""
    return floor(3.74 * fs + 0.5) - 1


def bandpower_features(epochs: np.ndarray, fs: int, end: int, win: int) -> np.ndarray:
    """Replica `classifydata_bp2.m` righe 32–43 e il ramo EEG della fusione.

    Per ciascun trial e canale la chiamata `bandpower(x,Fs,[fMin fMax])`
    equivale a `periodogram(x,hamming(L),L,Fs)` con L pari ai campioni
    della finestra. La PSD monolatera in µV²/Hz è integrata per rettangoli
    dal bin più vicino a fMin a quello più vicino a fMax, inclusi.
    Si applica `log10` alla potenza assoluta in µV². Le colonne rispettano
    `[delta' theta' alpha' beta' gamma']`, quindi tutti i canali per banda.
    """
    samples = _window(epochs, end, win)
    size = samples.shape[1]
    frequencies, density = periodogram(
        samples, fs=fs, window=hamming(size, sym=True), nfft=size,
        detrend=False, return_onesided=True, scaling="density", axis=1,
    )
    boundaries = np.array(list(BANDS.values()))
    bins = np.abs(frequencies[:, None, None] - boundaries).argmin(axis=0)
    power = np.concatenate([density[:, low : high + 1, :].sum(axis=1) for low, high in bins], axis=0)
    with np.errstate(divide="ignore"):
        return np.log10(power * (fs / size)).T


def fusion_ends(
    eeg_samples: int, emg_samples: int, eeg_fs: int, emg_fs: int, eeg_win: int, emg_win: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Costruisce gli indici da passare a `classifydata_emg_eeg.m` (righe 28–62).

    Le due epoche di ingresso partono dallo stesso tempo. Il chiamante usa
    tutti gli `n` EEG per cui entrambe le finestre sono complete. Manteniamo
    il calcolo MATLAB a base uno `n_emg=round(n*Fsemg/Fseeg)` prima di
    convertire gli estremi dei due segnali in indici Python.
    """
    eeg_ends = np.arange(eeg_win, eeg_samples)
    emg_ends = np.floor((eeg_ends + 1) * emg_fs / eeg_fs + 0.5).astype(int) - 1
    complete = (emg_win <= emg_ends) & (emg_ends < emg_samples)
    return eeg_ends[complete], emg_ends[complete]


def fuse_features(emg: np.ndarray, eeg_bp: np.ndarray) -> np.ndarray:
    """Replica `[Xtrain Xtrainm Xtrains Xtrainv Xtrain_eeg]`, righe 83–84.

    `emg` contiene già i quattro blocchi fEMG nel loro ordine. Seguono le
    log-potenze EEG. La stessa riga dei due input rappresenta lo stesso trial.
    """
    return np.concatenate((emg, eeg_bp), axis=1)
