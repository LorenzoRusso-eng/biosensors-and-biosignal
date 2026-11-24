---
type: source
updated: 2026-11-23
status: active
---

# Fonte: audit dei dati

**Fonti lette:** [report interpretato](../../reports/data_report.md),
[inventario JSON](../../reports/data_inventory.json) e
[script di audit](../../scripts/audit_data.py).
**Snapshot:** `generated_at_utc = 2026-11-12T18:04:09.608692+00:00`.
**Integrazione nella wiki:** 17 novembre 2026. La scansione degli 11 GB non è
stata rieseguita durante la creazione della wiki.

## Evidenze dello snapshot

- L'audit ha censito 99 file per 11.376.461.366 byte, oggi in `data/` e
  `matlab code/`. Comprendono 21 XDF e 18 MAT di epoche. Il MAT
  `erdscolormap.mat` appartiene al toolbox ERDS.
- I MAT per Sub1-Sub9 comprendono 2.550 epoche EEG, 2.250 EMG `env` e 1.942 EMG
  `envrm`; Sub10 non dispone di MAT estratti.
- Gli stream EMG di Sub2/block2 e Sub4/block1 sono vuoti.
- Sette MAT EMG hanno più `markers` che epoche `MATclass_env`; in tutti i nove
  MAT il vettore `mark` ha la numerosità di `MATclass_envrm`.
- Non sono stati osservati NaN o infiniti nei dati numerici esaminati. Questo
  non esclude artefatti, errori di etichettatura o problemi di provenienza.

I dettagli e le tabelle sono nelle sezioni Risultati principali, Disponibilità
per soggetto, Etichette e allineamento tra modalità del report.

## Metodo e limiti

Lo script legge tutti i MAT e tutti i chunk numerici XDF, registra SHA-256,
controlli di numerosità e statistiche. Per XDF abilita la sincronizzazione degli
orologi e disabilita il dejitter. La conservazione dei soli estremi dei chunk
numerici avviene dopo le statistiche complete; i marker sono conservati.

Nel JSON, `files` riporta i percorsi attuali, le dimensioni e gli hash della
scansione del 12 novembre. `generated_at_utc`, `versions` e `method`
descrivono la scansione. Il report interpreta lo snapshot
e non viene rigenerato automaticamente dallo script.

Il report documenta una simulazione dello screening EEG CAR/±100 con 213 trial
segnalati su 2.550: non è una modifica ai MAT. La skewness EMG è uno screening
descrittivo. Gli hash non sono confrontati con un manifesto ufficiale del
dataset e non certificano l'integrità attuale se i raw sono stati modificati
dopo lo snapshot. Non sono stati addestrati classificatori durante l'audit.

## Pagine interessate

[Protocollo e segnali](../concepts/protocollo-e-segnali.md),
[allineamento](../concepts/allineamento-trial.md),
[preprocessing](../concepts/preprocessing-e-feature.md),
[questioni aperte](../project/questioni-aperte.md),
[stato](../project/stato-e-roadmap.md).

## Fonti

- [Report](../../reports/data_report.md): Ambito, fonti e metodo; qualità; riproducibilità.
- [JSON](../../reports/data_inventory.json): `files`, `method`, `versions`, `generated_at_utc` e risultati per file.
- [Script](../../scripts/audit_data.py): `inspect_mat`, `inspect_xdf`, controlli e generazione dell'inventario.
