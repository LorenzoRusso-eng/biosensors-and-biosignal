"""Caricamento delle epoche MATLAB e metadati del dataset distribuito."""

import csv
from dataclasses import dataclass
from math import ceil, gcd
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist


RECORDINGS = Path(__file__).resolve().parents[1] / "data" / "Recordings"
EEG_FS = 256
MRCP_FS = 16
EEG_START_S = -3.0
EMG_START_S = -2.0
SCALP_CHANNELS = np.r_[0:31, 32:64]
FUSION_SUBJECTS = (5, 6, 8, 9)


@dataclass(frozen=True)
class Epochs:
    """Epoche con assi canale, campione, trial e una classe per trial.

    EEG e MRCP sono in µV. L'inviluppo fEMG è adimensionale. `start_s` è
    il tempo del primo campione rispetto allo zero nativo dell'epoca.
    """

    values: np.ndarray
    labels: np.ndarray
    fs: int
    start_s: float


@dataclass(frozen=True)
class TrialPairs:
    """Indici dei trial accoppiati e posizione dello zero fEMG rispetto allo zero EEG."""

    eeg: np.ndarray
    emg: np.ndarray
    emg_offset_s: np.ndarray


@dataclass(frozen=True)
class SubjectEpochs:
    """Modalità di un soggetto e, per la fusione, indici EEG e fEMG accoppiati."""

    eeg: Epochs
    mrcp: Epochs
    emg: Epochs | None
    pairs: TrialPairs | None


def _mat_path(folder: Path, stem: str) -> Path:
    """Trova il file letto da `combine_data2.m`, privilegiando i blocchi riuniti."""
    for filename in (f"{stem}2.mat", f"{stem}.mat"):
        path = folder / filename
        if path.is_file():
            return path
    raise FileNotFoundError(f"{folder.name}: mancano {stem}.mat e {stem}2.mat")


def _epochs(variables: dict, name: str) -> np.ndarray:
    """Legge le epoche mantenendo gli assi MATLAB `X(canale,campione,trial)`."""
    values = variables[name]
    return np.asarray(values, dtype=np.float64)


def _labels(values: np.ndarray) -> np.ndarray:
    """Legge `markers` o `mark` mantenendo l'ordine e i codici MATLAB 1–5."""
    labels = values.ravel()
    return labels.astype(np.int64)


def screen_eeg(eeg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Applica `combine_data2.m` righe 103–119 alle epoche EEG in µV.

    Sottrae la media dei canali MATLAB [1:31 33:64] da tutti i canali,
    esclude i trial se uno di quei canali supera ±100 µV e ripete il CAR
    sui trial conservati. Restituisce anche i loro indici originali,
    usate per rimuovere le stesse epoche da MRCP ed etichette.
    """
    referenced = eeg - eeg[SCALP_CHANNELS].mean(axis=0, keepdims=True)
    keep = np.flatnonzero(np.all(np.abs(referenced[SCALP_CHANNELS]) <= 100, axis=(0, 1)))
    referenced = referenced[:, :, keep]
    referenced -= referenced[SCALP_CHANNELS].mean(axis=0, keepdims=True)
    return referenced, keep

def recover_onset_samples(cue: np.ndarray, onset: np.ndarray) -> np.ndarray:
    """Ritrova il termine MATLAB `onset1` di `gtec_pipeline_eeg.m`, righe 143–148.

    Per i soggetti della fusione le epoche `_mo` sono traslazioni delle
    corrispondenti epoche cue. Identifica lo spostamento entro ±0,5 s da
    quattro canali e verifica l'uguaglianza di tutti i campioni sovrapposti.
    Il risultato è in campioni EEG a 256 Hz, con segno positivo dopo il cue.
    """
    
    center = int(-EEG_START_S * EEG_FS)
    shifts = np.arange(-EEG_FS // 2, EEG_FS // 2 + 1)
    channels = np.array([0, 1, 5, 22])
    found = np.empty(len(cue), dtype=int)
    for index, (cue_trial, onset_trial) in enumerate(zip(cue, onset, strict=True)):
        candidates = cue_trial[channels[:, None], center + shifts]
        matches = shifts[np.all(candidates == onset_trial[channels, center, None], axis=0)]
        if len(matches) != 1:
            raise ValueError(f"EEG _mo: spostamento assente o ambiguo nel trial {index + 1}")
        shift = matches[0]
        start, stop = max(0, shift), min(cue.shape[-1], cue.shape[-1] + shift)
        if not np.array_equal(cue_trial[:, start:stop], onset_trial[:, start - shift : stop - shift]):
            raise ValueError(f"EEG _mo: sovrapposizione incompatibile nel trial {index + 1}")
        found[index] = shift
    return found

def load_subject(subject: int, alignment: str = "cue", recordings: Path = RECORDINGS) -> SubjectEpochs:
    """Carica EEG, MRCP e fEMG dalle variabili distribuite per un soggetto.

    EEG e MRCP usano `markers`. Per Sub4 `_mo`, le epoche conservano l'ordine
    delle righe 151–300 del cue. Per fEMG si leggono `MATclass_envrm` e `mark`
    a 512 Hz (Sub1) o 2400 Hz, nel riferimento nativo. Per Sub5, Sub6,
    Sub8 e Sub9 la verifica sugli XDF indica l'allineamento fEMG all'onset.
    Si intersecano le righe originali accettate e, per la fusione al cue,
    si ricava lo spostamento fEMG dalla differenza fra EEG cue e `_mo`.
    """

    # EEG and MRCP loading, cue centered (only sub 1 has 150/300 trials)
    folder = recordings / f"Sub{subject}"
    path = _mat_path(folder, "EEGextracted")
    names = ["MATclasseeg", "MATclassmrcp", "markers"]

    variables = loadmat(path, variable_names=names)
    eeg = _epochs(variables, "MATclasseeg")
    mrcp = _epochs(variables, "MATclassmrcp")
    markers = variables["markers"]
    n_trials = eeg.shape[2]

    labels = _labels(markers)

    eeg_car, eeg_rows = screen_eeg(eeg)
    eeg_epochs = Epochs(eeg_car, labels[eeg_rows], EEG_FS, EEG_START_S)
    mrcp_epochs = Epochs(mrcp[:, :, eeg_rows], labels[eeg_rows], MRCP_FS, EEG_START_S)

    del variables, eeg, mrcp

    # EMG loading, onset centered
    #     sub 1: only the first 150 trials
    #     sub 2: only the first 150 trials
    #     sub 3: first 15 minutes to exclude
    #     sub 4: only the last 150 trials but all 300 markers
    #     sub 3, 5-9: 450 markers (block 1, block 1, block 2)




    path = _mat_path(folder, "EMGextracted")
    names = ["MATclass_env", "markers"]
    variables = loadmat(path, variable_names=names)
    emg_fs = 512 if subject == 1 else 2400
    env = _epochs(variables, "MATclass_env")
    emg_labels = _labels(variables["markers"])

    if subject in (3, 5, 6, 7, 8, 9):
        emg_labels = emg_labels[150:]
    elif subject == 4:
        emg_labels = emg_labels[150:]
        
    emg_epochs = Epochs(env, emg_labels, emg_fs, EMG_START_S)
    pairs = None
    if pair:
        full = _epochs(variables, "MATclass_env")
        expected_markers = np.concatenate((labels[:150], labels))
        if full.shape[2] != 300 or n_trials != 300 or not np.array_equal(variables["markers"].ravel(), expected_markers):
            raise ValueError(f"{folder.name}: sequenza dei due blocchi EEG e fEMG incompatibile")
        emg_rows = recover_emg_rows(full, env)
        if not np.array_equal(labels[emg_rows], emg_labels):
            raise ValueError(f"{folder.name}: etichette EEG e fEMG discordanti dopo il pairing")
        common, paired_eeg, paired_emg = np.intersect1d(eeg_rows, emg_rows, assume_unique=True, return_indices=True)
        pairs = TrialPairs(paired_eeg, paired_emg, onset_s[common])
    return SubjectEpochs(eeg_epochs, mrcp_epochs, emg_epochs, pairs)


def align_fusion_epochs(eeg: Epochs, emg: Epochs, pairs: TrialPairs) -> tuple[np.ndarray, np.ndarray, float]:
    """Prepara origini uguali per `n_emg=round(n*Fsemg/Fseeg)` del MATLAB.

    Ogni epoca fEMG comincia a `start_s + emg_offset_s` nel tempo EEG.
    Si sceglie il primo istante comune su entrambe le griglie nominali,
    poi si taglia ciascun inviluppo dal campione nativo più vicino fino alla
    lunghezza disponibile per tutte le coppie. I campioni restano quelli dei MAT.
    """
    starts = emg.start_s + pairs.emg_offset_s
    common_fs = gcd(eeg.fs, emg.fs)
    start = ceil(max(eeg.start_s, starts.max()) * common_fs) / common_fs
    first_eeg = round((start - eeg.start_s) * eeg.fs)
    first_emg = np.floor((start - starts) * emg.fs + 0.5).astype(int)
    length = emg.values.shape[1] - first_emg.max()
    if length <= 0 or first_eeg >= eeg.values.shape[1]:
        raise ValueError("Le coppie EEG e fEMG non hanno un intervallo comune")
    eeg_values = eeg.values[:, first_eeg:, pairs.eeg]
    emg_values = np.stack([
        emg.values[:, first : first + length, row]
        for row, first in zip(pairs.emg, first_emg, strict=True)
    ], axis=2)
    return eeg_values, emg_values, start


def load_montage(recordings: Path = RECORDINGS) -> tuple[list[str], np.ndarray]:
    """Legge nomi e posizioni da `locs.ced`, l'input di `readlocs` in MATLAB.

    Le coordinate polari di EEGLAB diventano x/y con il naso verso +y.
    GND non ha coordinate. Gli indici restanti mantengono l'ordine dei MAT.
    """
    with (recordings / "Processing" / "locs.ced").open(encoding="utf-8", newline="") as source:
        rows = [row for row in csv.DictReader(source, delimiter="\t") if row["labels"] != "GND"]
    if [int(row["Number"]) - 1 for row in rows] != SCALP_CHANNELS.tolist():
        raise ValueError("locs.ced: ordine dei canali diverso da quello atteso nei MAT")
    angle = np.deg2rad([float(row["theta"]) for row in rows])
    radius = np.array([float(row["radius"]) for row in rows])
    xy = np.column_stack((radius * np.sin(angle), radius * np.cos(angle)))
    return [row["labels"] for row in rows], xy
