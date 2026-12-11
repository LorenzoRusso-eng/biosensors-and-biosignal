---
type: source
updated: 2026-12-11
status: active
---

# Fonte: stato del progetto Python

Snapshot del 7 dicembre 2026 per la baseline Python del §7 e la
classificazione al cue sulle coppie EEG–fEMG, con il README aggiornato
l'11 dicembre 2026.

## Stato letto nei file

- Lo script storico di preprocessing è stato rimosso. Gli `.npz` generati
  conservavano epoche con assi trial × canale × tempo, frequenze, origini
  temporali, etichette e indici dei marker condivisi.
  [Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python).
- Il comando classifica i trial comuni al cue di Sub1 e Sub3–Sub9. Legge
  l'EEG e gli inviluppi prodotti da `EMG_preproc.m` dalle cartelle
  `data/SubN/`. Le epoche conservano gli assi
  MATLAB canali × campioni × trial.
  [Comandi](../../README.md#riprodurre-la-baseline-del-problema),
  [caricatore](../../code/mat_data.py).
- Il caricatore applica di default lo screening EEG e l'IQR agli inviluppi
  fEMG normalizzati. Per Sub3 legge i cue di `block1.xdf` e applica il taglio
  di 900 s. Con `--no-exclude-trials` usa il CAR EEG e abbina tutte le righe
  disponibili dopo il taglio. La fusione ritaglia le coppie all'intervallo
  condiviso da EEG e fEMG sul cue. `fusion_ends` include gli estremi delle
  finestre complete e sceglie il campione fEMG più vicino al tempo EEG.
  [Opzione CLI](../../README.md#controllare-lo-scarto-dei-trial),
  [Allineamento](../concepts/allineamento-trial.md).
- I CSV della scansione a `tmax` riportano la classificazione a 0,5 e 1 s, con tempi riferiti al cue.
  Per entrambe le durate si salva una matrice aggregata delle predizioni
  dalla finestra migliore di ciascun soggetto. Il t-SNE di Sub5 usa 1 s.
  I risultati sono in `results/classification/mat-iqr/cue/` con lo scarto
  attivo e in `results/classification/mat-no-exclusion/cue/` con lo scarto
  disattivato. Mid fusion, late fusion, fusione con latenti EEG e modalità
  singole usano le sottocartelle `mid`, `late`, `eeg-latent`, `eeg` ed `emg`.
  `--seed` ha valore
  predefinito 42 e controlla i fold e il t-SNE.
  [Classificazione](../../code/main.py).
- `--all-windows` raccoglie tutte le finestre dei trial di training
  per addestrare la pipeline una volta per fold. Conserva classe e fold
  di ogni predizione fuori campione in `window_predictions.csv`. Le
  tabelle e le matrici di confusione contano le finestre di test.
  [Validazione](../concepts/validazione.md#valutazione-di-tutte-le-finestre),
  [test dello split e dell'ordine](../../tests/test_mat_classification.py).
- `--nested-tmax` usa cinque fold esterni e quattro interni. Cerca il
  centro della finestra sui trial di training esterno e salva una
  predizione per trial di test esterno. I CSV riportano i centri scelti
  per fold e l'accuracy aggregata sui test esterni.
  [Validazione](../concepts/validazione.md#validazione-annidata-del-tmax),
  [test](../../tests/test_nested_tmax.py).
- `--modality eeg` e `--modality emg` passano alla sLDA con QIS le feature
  di una sola modalità. `analyze_paired_windows` condivide con la
  fusione gli indici dei trial e la costruzione dei fold. Il solo EEG
  usa l'intera epoca da −3 a +4 s nella scansione esplorativa e con
  `--all-windows`. Con `--nested-tmax` usa la griglia da −2 a +2 s della
  fusione, già usata dal solo fEMG.
  [Validazione](../concepts/validazione.md#classificazione-su-una-sola-modalità).
- Il comando accetta `--fusion mid`. `slda_latents` proietta le feature
  EEG e fEMG separatamente, con un fit per modalità sul training di ogni
  fold e finestra. `predict_mid_fusion` classifica i latenti concatenati.
  I test verificano la ricostruzione dei contrasti sul test e i tre fit
  sul training. [Validazione](../concepts/validazione.md#mid-fusion-con-latenti-slda).
- Il comando accetta `--fusion late`. `predict_late_fusion` fa la media
  con pesi uguali delle probabilità delle sLDA EEG e fEMG sul test.
  Il test verifica i blocchi di feature passati ai due modelli e la
  classe risultante quando le modalità sono in disaccordo.
  [Validazione](../concepts/validazione.md#late-fusion-con-soft-voting).
- Il comando accetta `--fusion eeg-latent`. `predict_eeg_latent_fusion`
  proietta l'EEG con la sLDA stimata sul training e concatena i latenti alle
  feature fEMG originali per il fit e la predizione della seconda sLDA.
  Il test verifica i blocchi di feature passati a entrambe le funzioni.
  [Validazione](../concepts/validazione.md#fusione-con-latenti-eeg).
- Le feature riprendono i sorgenti MATLAB. Le verifiche coprono ordine delle
  colonne, statistiche fEMG, potenze di banda, finestre inclusive e pairing.
  La sLDA usa la LDA di scikit-learn e replica QIS per fonema tramite
  `MatlabQIS`. Per matrici con più feature che righe di training,
  l'adattatore calcola lo spettro con SVD ridotta e riusa `shrinkage` per
  gli spettri quasi singolari e le matrici con almeno tante righe quante feature.
  Se la stima sul prodotto Gram ha valori non finiti, la routine applica
  QIS nella base dei vettori singolari e riporta la stima nella base delle
  feature. La SVD di recupero conserva la base delle feature usando la
  decomposizione ridotta quando le righe sono almeno tante quante le feature.
  Le verifiche su dati sintetici confrontano stime QIS, coefficienti,
  punteggi e predizioni con le formule MATLAB. [Feature](../../code/features.py),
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
- Il README riporta i dati necessari per riprodurre le analisi, il comando di
  classificazione e i parametri della baseline. Rimanda anche alla guida alla
  wiki. [Dati disponibili](../../README.md#dati-disponibili) ·
  [Riproduzione della baseline](../../README.md#riprodurre-la-baseline-del-problema) ·
  [Guida alla wiki](../readme.md).

Il comando `uv run code/main.py --help` verifica l'avvio della CLI. Per
documentare un risultato scientifico servono codice, configurazione e
artefatti tracciati.

## Primo run della fusione al cue

Il 24 novembre 2026 `analyze_fusion` ha valutato 1.586 coppie EEG–fEMG per
durata su Sub1 e Sub3–Sub9. Le epoche EEG provengono dai MAT distribuiti.
Per questo run i MAT fEMG intermedi al cue sono stati generati dagli XDF
con la replica SciPy di `EMG_preproc.m`. I risultati esplorativi per soggetto,
fold e fonema, le predizioni out-of-fold e le matrici di confusione sono in
`results/run-early-fusion/`. [Registro del run](../log.md#2026-11-24-ingest--primo-run-della-fusione-al-cue).

## Pagine interessate

[Stato e roadmap](../project/stato-e-roadmap.md), [sintesi](../overview.md),
[decisioni](../project/decisioni.md), [preprocessing e feature](../concepts/preprocessing-e-feature.md),
[allineamento](../concepts/allineamento-trial.md), [validazione](../concepts/validazione.md).

## Fonti

- [Configurazione](../../pyproject.toml): `[project]`, `[dependency-groups]`.
- [Versione Python](../../.python-version) e [lockfile](../../uv.lock).
- [README](../../README.md): Stato del progetto, Ambiente e avvio, Wiki del progetto.
- [Classificazione](../../code/main.py) per `analyze_paired_windows`, `write_tables`, scelta del metodo e coorte.
- [Caricamento e fusione](../../code/mat_data.py), funzioni `load_subject`, `screen_eeg`, `_keep_emg_by_iqr` e `align_fusion_epochs`.
- [Montaggio](../../matlab%20code/locs.ced) con ordine, nome e coordinate polari dei canali.
- [Feature](../../code/features.py): formule, indici e locatori MATLAB nelle docstring.
- [sLDA](../../code/slda.py) per `MatlabQIS.fit`, `_fit`, `slda_latents`, i predittori di fusione, `scan_windows`, `evaluate_nested_tmax` e `evaluate_all_windows`.
- [Test](../../tests/test_mat_classification.py): feature fEMG e bandpower EEG, stima QIS, discriminanti sLDA, caricamento dei MAT e abbinamento dei trial.
- [Test della validazione annidata](../../tests/test_nested_tmax.py) per fold, scelta della finestra, predizioni e griglia comune.
