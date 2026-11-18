---
type: source
updated: 2026-11-17
status: active
---

# Fonte: codice MATLAB di riferimento

**Lettura statica:** 17 novembre 2026, estesa a tutti i **41 file `.m`**
distribuiti in Processing e sottocartelle: **9.338 righe, 363.035 byte**.
Il [report in due parti](../../reports/report_codice_matlab.md) contiene una
panoramica e 41 schede dettagliate; l'[inventario](../../reports/matlab_code_inventory.json)
registra lo snapshot dei sorgenti. Nessuno script del progetto MATLAB,
ICA o classificatore è stato eseguito. Il tentativo di avviare `checkcode`
non è arrivato all'analisi per errore dei servizi MathWorks 5202.

**Avviso sullo snapshot:** un controllo successivo del 17 novembre, durante
la query su ICA e onset, rileva `combine_data2.m` diverso dall'hash registrato
nel manifesto e nell'inventario. Il report continua a descrivere lo snapshot
censito, non certifica la corrispondenza con il file corrente. La differenza
va riesaminata prima di aggiornare lo snapshot; il sorgente e l'hash registrato
non sono stati modificati in questa attività. Il PDF della consegna e
`gtec_pipeline_eeg.m`, usati per questa query, coincidono invece con gli hash
registrati. Dettagli nel [registro](../log.md).

## Comportamenti rilevanti

- `combine_data2.m` fissa frequenze EMG 2.400 Hz, EEG 256 Hz e MRCP 16 Hz, con
  gestione specifica dell'EMG di Sub1 a 512 Hz. Il vettore `phonemes` definisce
  l'ordine delle classi: sh, ee, oo, p, ar.
- L'aggregazione modifica le etichette di Sub2, Sub3 e Sub4; il contrasto con
  note e inventario è descritto nell'[allineamento](../concepts/allineamento-trial.md).
- `gtec_pipeline_eeg.m` usa filtro EMG 20-400 Hz, ma per Sub1 applica un
  passa-alto a 20 Hz; chiama `remove50`, calcola envelope RMS di 100 ms, MRCP
  passa-basso 5 Hz e ricampionamento MRCP a 16 Hz. Carica EEG già ripulito da
  `DATAicaclean*.mat`, assente nella distribuzione.
- La normalizzazione EMG usa massimi per canale sui trial prima della
  cross-validation; i MAT non consentono di annullare automaticamente questa
  scelta. L'effetto va dichiarato nella [validazione](../concepts/validazione.md).
- `classifydata_emg_eeg.m` concatena media, massimo, differenza ultimo-primo
  campione e varianza degli envelope con `log10` della bandpower EEG.
  La feature chiamata slope nel codice non divide per la durata in secondi.
- `classifydata_bp2.m` usa le bande 0,5-4, 4-8, 8-13, 13-30, 30-70 Hz, che
  differiscono in parte dalla tabella della consegna.
- `lda_train.m` usa per default l'opzione shrinkage, implementata tramite `QIS`,
  e priori uguali. Una futura LDA di libreria con uno shrinkage diverso non va
  dichiarata numericamente identica senza confronto.

## Evidenze dell'esame completo

Queste sono **osservazioni del comportamento letto nel codice**, non nuovi
risultati sui segnali. Le motivazioni tecniche dedotte sono distinte dalle
istruzioni effettive nel report.

- `classifydata.m` e `classifydata_emg.m` scorrono finestre; `classifydata_bp2.m`
  valuta solo `n=round(3.74*Fs)` e la fusione solo i tempi forniti in `t`.
  `win` è in campioni nelle prime tre funzioni, in secondi nella fusione.
  `c_mat` non viene popolata nelle prime tre; la fusione la accumula.
- `lda_train.m`, riga 64, passa `QIS(X_classe,0)` senza centratura della
  classe. `QIS.m`, righe 52-58, non centra con `k=0` e usa `Y'*Y/N`:
  la differenza dal ramo `cov` non riguarda soltanto lo shrinkage. L'effetto
  quantitativo non è misurato; vedi [Q09](../project/questioni-aperte.md).
- `classifydata_emg_eeg.m`, righe 28-62, converte indici tra frequenze
  assumendo origini temporali uguali. I MAT cue-aligned partono da -3 s EEG
  e -2 s EMG: occorre armonizzare gli assi prima di usarli insieme.
- `calcErdsMapBP.m`, riga 193, fissa bootstrap a 200 resampling e alpha 0,05,
  ignorando l'alpha ricevuto; il ciclo di smoothing degli intervalli riusa
  la lunghezza dell'ultima banda. Il default di `ref` in `calcErdsMap.m`,
  riga 138, usa `t(2)`, non la fine del trial promessa nel commento.
- `band_selection.m`, righe 59-91, calcola indici di `t_range`/`f_range`
  ma il metodo attivo non li applica alla maschera. L'area dei pixel usa
  `t(2)`, che può valere zero. Le maschere di regioni non costituiscono
  automaticamente una correzione per confronti multipli.
- `combine_data2.m` usa indici non interi nel ramo della topografia bandpower
  (`3.97*256`); il montage ERDS ripete 19 e 48 e omette 13 e 25, oltre a
  GND. L'errorbar finale usa divisione element-wise inversa rispetto a un
  SEM e valori inseriti manualmente. Dettagli e locatori: scheda M02 del report.

L'importatore XDF attiva sincronizzazione e dejitter per default, configurazione
diversa dall'audit Python con dejitter disabilitato. I template GDF su mani e
piedi non sono l'esperimento sui fonemi. Le funzioni `pop_*` e `scrollplot`
supportano l'ispezione EEGLAB e non generano da sole la pulizia ICA mancante.

## Riproducibilità

Secondo la sezione Codice fornito e riproducibilità del report, mancano gli
intermedi ICA, le partizioni `cvemg*.mat` e `cvmrcp*.mat`, la funzione chiamata
`classifydata2` e i MAT di Sub10. La pipeline usa anche `onset` con il relativo
calcolo commentato. I file `classifydata_emg.m` e `classifydata_emg_eeg.m`
dichiarano una funzione principale chiamata `classifydata`, da verificare in MATLAB.

Il codice non rappresenta una pipeline riproducibile end-to-end nello stato
distribuito. I grafici con valori inseriti manualmente non sono misure ottenute
dalla nuova implementazione Python. Collegamenti:
[preprocessing e feature](../concepts/preprocessing-e-feature.md),
[roadmap](../project/stato-e-roadmap.md),
[questioni aperte](../project/questioni-aperte.md).

La lettura completa estende anche le criticità a firme non coerenti con i nomi
dei file, baseline e inferenza ERDS, origine temporale della fusione e
parametri manuali. Le questioni Q09-Q11 e i concetti di
[validazione](../concepts/validazione.md) e
[allineamento](../concepts/allineamento-trial.md) conservano queste evidenze.
Le formule e l'effettivo impatto scientifico richiedono verifica numerica:
il controllo della wiki verifica tracciabilità e integrità, non MATLAB.

## Fonti

- [Report MATLAB](../../reports/report_codice_matlab.md): Parte 1 e schede M01-M41, lettura del 17 novembre 2026.
- [Inventario del codice](../../reports/matlab_code_inventory.json): `totals`, `files`, `matlab_checkcode`; nessun risultato dei segnali.
- [Audit precedente](../../reports/data_report.md): Codice fornito e riproducibilità; anomalie dei dati non ricalcolate.

Tutti i sorgenti letti, con locatori nelle corrispondenti schede del report:

- [M01 — gtec_pipeline_eeg.m](../../data/Recordings/Processing/gtec_pipeline_eeg.m): righe 1-622; comportamento attivo, helper e alternative commentate.
- [M02 — combine_data2.m](../../data/Recordings/Processing/combine_data2.m): righe 1-830; comportamento attivo, helper e alternative commentate.
- [M03 — classifydata.m](../../data/Recordings/Processing/classifydata.m): righe 1-206; comportamento attivo, helper e alternative commentate.
- [M04 — classifydata_emg.m](../../data/Recordings/Processing/classifydata_emg.m): righe 1-154; comportamento attivo, helper e alternative commentate.
- [M05 — classifydata_bp2.m](../../data/Recordings/Processing/classifydata_bp2.m): righe 1-149; comportamento attivo, helper e alternative commentate.
- [M06 — classifydata_emg_eeg.m](../../data/Recordings/Processing/classifydata_emg_eeg.m): righe 1-145; comportamento attivo, helper e alternative commentate.
- [M07 — lda_train.m](../../data/Recordings/Processing/lda_train.m): righe 1-112; comportamento attivo, helper e alternative commentate.
- [M08 — QIS.m](../../data/Recordings/Processing/QIS.m): righe 1-78; comportamento attivo, helper e alternative commentate.
- [M09 — lda_predict.m](../../data/Recordings/Processing/lda_predict.m): righe 1-36; comportamento attivo, helper e alternative commentate.
- [M10 — statsOfMeasure.m](../../data/Recordings/Processing/statsOfMeasure.m): righe 1-20; comportamento attivo, helper e alternative commentate.
- [M11 — cohensKappa.m](../../data/Recordings/Processing/cohensKappa.m): righe 1-10; comportamento attivo, helper e alternative commentate.
- [M12 — remove50.m](../../data/Recordings/Processing/remove50.m): righe 1-8; comportamento attivo, helper e alternative commentate.
- [M13 — load_xdf.m](../../data/Recordings/Processing/load_xdf-1.11/load_xdf.m): righe 1-799; comportamento attivo, helper e alternative commentate.
- [M14 — ERDS.m](../../data/Recordings/Processing/ERDS.m): righe 1-61; comportamento attivo, helper e alternative commentate.
- [M15 — calcErdsMap.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMap.m): righe 1-305; comportamento attivo, helper e alternative commentate.
- [M16 — calcErdsMapBP.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMapBP.m): righe 1-287; comportamento attivo, helper e alternative commentate.
- [M17 — calcErdsMapBPcustom.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMapBPcustom.m): righe 1-291; comportamento attivo, helper e alternative commentate.
- [M18 — calcErdsMapFFT.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMapFFT.m): righe 1-270; comportamento attivo, helper e alternative commentate.
- [M19 — getErds.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/getErds.m): righe 1-137; comportamento attivo, helper e alternative commentate.
- [M20 — bootts.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/bootts.m): righe 1-101; comportamento attivo, helper e alternative commentate.
- [M21 — calcAveVar.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcAveVar.m): righe 1-187; comportamento attivo, helper e alternative commentate.
- [M22 — calcCombiMap.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcCombiMap.m): righe 1-183; comportamento attivo, helper e alternative commentate.
- [M23 — plotErdsMap.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotErdsMap.m): righe 1-343; comportamento attivo, helper e alternative commentate.
- [M24 — plotErdsMap2.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotErdsMap2.m): righe 1-262; comportamento attivo, helper e alternative commentate.
- [M25 — plotErdsDiff.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotErdsDiff.m): righe 1-423; comportamento attivo, helper e alternative commentate.
- [M26 — plotAveVar.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotAveVar.m): righe 1-219; comportamento attivo, helper e alternative commentate.
- [M27 — plotCombiMap.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotCombiMap.m): righe 1-299; comportamento attivo, helper e alternative commentate.
- [M28 — band_selection.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/band_selection.m): righe 1-194; comportamento attivo, helper e alternative commentate.
- [M29 — band_merge.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/band_merge.m): righe 1-111; comportamento attivo, helper e alternative commentate.
- [M30 — showErdsBands.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/showErdsBands.m): righe 1-14; comportamento attivo, helper e alternative commentate.
- [M31 — getMontage.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/getMontage.m): righe 1-236; comportamento attivo, helper e alternative commentate.
- [M32 — trigg.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/trigg.m): righe 1-70; comportamento attivo, helper e alternative commentate.
- [M33 — sort_events.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/sort_events.m): righe 1-39; comportamento attivo, helper e alternative commentate.
- [M34 — select_artifacts.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/select_artifacts.m): righe 1-58; comportamento attivo, helper e alternative commentate.
- [M35 — prepareData.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/prepareData.m): righe 1-48; comportamento attivo, helper e alternative commentate.
- [M36 — scriptERDS.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/scriptERDS.m): righe 1-129; comportamento attivo, helper e alternative commentate.
- [M37 — scriptERDS_new.m](../../data/Recordings/Processing/ERDS_maps/ERDS_maps/scriptERDS_new.m): righe 1-146; comportamento attivo, helper e alternative commentate.
- [M38 — pop_viewprops.m](../../data/Recordings/Processing/pop_viewprops.m): righe 1-627; comportamento attivo, helper e alternative commentate.
- [M39 — pop_prop_extended.m](../../data/Recordings/Processing/pop_prop_extended.m): righe 1-754; comportamento attivo, helper e alternative commentate.
- [M40 — scrollplot.m](../../data/Recordings/Processing/scrollplot.m): righe 1-316; comportamento attivo, helper e alternative commentate.
- [M41 — subtightplot.m](../../data/Recordings/Processing/subtightplot.m): righe 1-59; comportamento attivo, helper e alternative commentate.

Documentazione primaria consultata per la semantica delle funzioni: [MathWorks, butter](https://www.mathworks.com/help/signal/ref/butter.html), [filtfilt](https://www.mathworks.com/help/signal/ref/filtfilt.html) e [bandpower](https://www.mathworks.com/help/signal/ref/bandpower.html). Non costituiscono una validazione sperimentale della pipeline.
