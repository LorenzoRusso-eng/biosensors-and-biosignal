---
type: source
updated: 2026-11-24
status: active
---

# Fonte: stato del progetto Python

Snapshot del 24 novembre 2026 per la classificazione Python del §7.

## Stato letto nei file

- Il punto d'ingresso radice controlla l'avvio dell'ambiente. [main.py](../../main.py).
- Lo script storico di preprocessing è stato rimosso. Gli `.npz` generati
  conservavano epoche con assi trial × canale × tempo, frequenze, origini
  temporali, etichette e indici dei marker condivisi.
  [Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python).
- La classificazione usa le epoche al cue di Sub1 e Sub3–Sub9. Legge
  EEG e MRCP da `data/SubN/` e gli inviluppi prodotti da `EMG_preproc.m`
  da `results/emg_preproc/`. Le epoche conservano gli assi
  MATLAB canali × campioni × trial.
  [Comandi](../../README.md#riprodurre-la-baseline-del-problema),
  [caricatore](../../code/mat_data.py).
- Il caricatore applica l'IQR agli inviluppi fEMG normalizzati. Per Sub3
  legge anche i cue di `block1.xdf` e applica il taglio di 900 s
  prima dell'IQR e dello screening EEG. Accoppia le righe conservate
  usando blocco e ordine dei marker. Il classificatore ritaglia
  tutte le coppie all'intervallo condiviso da EEG e fEMG sul cue.
  [Allineamento](../concepts/allineamento-trial.md).
- I CSV e le figure sono salvati in `results/classification/mat-iqr/cue/`.
  I tempi sono riferiti al cue in tutte le modalità. `--seed` ha valore
  predefinito 42 e controlla i fold e il t-SNE.
  [Classificazione](../../code/main.py).
- Le feature riprendono i sorgenti MATLAB. Le verifiche coprono ordine delle
  colonne, statistiche fEMG, potenze di banda, finestre inclusive e pairing.
  La sLDA riceve una riga per trial, usa la LDA di scikit-learn e replica
  QIS per fonema tramite l'adattatore `MatlabQIS` e il pacchetto `shrinkage`.
  Le verifiche su dati sintetici confrontano stime QIS, coefficienti,
  punteggi e predizioni con le formule MATLAB. Le medie per i grafici hanno
  i fonemi sull'ultimo asse. [Feature](../../code/features.py),
  [test](../../tests/test_mat_classification.py), [sLDA](../../code/slda.py),
  [figure](../../code/plots.py).
- Python >=3.12 e dipendenze scientifiche sono dichiarati nella
  [configurazione](../../pyproject.toml).
- [.python-version](../../.python-version) fissa la versione di riferimento 3.12;
  [uv.lock](../../uv.lock) conserva la risoluzione delle dipendenze.
- Il punto d'ingresso lascia i pool di thread ai valori predefiniti delle
  librerie numeriche. `threadpoolctl` è una dipendenza transitiva di
  scikit-learn. Il t-SNE usa `n_jobs=1` nella ricerca dei vicini.
  [Classificazione](../../code/main.py),
  [lockfile](../../uv.lock), [figure](../../code/plots.py).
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
- [Classificazione](../../code/main.py): `analyze_subject`, `write_tables` e scelta della coorte.
- [Caricamento e fusione](../../code/mat_data.py), funzioni `load_subject`, `screen_eeg`, `_keep_emg_by_iqr` e `align_fusion_epochs`.
- [Montaggio](../../matlab%20code/locs.ced): ordine, nome e coordinate polari dei canali letti da `load_montage`.
- [Feature](../../code/features.py): formule, indici e locatori MATLAB nelle docstring.
- [sLDA](../../code/slda.py): `MatlabQIS.fit`, `_fit` e `predict`.
- [Test](../../tests/test_mat_classification.py): calcoli diretti per fEMG, MRCP e DFT, stima QIS, discriminanti sLDA, MAT temporanei e casi di pairing.
