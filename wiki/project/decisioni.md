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

**Data:** 2026-11-18. **Stato:** adottata per la riproduzione richiesta.

I due punti d'ingresso Python seguono preprocessing e classificazione dei
§§6–7. Il preprocessing parte dagli XDF. La classificazione usa le epoche
con identità di marker conservata e genera le tabelle e le figure 7.2–7.7.
Sub5 con allineamento al cue è l'avvio predefinito. I parametri operativi
sono elencati accanto ai comandi. [README](../../README.md#riprodurre-la-baseline-del-problema).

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
- [Pipeline Python](../sources/progetto-python.md): riproduzione dei §§6–7.
