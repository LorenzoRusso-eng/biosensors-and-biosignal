---
type: source
updated: 2026-11-18
status: active
---

# Fonte: stato del progetto Python

Snapshot del 18 novembre 2026 per la classificazione Python del §7.

## Stato letto nei file

- Il punto d'ingresso radice controlla l'avvio dell'ambiente. [main.py](../../main.py).
- Lo script storico di preprocessing è stato rimosso. Gli `.npz` già generati
  conservano epoche con assi trial × canale × tempo, frequenze, origini
  temporali, etichette e indici dei marker condivisi.
  [Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python).
- Il punto d'ingresso della classificazione legge i MAT di Sub1–Sub9 e produce
  risultati in `results/classification/mat/`. Le epoche conservano gli assi
  MATLAB canali × campioni × trial nel caricamento, nello screening EEG e
  nella ricostruzione delle coppie.
  [Comandi](../../README.md#riprodurre-la-baseline-del-problema),
  [caricatore](../../classification/mat_data.py).
- Le feature riprendono i sorgenti MATLAB. Le verifiche coprono ordine delle
  colonne, statistiche fEMG, potenze di banda, finestre inclusive e pairing.
  La sLDA Python a cinque fold riceve una riga per trial. Le medie per i
  grafici hanno i fonemi sull'ultimo asse. [Feature](../../classification/features.py),
  [test](../../tests/test_mat_classification.py), [sLDA](../../classification/slda.py),
  [figure](../../classification/plots.py).
- Python >=3.12 e dipendenze scientifiche sono dichiarati nella
  [configurazione](../../pyproject.toml).
- [.python-version](../../.python-version) fissa la versione di riferimento 3.12;
  [uv.lock](../../uv.lock) conserva la risoluzione delle dipendenze.
- Il README riporta il comando di classificazione e i parametri della baseline.
  [Riproduzione della baseline](../../README.md#riprodurre-la-baseline-del-problema).

La presenza delle dipendenze nel lockfile non prova che un esperimento sia
stato eseguito. L'avvio va verificato con `uv run main.py`; un nuovo risultato
scientifico richiede codice, configurazione e artefatti tracciati.

## Pagine interessate

[Stato e roadmap](../project/stato-e-roadmap.md), [sintesi](../overview.md),
[decisioni](../project/decisioni.md), [preprocessing e feature](../concepts/preprocessing-e-feature.md),
[allineamento](../concepts/allineamento-trial.md), [validazione](../concepts/validazione.md).

## Fonti

- [main.py](../../main.py): `main`.
- [Configurazione](../../pyproject.toml): `[project]`, `[dependency-groups]`.
- [Versione Python](../../.python-version) e [lockfile](../../uv.lock).
- [README](../../README.md): Stato del progetto, Ambiente e avvio, Wiki del progetto.
- [Classificazione](../../classification/main.py): `analyze_subject`, `write_tables` e scelta della coorte.
- [Caricamento](../../classification/mat_data.py): `load_subject`, `screen_eeg`, `recover_emg_rows`, `recover_onset_samples` e `align_fusion_epochs`.
- [Montaggio](../../data/Recordings/Processing/locs.ced): ordine, nome e coordinate polari dei canali letti da `load_montage`.
- [Feature](../../classification/features.py): formule, indici e locatori MATLAB nelle docstring.
- [Test](../../tests/test_mat_classification.py): calcoli diretti per fEMG, MRCP e DFT, MAT temporanei e casi di pairing.
