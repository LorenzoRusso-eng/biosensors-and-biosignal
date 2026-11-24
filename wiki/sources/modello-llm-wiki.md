---
type: source
updated: 2026-11-23
status: active
---

# Fonte: modello LLM Wiki

**Originale:** [llm-wiki.md](../../llm-wiki.md), letto il 17 novembre 2026.
Descrive un modello generale di base di conoscenza mantenuta dall'LLM; non
contiene evidenze scientifiche su EEG, EMG o sul dataset.

## Idee adottate

- Separare fonti, conoscenza compilata e schema operativo.
- Integrare ogni fonte nelle pagine pertinenti, mantenendo collegamenti,
  contraddizioni e sintesi persistenti.
- Usare un indice per argomento e un registro cronologico append-only.
- Distinguere integrazione delle fonti, domande e controllo della coerenza.

## Adattamento locale

Il progetto conserva gli originali in `docs/`, `data/` e `matlab code/`.
La wiki li
collega dove si trovano, senza creare una copia `raw/`. I report sono artefatti
derivati e il manifesto registra lo snapshot letto. Non servono servizi di
ricerca, embedding o dipendenze aggiuntive per questa dimensione della wiki.
La scelta è registrata nelle [decisioni](../project/decisioni.md); le procedure
sono nello [schema](../AGENTS.md) e la navigazione nell'[indice](../index.md).

## Fonti

- [Documento originale](../../llm-wiki.md): Architecture, Operations, Indexing and logging, Note.
