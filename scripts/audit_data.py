"""Ispeziona i file originali senza modificarli e salva un inventario JSON.

Esecuzione: uv run --group audit python scripts/audit_data.py
Le statistiche XDF usano tutti i campioni; solo gli estremi di ogni chunk sono
conservati in memoria per la sincronizzazione degli orologi. Nessun ricampionamento
o filtro viene applicato. Le epoche MAT vengono caricate un file alla volta.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pyxdf
import scipy
from scipy.io import loadmat
from scipy.stats import skew


ROOT = Path(__file__).resolve().parents[1]


def counts(values: Any) -> dict[str, int]:
    return dict(sorted(Counter(str(v) for v in values).items()))


def numeric_summary(data: np.ndarray) -> dict[str, Any]:
    flat = data.ravel(order="K")
    finite = np.isfinite(flat)
    good = flat if finite.all() else flat[finite]
    result = {
        "shape": list(data.shape),
        "dtype": str(data.dtype),
        "elements": int(data.size),
        "nan": int(np.isnan(flat).sum()),
        "infinite": int(np.isinf(flat).sum()),
        "zeros": int(np.count_nonzero(flat == 0)),
        "min_finite": float(good.min()) if good.size else None,
        "max_finite": float(good.max()) if good.size else None,
    }
    if data.ndim == 3:
        channel_ranges = [(float(np.min(c)), float(np.max(c))) for c in data]
        result["constant_channels_1based"] = [
            i + 1 for i, (lo, hi) in enumerate(channel_ranges) if lo == hi
        ]
        result["zero_channels_1based"] = [
            i + 1 for i, (lo, hi) in enumerate(channel_ranges) if lo == hi == 0
        ]
        result["zero_trials_1based"] = (
            np.flatnonzero(np.all(data == 0, axis=(0, 1))) + 1
        ).tolist()
        result["channel_min_finite"] = [
            lo if np.isfinite(lo) else None for lo, _ in channel_ranges
        ]
        result["channel_max_finite"] = [
            hi if np.isfinite(hi) else None for _, hi in channel_ranges
        ]
    return result


def inspect_mat(path: Path) -> dict[str, Any]:
    content = loadmat(path, verify_compressed_data_integrity=True)
    variables = {}
    for name, data in content.items():
        if name.startswith("__"):
            continue
        item = numeric_summary(data)
        if name in {"mark", "markers"}:
            values = data.ravel().tolist()
            item["values"] = values
            item["class_counts"] = counts(values)
        if name in {"MATclass_env", "MATclass_envrm"}:
            item["channel_skewness_bias_corrected"] = [
                float(s) if np.isfinite(s) else None
                for c in data
                for s in [skew(c.ravel(), bias=False)]
            ]
        variables[name] = item

    checks = []
    for array_name, data in content.items():
        if not isinstance(data, np.ndarray) or data.ndim != 3:
            continue
        label_name = "mark" if array_name == "MATclass_envrm" else "markers"
        if array_name in content and label_name in content:
            n_trials = content[array_name].shape[-1]
            n_labels = content[label_name].size
            checks.append({
                "array": array_name,
                "labels": label_name,
                "trials": n_trials,
                "label_count": n_labels,
                "matches": n_trials == n_labels,
            })

    # Riproduce solo lo screening CAR/100 del codice MATLAB, senza rimuovere dati.
    screening = None
    if "MATclasseeg" in content:
        eeg = content["MATclasseeg"]
        keep = np.arange(eeg.shape[0]) != 31
        rejected = []
        for i in range(eeg.shape[2]):
            epoch = eeg[:, :, i]
            car = epoch - epoch[keep].mean(axis=0)
            if np.any(np.abs(car[keep]) > 100):
                rejected.append(i)
        labels = content["markers"].ravel()
        screening = {
            "threshold_in_stored_units": 100,
            "car_excludes_channel_1based": 32,
            "rejected_trials_1based": [i + 1 for i in rejected],
            "remaining_trials": int(eeg.shape[2] - len(rejected)),
            "remaining_class_counts": counts(np.delete(labels, rejected).tolist()),
        }
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "format": content["__header__"].decode("ascii", errors="replace"),
        "variables": variables,
        "label_checks": checks,
        "eeg_screening": screening,
    }


def first(info: dict, key: str, default: Any = None) -> Any:
    value = info.get(key, [default])
    return value[0] if isinstance(value, list) and value else value


class CaptureWarnings(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.messages: list[dict[str, str]] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.messages.append({"level": record.levelname, "message": record.getMessage()})


def inspect_xdf(path: Path) -> dict[str, Any]:
    stats: dict[int, dict[str, Any]] = {}
    callback_errors: list[str] = []

    def on_chunk(values: Any, stamps: np.ndarray, header: dict, stream_id: int):
        try:
            info = header["info"]
            n = len(stamps)
            if n == 0:
                return values, stamps, header
            rate = float(first(info, "nominal_srate", 0))
            s = stats.setdefault(stream_id, {
                "sample_count": 0, "nonfinite_timestamps": 0,
                "non_increasing_raw_timestamps": 0, "raw_gaps_over_threshold": 0,
                "raw_gap_threshold_s": max(0.01, 5 / rate) if rate else None,
                "max_raw_timestamp_delta_s": 0.0,
            })
            deltas = np.diff(stamps)
            if "last_raw_timestamp" in s:
                deltas = np.concatenate(([stamps[0] - s["last_raw_timestamp"]], deltas))
            s["nonfinite_timestamps"] += int((~np.isfinite(stamps)).sum())
            s["non_increasing_raw_timestamps"] += int((deltas <= 0).sum())
            if deltas.size:
                s["max_raw_timestamp_delta_s"] = max(
                    s["max_raw_timestamp_delta_s"], float(np.max(deltas))
                )
                if rate:
                    s["raw_gaps_over_threshold"] += int((deltas > s["raw_gap_threshold_s"]).sum())
            s.setdefault("first_raw_timestamp", float(stamps[0]))
            s["last_raw_timestamp"] = float(stamps[-1])
            s["sample_count"] += n
            if first(info, "channel_format") == "string":
                return values, stamps, header
            if values.shape != (n, int(first(info, "channel_count"))):
                raise ValueError(f"Unexpected chunk shape: {values.shape}, {n} samples")
            lo, hi = np.min(values, axis=0), np.max(values, axis=0)
            nan = np.isnan(values).sum(axis=0)
            inf = np.isinf(values).sum(axis=0)
            zero = (values == 0).sum(axis=0)
            if "channel_min" not in s:
                s.update(channel_min=lo, channel_max=hi, channel_nan=nan,
                         channel_infinite=inf, channel_zeros=zero)
            else:
                s["channel_min"] = np.minimum(s["channel_min"], lo)
                s["channel_max"] = np.maximum(s["channel_max"], hi)
                s["channel_nan"] += nan
                s["channel_infinite"] += inf
                s["channel_zeros"] += zero
            # Copie piccole: le viste manterrebbero in memoria il chunk completo.
            indices = [0, n - 1] if n > 1 else [0]
            return values[indices].copy(), stamps[indices].copy(), header
        except Exception as error:
            callback_errors.append(str(error))
            raise

    capture = CaptureWarnings()
    logger = logging.getLogger("pyxdf.pyxdf")
    logger.addHandler(capture)
    try:
        streams, _ = pyxdf.load_xdf(
            path, on_chunk=on_chunk, dejitter_timestamps=False, verbose=False
        )
    finally:
        logger.removeHandler(capture)
    if callback_errors:
        raise ValueError(callback_errors)
    result = []
    marker_streams = []
    for stream in streams:
        info = stream["info"]
        stream_id = info["stream_id"]
        s = stats.get(stream_id, {"sample_count": 0})
        footer = stream.get("footer", {}).get("info", {})
        footer_count = first(footer, "sample_count")
        row = {
            "stream_id": stream_id,
            "name": first(info, "name"),
            "type": first(info, "type"),
            "channel_count": int(first(info, "channel_count")),
            "channel_format": first(info, "channel_format"),
            "nominal_srate": float(first(info, "nominal_srate")),
            "footer_sample_count": int(footer_count) if footer_count is not None else None,
            "sample_count_matches_footer": (
                int(footer_count) == s["sample_count"] if footer_count is not None else None
            ),
            "stats_all_samples": s,
            "channel_metadata": first(info, "desc"),
        }
        timestamps = stream["time_stamps"]
        row["synchronized_first_timestamp"] = float(timestamps[0]) if timestamps.size else None
        row["synchronized_last_timestamp"] = float(timestamps[-1]) if timestamps.size else None
        row["duration_s"] = float(timestamps[-1] - timestamps[0]) if timestamps.size else 0.0
        if first(info, "channel_format") == "string":
            labels = [value[0] for value in stream["time_series"]]
            row["marker_values"] = labels
            row["marker_class_counts"] = counts(labels)
            row["marker_timestamps_synchronized"] = timestamps.tolist()
            marker_streams.append(timestamps)
        for key, value in list(s.items()):
            if isinstance(value, np.ndarray):
                s[key] = [v.item() if np.isfinite(v) else None for v in value]
        result.append(row)
    for row in result:
        if row["channel_format"] == "string":
            continue
        start, end = row["synchronized_first_timestamp"], row["synchronized_last_timestamp"]
        row["markers_outside_stream"] = [
            int(((markers < start) | (markers > end)).sum())
            if start is not None else int(markers.size)
            for markers in marker_streams
        ]
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "streams": result,
        "import_messages": capture.messages,
    }


def json_default(value: Any) -> Any:
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def is_subsequence(small: list, large: list) -> bool:
    """Controllo sulle sole classi: non identifica univocamente i trial."""
    iterator = iter(large)
    return all(any(candidate == value for candidate in iterator) for value in small)


def compare_labels(inventory: dict[str, Any]) -> list[dict[str, Any]]:
    """Confronta l'ordine delle classi senza inventare una mappa tra epoche."""
    subjects = sorted({
        Path(m["path"]).parent.name
        for m in inventory["mat"] if "/Sub" in m["path"]
    }, key=lambda s: int(s.removeprefix("Sub")))
    comparisons = []
    for subject in subjects:
        matrices = {
            "eeg" if Path(m["path"]).name.startswith("EEG") else "emg": m
            for m in inventory["mat"] if Path(m["path"]).parent.name == subject
        }
        eeg = matrices["eeg"]["variables"]["markers"]["values"]
        emg = matrices["emg"]["variables"]["markers"]["values"]
        clean = matrices["emg"]["variables"]["mark"]["values"]
        blocks = {
            Path(x["path"]).name: [int(v) for v in s["marker_values"]]
            for x in inventory["xdf"]
            if Path(x["path"]).parent.name == subject and Path(x["path"]).stem.startswith("block")
            for s in x["streams"] if "marker_values" in s
        }
        comparisons.append({
            "subject": subject,
            "raw_blocks": list(blocks),
            "eeg_markers_equal_available_raw_blocks": eeg == sum(blocks.values(), []),
            "emg_markers_equal_eeg_markers": emg == eeg,
            "emg_markers_equal_first_150_eeg_plus_all_eeg": emg == eeg[:150] + eeg,
            "emg_markers_equal_first_150_eeg": emg == eeg[:150],
            "emg_markers_equal_eeg_after_150": emg == eeg[150:],
            "clean_emg_labels_subsequence_of_eeg_first_150": is_subsequence(clean, eeg[:150]),
            "clean_emg_labels_subsequence_of_eeg_after_150": is_subsequence(clean, eeg[150:]),
            "raw_block_equals_eeg_first_150": {name: labels == eeg[:150] for name, labels in blocks.items()},
            "raw_block_equals_eeg_after_150": {name: labels == eeg[150:] for name, labels in blocks.items()},
            "labels_alone_prove_trial_identity": False,
        })
    return comparisons


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "reports/data_inventory.json")
    args = parser.parse_args()
    files = sorted(
        path
        for folder in ("data", "matlab code")
        for path in (ROOT / folder).rglob("*")
        if path.is_file()
    )
    source_stats = {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in files}
    inventory: dict[str, Any] = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "versions": {"python": sys.version.split()[0], "numpy": np.__version__,
                     "scipy": scipy.__version__, "pyxdf": pyxdf.__version__},
        "method": "All MAT variables and all XDF sample chunks scanned; no signal filtering; XDF clock synchronization enabled, dejitter disabled; numeric chunk endpoints retained only after full statistics.",
        "files": [], "mat": [], "xdf": [],
    }
    print(f"Fingerprint SHA-256: {len(files)} file", flush=True)
    for path in files:
        with path.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
        inventory["files"].append({
            "path": path.relative_to(ROOT).as_posix(),
            "bytes": path.stat().st_size, "sha256": digest,
        })
    inventory["total_bytes"] = sum(row["bytes"] for row in inventory["files"])
    for extension, inspector in [(".mat", inspect_mat), (".xdf", inspect_xdf)]:
        selected = [p for p in files if p.suffix.lower() == extension]
        for i, path in enumerate(selected, 1):
            print(f"{extension} {i}/{len(selected)}: {path.relative_to(ROOT)}", flush=True)
            inventory[extension[1:]].append(inspector(path))
    inventory["label_comparisons"] = compare_labels(inventory)
    inventory["source_size_and_mtime_unchanged"] = all(
        (p.stat().st_size, p.stat().st_mtime_ns) == value
        for p, value in source_stats.items()
    )
    if not inventory["source_size_and_mtime_unchanged"]:
        raise RuntimeError("I file sorgente sono cambiati durante l'audit; ripetere la scansione.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2, allow_nan=False, default=json_default) + "\n",
        encoding="utf-8",
    )
    print(f"Inventario salvato in {args.output}", flush=True)


if __name__ == "__main__":
    main()
