---
type: source
updated: 2026-11-17
status: active
---

# Fonte: note originali del dataset

Letta il 17 novembre 2026. Sono note brevi distribuite insieme alle registrazioni;
non forniscono una mappa completa dei trial o una motivazione delle esclusioni.

| Originale | Indicazione |
| --- | --- |
| [Note generali](../../data/Recordings/readme.md) | Sub0 è una misura di prova EMG. |
| [Processing](../../data/Recordings/Processing/Anleitung.md) | Lo script principale è `combine_data2.m`. |
| [Sub2](../../data/Recordings/Sub2/Anleitung.md) | EMG mancante nel secondo blocco. |
| [Sub3](../../data/Recordings/Sub3/Anleitung.md) | Escludere i primi 15 minuti del primo blocco dall'analisi. |
| [Sub4](../../data/Recordings/Sub4/Anleitung.md) | EMG mancante nel primo blocco. |

Il [README di Sub0](../../data/Recordings/Sub0/readme.md) è vuoto: non aggiunge
informazioni alla nota generale. L'[audit](audit-dati.md) conferma gli stream
EMG vuoti per Sub2/block2 e Sub4/block1. Per Sub3 la conversione dell'esclusione
temporale in indici delle epoche resta da ricostruire; il taglio nel codice non
ne costituisce da solo una giustificazione.

## Pagine interessate

[Allineamento dei trial](../concepts/allineamento-trial.md),
[protocollo](../concepts/protocollo-e-segnali.md),
[questioni aperte](../project/questioni-aperte.md).

## Fonti

- [Note generali](../../data/Recordings/readme.md) e [Sub0](../../data/Recordings/Sub0/readme.md).
- [Nota Processing](../../data/Recordings/Processing/Anleitung.md).
- Note di [Sub2](../../data/Recordings/Sub2/Anleitung.md), [Sub3](../../data/Recordings/Sub3/Anleitung.md), [Sub4](../../data/Recordings/Sub4/Anleitung.md).
