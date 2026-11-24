"""Caricamento delle epoche MATLAB e abbinamento dei trial EEG–fEMG."""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from pyxdf import load_xdf
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parents[1]
RECORDINGS = ROOT / "data"
EMG_PREPROC_DIR = ROOT / "results" / "emg_preproc"
MONTAGE_PATH = ROOT / "matlab code" / "locs.ced"
EEG_FS = 256
MRCP_FS = 16
EEG_START_S = -3.0
EMG_START_S = -2.0
SUB3_CUTOFF_S = 15 * 60
TRIALS_PER_BLOCK = 150
SCALP_CHANNELS = np.r_[0:31, 32:64]
FUSION_SUBJECTS = (1, 3, 4, 5, 6, 7, 8, 9)


@dataclass(frozen=True)
class Epochs:
    """Epoche con assi canale, campione, trial e una classe per trial.

    EEG e MRCP sono in µV. L'inviluppo fEMG è adimensionale. `start_s` è
    il tempo del primo campione rispetto al cue.
    """

    values: np.ndarray
    labels: np.ndarray
    fs: int
    start_s: float


@dataclass(frozen=True)
class TrialPairs:
    """Indici dei trial EEG e fEMG accoppiati al cue."""

    eeg: np.ndarray
    emg: np.ndarray


@dataclass(frozen=True)
class SubjectEpochs:
    """Modalità di un soggetto e, per la fusione, indici EEG e fEMG accoppiati."""

    eeg: Epochs
    mrcp: Epochs
    emg: Epochs | None
    pairs: TrialPairs | None


def _eeg_mat_path(folder: Path) -> Path:
    """Trova il MAT EEG, privilegiando i blocchi riuniti."""
    for filename in ("EEGextracted2.mat", "EEGextracted.mat"):
        path = folder / filename
        if path.is_file():
            return path
    raise FileNotFoundError(f"{folder.name}: mancano EEGextracted.mat e EEGextracted2.mat")


def _epochs(variables: dict, name: str) -> np.ndarray:
    """Legge le epoche mantenendo gli assi MATLAB `X(canale,campione,trial)`."""
    values = variables[name]
    return np.asarray(values, dtype=np.float64)


def _labels(values: np.ndarray) -> np.ndarray:
    """Legge i marker mantenendo l'ordine e i codici MATLAB 1–5."""
    labels = values.ravel()
    return labels.astype(np.int64)


def screen_eeg(eeg: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Applica `combine_data2.m` righe 103–119 alle epoche EEG in µV.

    Sottrae la media dei canali MATLAB [1:31 33:64] da tutti i canali,
    esclude i trial se uno di quei canali supera ±100 µV e ripete il CAR
    sui trial conservati. Restituisce anche i loro indici originali,
    usati per rimuovere le stesse epoche da MRCP ed etichette.
    """
    referenced = eeg - eeg[SCALP_CHANNELS].mean(axis=0, keepdims=True)
    keep = np.flatnonzero(np.all(np.abs(referenced[SCALP_CHANNELS]) <= 100, axis=(0, 1)))
    referenced = referenced[:, :, keep]
    referenced -= referenced[SCALP_CHANNELS].mean(axis=0, keepdims=True)
    return referenced, keep


def _sub3_block1_cues(folder: Path, labels: np.ndarray) -> np.ndarray:
    """Legge i cue in secondi dal primo campione EEG sincronizzato di block1."""
    eeg_name = "EEGstreamANTNeuro 000013"
    marker_name = "Stringstream"
    streams, _ = load_xdf(folder / "block1.xdf", select_streams=[{"name": eeg_name}, {"name": marker_name}])
    by_name = {stream["info"]["name"][0]: stream for stream in streams}
    markers = by_name[marker_name]
    xdf_labels = np.asarray(markers["time_series"], dtype=int).ravel()
    if not np.array_equal(xdf_labels, labels[:xdf_labels.size]):
        raise ValueError("Sub3: i marker XDF di block1 non corrispondono alle prime epoche EEG")
    return markers["time_stamps"] - by_name[eeg_name]["time_stamps"][0]


def _load_preprocessed_emg(folder: Path, eeg_labels: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    """Risale alle righe EEG dall'ordine dei marker nei blocchi fEMG completi."""
    path = folder / "EMG_preproc.mat"
    if not path.is_file():
        raise FileNotFoundError(f"Il file {path} è assente. Genera le epoche con code/EMG_preproc.m in MATLAB.")
    variables = loadmat(path, variable_names=["MATclass_env", "markers", "trial_blocks", "Fs"])

    blocks = _labels(variables["trial_blocks"])
    rows = np.empty_like(blocks)
    for block in np.unique(blocks):
        indices = np.flatnonzero(blocks == block)
        rows[indices] = TRIALS_PER_BLOCK * (block - 1) + np.arange(indices.size)

    env = _epochs(variables, "MATclass_env")
    if (
        env.shape[2] != rows.size
        or np.any((rows < 0) | (rows >= eeg_labels.size))
        or not np.array_equal(eeg_labels[rows], _labels(variables["markers"]))
    ):
        raise ValueError(f"{folder.name}: epoche fEMG e righe EEG originali incompatibili")
    return env, rows, int(variables["Fs"].item())


def _keep_emg_by_iqr(env: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """Riproduce la soglia di combine_data2.m sugli inviluppi normalizzati del soggetto."""
    peaks = env.max(axis=1)
    keep = np.ones(labels.size, dtype=bool)
    for phoneme in np.unique(labels):
        group = labels == phoneme
        class_peaks = peaks[:, group]
        q1, q3 = np.quantile(class_peaks, (0.25, 0.75), axis=1, method="hazen")
        limit = np.median(class_peaks, axis=1) + 9 * (q3 - q1)
        keep[group] = ~np.any(class_peaks > limit[:, None], axis=0)
    return keep


def load_subject(
    subject: int, recordings: Path = RECORDINGS, *, emg_preproc_dir: Path = EMG_PREPROC_DIR,
) -> SubjectEpochs:
    """Carica le epoche al cue, seleziona i trial e abbina EEG e fEMG."""
    if subject == 2:
        raise ValueError("Sub2 escluso per assenza di XDF con fEMG disponibile")

    folder = recordings / f"Sub{subject}"
    variables = loadmat(_eeg_mat_path(folder), variable_names=["MATclasseeg", "MATclassmrcp", "markers"])
    eeg = _epochs(variables, "MATclasseeg")
    mrcp = _epochs(variables, "MATclassmrcp")
    labels = _labels(variables["markers"])
    eeg_rows = np.arange(eeg.shape[2])
    del variables
    env, emg_rows, emg_fs = _load_preprocessed_emg(emg_preproc_dir / folder.name, labels)

    if subject == 3:
        cue_s = _sub3_block1_cues(folder, labels)
        keep = np.ones(eeg_rows.size, dtype=bool)
        # EEG e MRCP iniziano 3 s prima del cue, un secondo prima del fEMG.
        keep[:cue_s.size] = cue_s + EEG_START_S >= SUB3_CUTOFF_S
        eeg, mrcp, eeg_rows = eeg[:, :, keep], mrcp[:, :, keep], eeg_rows[keep]
        keep_emg = np.isin(emg_rows, eeg_rows)
        env, emg_rows = env[:, :, keep_emg], emg_rows[keep_emg]

    keep_emg = _keep_emg_by_iqr(env, labels[emg_rows])
    env, emg_rows = env[:, :, keep_emg], emg_rows[keep_emg]

    eeg_car, screened = screen_eeg(eeg)
    eeg_rows = eeg_rows[screened]
    eeg_epochs = Epochs(eeg_car, labels[eeg_rows], EEG_FS, EEG_START_S)
    mrcp_epochs = Epochs(mrcp[:, :, screened], labels[eeg_rows], MRCP_FS, EEG_START_S)
    emg_epochs = Epochs(env, labels[emg_rows], emg_fs, EMG_START_S) if emg_rows.size else None

    _, paired_eeg, paired_emg = np.intersect1d(eeg_rows, emg_rows, assume_unique=True, return_indices=True)
    pairs = TrialPairs(paired_eeg, paired_emg) if paired_eeg.size else None
    return SubjectEpochs(eeg_epochs, mrcp_epochs, emg_epochs, pairs)


def align_fusion_epochs(
    eeg: Epochs, emg: Epochs, pairs: TrialPairs,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Ritaglia i trial accoppiati nell'intervallo comune rispetto al cue."""
    start = max(eeg.start_s, emg.start_s)
    eeg_first = round((start - eeg.start_s) * eeg.fs)
    emg_first = round((start - emg.start_s) * emg.fs)
    eeg_span = eeg.values.shape[1] - eeg_first - 1
    emg_span = emg.values.shape[1] - emg_first - 1
    if min(eeg_span, emg_span) < 0:
        raise ValueError("Le epoche EEG e fEMG non hanno un intervallo comune")

    # Converte la durata comune in intervalli interi sulla griglia di ciascun segnale.
    eeg_stop = eeg_first + min(eeg_span, emg_span * eeg.fs // emg.fs) + 1
    emg_stop = emg_first + min(emg_span, eeg_span * emg.fs // eeg.fs) + 1
    eeg_values = eeg.values[:, eeg_first:eeg_stop, pairs.eeg]
    emg_values = emg.values[:, emg_first:emg_stop, pairs.emg]
    return eeg_values, emg_values, start


def load_montage(path: Path = MONTAGE_PATH) -> tuple[list[str], np.ndarray]:
    """Legge nomi e posizioni da `locs.ced`, l'input di `readlocs` in MATLAB.

    Le coordinate polari di EEGLAB diventano x/y con il naso verso +y.
    GND non ha coordinate. Gli indici restanti mantengono l'ordine dei MAT.
    """
    with path.open(encoding="utf-8", newline="") as source:
        rows = [row for row in csv.DictReader(source, delimiter="\t") if row["labels"] != "GND"]
    if [int(row["Number"]) - 1 for row in rows] != SCALP_CHANNELS.tolist():
        raise ValueError("locs.ced: ordine dei canali diverso da quello atteso nei MAT")
    angle = np.deg2rad([float(row["theta"]) for row in rows])
    radius = np.array([float(row["radius"]) for row in rows])
    xy = np.column_stack((radius * np.sin(angle), radius * np.cos(angle)))
    return [row["labels"] for row in rows], xy
