"""Dagli XDF alle epoche EEG e fEMG del §6 della consegna."""

import argparse
from pathlib import Path

import mne
import numpy as np
import pyxdf
from mne_icalabel.iclabel import iclabel_label_components
from scipy import signal, stats
from scipy.ndimage import uniform_filter1d
from threadpoolctl import threadpool_limits


ROOT = Path(__file__).resolve().parents[1]
RECORDINGS = ROOT / "data" / "Recordings"
EEG_FS = 256
EEG_INTERVAL = (-3, 4)
EMG_INTERVAL = (-2, 2)
TEMPORAL_CHANNELS = ("T7", "T8", "FT7", "FT8", "TP7", "TP8")


def read_montage():
    with (RECORDINGS / "Processing" / "locs.ced").open() as file:
        rows = [line.split() for line in file.readlines()[1:]]
    channels = [row[1] for row in rows if row[1] != "GND"]
    picks = [int(row[0]) - 1 for row in rows if row[1] != "GND"]
    theta, radius, x, y, z = np.array([rows[index][2:7] for index in picks], float).T
    # In EEGLAB X punta verso il naso, Y verso l'orecchio sinistro.
    xyz_m = np.column_stack((-y, x, z)) / 1000
    montage = mne.channels.make_dig_montage(dict(zip(channels, xyz_m)), coord_frame="head")
    angle = np.deg2rad(theta)
    xy = np.column_stack((radius * np.sin(angle), radius * np.cos(angle)))
    return channels, picks, montage, xy


def filter_signal(data: np.ndarray, fs: int, low: float, high: float) -> np.ndarray:
    if high < fs / 2:
        band = signal.butter(4, (low, high), "bandpass", fs=fs, output="sos")
    else:
        band = signal.butter(4, low, "highpass", fs=fs, output="sos")
    sections = [band]
    for frequency in np.arange(50, min(high + 1, fs / 2), 50):
        b, a = signal.iirnotch(frequency, Q=30, fs=fs)
        sections.append(signal.tf2sos(b, a))
    return signal.sosfiltfilt(np.concatenate(sections), data, axis=-1)


def clean_eeg(data_volts, fs, channels, montage, seed):
    filtered = filter_signal(data_volts, fs, 0.5, 70)
    resampled = signal.resample_poly(filtered, 1, fs // EEG_FS, axis=-1, window=("kaiser", 5))
    del filtered
    info = mne.create_info(channels, EEG_FS, "eeg")
    raw = mne.io.RawArray(resampled, info, verbose=False)
    raw.set_montage(montage)
    raw.set_eeg_reference("average", verbose=False)
    with raw.info._unlock():
        raw.info["highpass"] = 0.5
        raw.info["lowpass"] = 70.0

    ica = mne.preprocessing.ICA(
        n_components=0.99999,
        method="picard",
        fit_params={"extended": True, "ortho": False, "tol": 1e-5},
        max_iter=500,
        rng=seed,
    )
    ica.fit(raw, decim=8, verbose=False)
    probabilities = iclabel_label_components(raw, ica, backend="onnx")
    peak_channels = np.asarray(channels)[np.abs(ica.get_components()).argmax(axis=0)]
    artifacts = (probabilities[:, [1, 2, 5]] >= 0.8).any(axis=1)
    temporal_muscle = (probabilities[:, 1] >= 0.5) & np.isin(peak_channels, TEMPORAL_CHANNELS)
    ica.exclude = np.flatnonzero(artifacts | temporal_muscle).tolist()
    print(f"    ICA: {ica.n_iter_} iterazioni, {len(ica.exclude)}/{ica.n_components_} componenti rimosse", flush=True)
    ica.apply(raw, verbose=False)
    return raw.get_data(units="uV")


def movement_onsets(envelope: np.ndarray, times: np.ndarray, cues: np.ndarray) -> np.ndarray:
    amplitude = envelope.max(axis=0)
    onsets = np.full(len(cues), np.nan)
    for trial, cue in enumerate(cues):
        start = np.searchsorted(times, cue - 0.5)
        stop = np.searchsorted(times, cue + 0.5, side="right")
        window = amplitude[start:stop]
        above_threshold = np.flatnonzero(window > 0.2 * window.max())
        if above_threshold.size:
            onsets[trial] = times[start + above_threshold[0]]
    return onsets


def extract_epochs(data, times, references, fs, interval):
    offsets = np.arange(interval[0] * fs, interval[1] * fs) / fs
    rows = np.flatnonzero((references + offsets[0] >= times[0]) & (references + offsets[-1] <= times[-1]))
    epoch_times = references[rows, None] + offsets
    epochs = np.empty((len(rows), len(data), len(offsets)), dtype=np.float32)
    for channel, samples in enumerate(data):
        epochs[:, channel, :] = np.interp(epoch_times, times, samples)
    return epochs, rows


def process_block(path, skip_seconds, alignment, channels, picks, montage, seed):
    streams, _ = pyxdf.load_xdf(path)
    streams = {stream["info"]["name"][0]: stream for stream in streams}
    eeg = streams["EEGstreamANTNeuro 000013"]
    emg = streams["UB-2009.07.07"]
    markers = streams["Stringstream"]
    eeg_fs = int(float(eeg["info"]["nominal_srate"][0]))
    emg_fs = int(float(emg["info"]["nominal_srate"][0]))
    eeg_times = eeg["time_stamps"]
    emg_times = emg["time_stamps"]
    first_time = eeg_times[0] + skip_seconds
    eeg_offset = np.searchsorted(eeg_times, first_time)
    emg_offset = np.searchsorted(emg_times, first_time) if skip_seconds else 0
    cues = markers["time_stamps"]
    labels = np.asarray(markers["time_series"], dtype=int).ravel()
    references = cues

    emg_epochs = np.empty((0, 8, 4 * emg_fs), dtype=np.float32)
    emg_rows = np.empty(0, dtype=int)
    if len(emg_times):
        emg_filtered = filter_signal(emg["time_series"][emg_offset:].T, emg_fs, 20, 400)
        mean_square = uniform_filter1d(emg_filtered**2, round(0.1 * emg_fs), axis=-1, mode="nearest")
        envelope = np.sqrt(np.maximum(mean_square, 0))
        emg_times = emg_times[emg_offset:]
        if alignment == "onset":
            # Il taglio di Sub3 precede anche la ricerca dell'onset.
            references = np.full(len(cues), np.nan)
            searchable = (cues - 0.5 >= emg_times[0]) & (cues + 0.5 <= emg_times[-1])
            references[searchable] = movement_onsets(envelope, emg_times, cues[searchable])
        emg_epochs, emg_rows = extract_epochs(envelope, emg_times, references, emg_fs, EMG_INTERVAL)
        del emg_filtered, mean_square, envelope
    elif alignment == "onset":
        references = np.full(len(cues), np.nan)

    # I campioni ANT negli XDF sono in volt (confronto con le epoche MAT).
    data_volts = eeg["time_series"][eeg_offset:, picks].T
    cleaned = clean_eeg(data_volts, eeg_fs, channels, montage, seed)
    resampled_times = eeg_times[eeg_offset::eeg_fs // EEG_FS]
    eeg_epochs, eeg_rows = extract_epochs(cleaned, resampled_times, references, EEG_FS, EEG_INTERVAL)
    return {
        "labels": labels,
        "block": np.full(len(cues), path.stem),
        "cue_s": cues,
        "reference_s": references,
        "eeg": eeg_epochs,
        "eeg_rows": eeg_rows,
        "emg": emg_epochs,
        "emg_rows": emg_rows,
    }, emg_fs


def screen_epochs(trials):
    eeg_ok = (np.abs(trials["eeg"]) <= 100).all(axis=(1, 2))
    trials["eeg"] = trials["eeg"][eeg_ok]
    trials["eeg_rows"] = trials["eeg_rows"][eeg_ok]

    emg = trials["emg"]
    channels_ok = stats.skew(emg, axis=(0, 2), bias=False) >= 1 if len(emg) else np.zeros(emg.shape[1], bool)
    emg = emg[:, channels_ok]
    if len(emg):
        peaks = emg.max(axis=-1)
        quartiles = np.quantile(peaks, [0.25, 0.5, 0.75], axis=0)
        emg_ok = (np.abs(peaks - quartiles[1]) <= 9 * (quartiles[2] - quartiles[0])).all(axis=1)
        emg = emg[emg_ok]
        emg /= emg.max(axis=(0, 2), keepdims=True)
        trials["emg_rows"] = trials["emg_rows"][emg_ok]
    trials["emg"] = emg
    trials["emg_channels"] = np.arange(1, 16, 2)[channels_ok]


def process_subject(subject, alignment, seed, output, channels, picks, montage, xy):
    blocks = []
    offset = 0
    for path in sorted((RECORDINGS / f"Sub{subject}").glob("block*.xdf")):
        print(f"  {path.stem}", flush=True)
        skip_seconds = 900 if subject == 3 and path.stem == "block1" else 0
        block, emg_fs = process_block(path, skip_seconds, alignment, channels, picks, montage, seed)
        block["eeg_rows"] += offset
        block["emg_rows"] += offset
        offset += len(block["labels"])
        blocks.append(block)

    trials = {name: np.concatenate([block[name] for block in blocks]) for name in blocks[0]}
    screen_epochs(trials)
    path = output / f"Sub{subject}.npz"
    temporary = path.with_suffix(".tmp.npz")
    np.savez(
        temporary,
        **trials,
        eeg_channels=channels,
        eeg_xy=xy,
        eeg_fs=EEG_FS,
        emg_fs=emg_fs,
        eeg_start_s=EEG_INTERVAL[0],
        emg_start_s=EMG_INTERVAL[0],
        ica_seed=seed,
    )
    temporary.replace(path)
    print(f"  {len(trials['eeg'])} epoche EEG, {len(trials['emg'])} epoche fEMG -> {path.name}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subjects", type=int, nargs="*", default=[5], help="numeri dei soggetti (default: 5)")
    parser.add_argument("--alignment", choices=("cue", "onset"), default="cue")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    output = ROOT / "results" / "preprocessing" / args.alignment
    output.mkdir(parents=True, exist_ok=True)
    channels, picks, montage, xy = read_montage()
    with threadpool_limits(limits=1, user_api="blas"):
        for subject in args.subjects:
            print(f"Sub{subject} ({args.alignment})", flush=True)
            if subject == 2 and args.alignment == "onset":
                print("  Nessun blocco XDF con fEMG.", flush=True)
                continue
            process_subject(subject, args.alignment, args.seed, output, channels, picks, montage, xy)


if __name__ == "__main__":
    main()
