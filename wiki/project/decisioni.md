---
type: project
updated: 2026-11-18
status: active
---

# Decisioni

## D01 - Wiki locale in Markdown

**Data:** 2026-11-17. **Stato:** adottata per realizzare la wiki richiesta
dall'utente.

La conoscenza compilata risiede in `wiki/`, in italiano e con link Markdown
relativi. Gli originali rimangono in `docs/` e `data/Recordings/`; i report
derivati mantengono la loro funzione. Indice e registro seguono il
[modello LLM Wiki](../sources/modello-llm-wiki.md), adattato nello
[schema](../AGENTS.md).

**Motivazione:** riusare la struttura esistente e permettere lettura da editor
o da Obsidian aprendo la radice del progetto.
**Conseguenze:** ogni integrazione aggiorna anche concetti, collegamenti e
registro; non introduce copie degli 11 GB né un servizio RAG.

## D02 - Tracciamento delle fonti e dei limiti

**Data:** 2026-11-17. **Stato:** adottata come convenzione della wiki.

Il manifesto registra SHA-256 dei documenti, note, codice e snapshot usati.
Il controllo segnala una fonte cambiata; l'agente deve rileggerla e rivedere le
pagine dipendenti prima di aggiornare l'hash. I raw non vengono riletti dal
controllo della wiki: i loro hash sono quelli dell'[audit](../sources/audit-dati.md).

**Motivazione:** rendere riconoscibile uno snapshot superato senza rieseguire
una scansione completa a ogni domanda.
**Conseguenze:** restano necessari lint semantico e revisione delle
[questioni aperte](questioni-aperte.md); un esito automatico positivo non
certifica risultati scientifici.

## D03 - Riproduzione Python della baseline del problema

**Data:** 2026-11-18. **Stato:** adottata per l'esecuzione storica e aggiornata
da [D04](#d04---rimozione-del-preprocessing-python) per le nuove analisi.

L'esecuzione ha seguito i §§6–7 con preprocessing dagli XDF e classificazione
sulle epoche che conservano l'identità del marker. Ha prodotto tabelle e figure
7.2–7.7. Sub5 con allineamento al cue è l'avvio predefinito della classificazione
Python. [README](../../README.md#riprodurre-la-baseline-del-problema).

## D04 - Rimozione del preprocessing Python

**Data:** 2026-11-18. **Stato:** adottata su richiesta dell'utente.

Le nuove analisi possono partire dalle epoche nei MAT distribuiti per
Sub1–Sub9. Lo script Python di estrazione dagli XDF è stato rimosso. Le epoche
`.npz` già generate documentano l'esecuzione storica.
[Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python).

## D05 - Classificazione dai MAT e porting delle feature MATLAB

**Data:** 2026-11-18. **Stato:** adottata su richiesta dell'utente.

La classificazione corrente legge le epoche MATLAB e traduce le operazioni
attive dei quattro classificatori. L'sLDA Python continua a usare i suoi
cinque fold stratificati e shrinkage fisso. Le formule fEMG usano
`MATclass_envrm` con `mark` e le finestre EEG-BP seguono il tempo fissato in
`classifydata_bp2.m`. Le funzioni e i test documentano l'equivalenza a parità
di ingressi. I risultati correnti sono in `results/classification/mat/`.
[Formule e scelte](../concepts/preprocessing-e-feature.md),
[caricamento e fusione](../concepts/allineamento-trial.md),
[comandi](../../README.md#riprodurre-la-baseline-del-problema).

## P01 - Percorso d'esame

**Data:** 2026-11-17. **Stato:** proposta ancora aperta.

Concordare domanda e inclusioni per gli sviluppi successivi alla baseline.
La questione è Q08. [Roadmap](stato-e-roadmap.md),
[questioni aperte](questioni-aperte.md).

## Fonti

- [Modello LLM Wiki](../sources/modello-llm-wiki.md): Architecture e Operations.
- [Schema locale](../AGENTS.md): strati, conservazione degli originali e manifesto.
- [Consegna](../sources/consegna-esame.md): percorsi d'esame.
- [Audit](../sources/audit-dati.md): snapshot e limiti della scansione.
- [Progetto Python](../sources/progetto-python.md) per classificazione e input storici.
