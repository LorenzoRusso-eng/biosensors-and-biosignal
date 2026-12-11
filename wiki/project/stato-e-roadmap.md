---
type: project
updated: 2026-12-08
status: active
---

# Stato e roadmap

## Stato all'8 dicembre 2026

| Componente | Stato |
| --- | --- |
| Ambiente | Python 3.12 e `uv`, dipendenze della pipeline in `pyproject.toml` e `uv.lock`. |
| Avvio | `code/main.py` legge i MAT EEG e fEMG dalle cartelle dei soggetti in `data/`. |
| Originali | Consegna PDF in `docs/`, registrazioni XDF e MAT dei soggetti in `data/`, sorgenti MATLAB in `matlab code/`. |
| Audit | Script e snapshot del 12 novembre disponibili; non rieseguiti per creare la wiki. |
| Conoscenza | Wiki inizializzata con schede fonte, concetti, lacune e decisioni; manutenzione descritta nello schema. |
| Preprocessing fEMG MATLAB | Eseguito con MATLAB R2026a. Otto MAT al cue con 2.100 epoche da Sub1 e Sub3–Sub9 nelle rispettive cartelle in `data/`. [Script e formato](../concepts/preprocessing-e-feature.md#estrazione-femg-in-matlab). |
| Classificazione Python | Solo EEG, solo fEMG ed early, mid, late fusion e fusione con latenti EEG sulle stesse coppie al cue di Sub1 e Sub3–Sub9. La CLI offre la scansione esplorativa a `tmax`, `--all-windows` con fold per trial e `--nested-tmax` con griglia comune da −2 a +2 s, anche per il solo EEG. `--no-exclude-trials` disattiva lo scarto EEG e fEMG. [Metodo](../concepts/validazione.md), [opzioni CLI](../../README.md#riprodurre-la-baseline-del-problema). |
| Risultati | Dodici run `--all-windows` e dodici `--nested-tmax` complete sugli otto soggetti. Ciascuno dei sei metodi è stato valutato su 1.586 coppie con scarto e 2.017 senza scarto. A 1 s senza scarto, i massimi sono 36,29% per la early fusion all-windows e 63,16% per la mid fusion annidata. Il [confronto](../concepts/validazione.md#confronto-tra-all-windows-e-nested-tmax) include le metriche sugli stessi trial e centri di test. |

Questa tabella sintetizza [README](../../README.md),
[configurazione](../../pyproject.toml), [comando di classificazione](../../code/main.py) e
[audit](../sources/audit-dati.md). Lo snapshot del codice è descritto nella
[scheda Python](../sources/progetto-python.md).
Il registro riporta conteggi e verifiche della
[prova completa della CLI su Sub5](../log.md#2026-11-24-ingest--avvio-python-e-verifica-completa-su-sub5)
e del [confronto dei tempi di mid ed early fusion su Sub9](../log.md#2026-11-28-query--tempi-di-mid-ed-early-fusion-su-sub9),
[ripetuto con l'alimentatore collegato](../log.md#2026-11-29-query--ripetizione-su-sub9-con-alimentatore).

## Sequenza proposta

1. **Definire la domanda d'esame.** Concordare uno dei percorsi o un confronto
   delimitato; chiarire soggetti, condizioni e rappresentazioni incluse.
2. **Definire provenienza e selezione.** Ricostruire il
   [registro dei trial](../concepts/allineamento-trial.md), separare le modalità
   disponibili e risolvere o escludere con motivazione i casi ambigui.
3. **Fissare il protocollo di valutazione.** Stabilire cinque fold, stratificazione,
   seme, selezione delle finestre e reporting secondo la
   [validazione](../concepts/validazione.md).
4. **Usare la baseline Python come riferimento.** I comandi e la configurazione
   metodologica sono documentati nel [README](../../README.md#riprodurre-la-baseline-del-problema).
5. **Eseguire il confronto scelto.** Usare gli stessi trial e split dove si
   confrontano modalità o modelli; riportare metriche, conteggi e limiti.
6. **Integrare risultati e conclusioni.** Salvare artefatti derivati in `reports/`,
   poi aggiornare concetti, questioni aperte, indice e registro della wiki.

Questa sequenza è una proposta di lavoro, non un'approvazione del percorso o
un'autorizzazione implicita a cambiare gli originali. Uno studio EEG
cue-aligned o EMG separato può partire senza risolvere ogni caso di fusione,
purché selezioni e limiti siano espliciti.

## Dipendenze ancora aperte

Le [questioni Q01-Q08](questioni-aperte.md) descrivono pairing, Sub3, condizioni,
intermedi, bande, normalizzazione e scelte sperimentali. Le
[decisioni](decisioni.md) distinguono ciò che è adottato dalle proposte.
Per il quadro generale vedi la [sintesi](../overview.md).

## Fonti

- [README](../../README.md): Stato del progetto, Ambiente e avvio.
- [Progetto Python](../sources/progetto-python.md): file e configurazione dello snapshot.
- [Classificazione](../../code/main.py) per l'avvio dei metodi e il salvataggio dei risultati.
- [pyproject.toml](../../pyproject.toml): versione Python e dipendenze.
- [Consegna](../sources/consegna-esame.md): percorsi d'esame e valutazione.
- [Audit](../sources/audit-dati.md): Indicazioni per le prossime analisi.
- [Schema della wiki](../AGENTS.md): manutenzione e conservazione degli originali.
