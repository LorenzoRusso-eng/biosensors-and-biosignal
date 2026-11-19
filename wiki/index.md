---
type: index
updated: 2026-11-18
status: active
---

# Wiki di Biosensors and Biosignal

Base di conoscenza del progetto sulla classificazione di cinque fonemi da EEG
e fEMG. Prima compilazione: 17 novembre 2026, a partire dalle fonti locali e
dall'audit del 12 novembre. La [classificazione Python](sources/progetto-python.md)
legge i MAT di Sub1–Sub9, conserva gli assi canali × campioni × trial e riprende
le formule dei classificatori MATLAB.
Gli `.npz` documentano l'esecuzione storica.

Inizia dalla [sintesi](overview.md), poi consulta lo
[stato del progetto](project/stato-e-roadmap.md) e le
[questioni aperte](project/questioni-aperte.md). Le regole operative sono nello
[schema](AGENTS.md); i comandi di avvio restano nel [README](../README.md).

Per studiare il codice, leggi il [report MATLAB in due parti](../reports/report_codice_matlab.md):
panoramica della pipeline e schede dettagliate di tutti i 41 file `.m`.
Lo [snapshot del codice](../reports/matlab_code_inventory.json) ne registra
la copertura e gli hash; l'esame completo ha aggiunto le questioni Q09-Q11.

## Sintesi

| Pagina | Contenuto |
| --- | --- |
| [Quadro del progetto](overview.md) | Obiettivo, dati disponibili, limiti e percorso di lettura. |

## Fonti integrate

| Pagina | Contenuto |
| --- | --- |
| [Consegna d'esame](sources/consegna-esame.md) | Protocollo, regola di onset, limiti della replica ICA, baseline e requisiti del PDF. |
| [Audit dei dati](sources/audit-dati.md) | Snapshot del 12 novembre, disponibilità effettiva e limiti della scansione. |
| [Note del dataset](sources/note-dataset.md) | Indicazioni originali su Sub0, Sub2, Sub3, Sub4 e script principale. |
| [Codice MATLAB](sources/codice-matlab.md) | Esame statico dei 41 file, report dettagliato, scelte e ostacoli alla riproduzione. |
| [Modello LLM Wiki](sources/modello-llm-wiki.md) | Origine dell'architettura della wiki e adattamenti al progetto. |
| [Progetto Python](sources/progetto-python.md) | Caricamento MAT, corrispondenza delle feature, figure e ambiente. |

## Concetti e metodo

| Pagina | Contenuto |
| --- | --- |
| [Protocollo e segnali](concepts/protocollo-e-segnali.md) | Classi, stream, canali, frequenze e dizionario delle variabili MAT. |
| [Preprocessing e feature](concepts/preprocessing-e-feature.md) | Pipeline descritta, differenze del codice e vincoli dei dati già elaborati. |
| [Allineamento dei trial](concepts/allineamento-trial.md) | Identità dei trial, ritardi cue/onset ricavati dai MAT, copertura comune e maschere fEMG. |
| [Validazione e reporting](concepts/validazione.md) | Cinque fold, metriche, confronti e separazione training/test. |

## Gestione del progetto

| Pagina | Contenuto |
| --- | --- |
| [Stato e roadmap](project/stato-e-roadmap.md) | Funzionalità presenti e sequenza proposta per i prossimi sviluppi. |
| [Questioni aperte](project/questioni-aperte.md) | Contraddizioni, lacune e criteri per considerarle risolte. |
| [Decisioni](project/decisioni.md) | Scelte per la wiki, rimozione del preprocessing Python e decisioni scientifiche aperte. |

## Manutenzione

- [Registro cronologico](log.md): integrazioni, sintesi persistenti e controlli.
- [Schema della wiki](AGENTS.md): convenzioni e workflow di ingest, query e lint.
- [Manifesto delle fonti](sources/manifest.json): file letti e SHA-256 registrati.
- [Controllo automatico](../scripts/check_wiki.py): eseguire `uv run scripts/check_wiki.py`.

Per cercare nel testo: `rg -n "argomento" wiki`. In Obsidian aprire come vault
la **radice del progetto**, così anche i link a `docs/`, `data/` e `reports/`
restano nel vault. Non occorrono plugin o configurazioni aggiuntive.
