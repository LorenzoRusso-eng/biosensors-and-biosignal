---
type: source
updated: 2026-11-23
status: active
---

# Fonte: note originali del dataset

Letta il 17 novembre 2026. Sono note brevi distribuite insieme alle registrazioni;
non forniscono una mappa completa dei trial o una motivazione delle esclusioni.

| Originale | Indicazione |
| --- | --- |
| [Note generali](../../data/readme.md) | Sub0 è una misura di prova EMG. |
| [Nota MATLAB](../../matlab%20code/Anleitung.md) | Lo script principale è `combine_data2.m`. |
| [Sub2](../../data/Sub2/Anleitung.md) | EMG mancante nel secondo blocco. |
| [Sub3](../../data/Sub3/Anleitung.md) | Escludere i primi 15 minuti del primo blocco dall'analisi. |
| [Sub4](../../data/Sub4/Anleitung.md) | EMG mancante nel primo blocco. |

Il [README di Sub0](../../data/Sub0/readme.md) è vuoto: non aggiunge
informazioni alla nota generale. L'[audit](audit-dati.md) conferma gli stream
EMG vuoti per Sub2/block2 e Sub4/block1. Il caricatore Python ha ricostruito
la selezione di Sub3 dai cue XDF del primo blocco. L'esclusione riguarda
i trial 1–83. [Verifica del taglio](../project/questioni-aperte.md#q03---esclusione-temporale-di-sub3).

## Pagine interessate

[Allineamento dei trial](../concepts/allineamento-trial.md),
[protocollo](../concepts/protocollo-e-segnali.md),
[questioni aperte](../project/questioni-aperte.md).

## Fonti

- [Note generali](../../data/readme.md) e [Sub0](../../data/Sub0/readme.md).
- [Nota MATLAB](../../matlab%20code/Anleitung.md).
- Note di [Sub2](../../data/Sub2/Anleitung.md), [Sub3](../../data/Sub3/Anleitung.md), [Sub4](../../data/Sub4/Anleitung.md).
