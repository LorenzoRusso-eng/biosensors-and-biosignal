---
type: project
updated: 2026-11-24
status: active
---

# Stato e roadmap

## Stato al 24 novembre 2026

| Componente | Stato |
| --- | --- |
| Ambiente | Python 3.12 e `uv`, dipendenze della pipeline in `pyproject.toml` e `uv.lock`. |
| Avvio | `main.py` controlla l'ambiente. `code/main.py` legge i MAT EEG da `data/SubN/` e i MAT fEMG da `results/emg_preproc/SubN/`. |
| Originali | Consegna PDF in `docs/`, registrazioni XDF e MAT dei soggetti in `data/`, sorgenti MATLAB in `matlab code/`. |
| Audit | Script e snapshot del 12 novembre disponibili; non rieseguiti per creare la wiki. |
| Conoscenza | Wiki inizializzata con schede fonte, concetti, lacune e decisioni; manutenzione descritta nello schema. |
| Preprocessing fEMG MATLAB | Estrae epoche al cue dai blocchi XDF disponibili e salva un MAT per soggetto in `results/emg_preproc/`. [Script e formato](../concepts/preprocessing-e-feature.md#estrazione-femg-in-matlab). |
| Classificazione Python | Feature e sLDA con QIS portate dal MATLAB, epoche al cue per Sub1 e Sub3–Sub9, IQR sul fEMG già elaborato e taglio temporale di Sub3/block1 ricavato dagli XDF. |
| Risultati | Il registro documenta la prima esecuzione dagli XDF su dieci soggetti con cue e Sub5 con onset. La classificazione dai MAT genera tabelle e figure in `results/`. |

Questa tabella sintetizza [README](../../README.md),
[configurazione](../../pyproject.toml), [entry point](../../main.py) e
[audit](../sources/audit-dati.md). Lo snapshot del codice è descritto nella
[scheda Python](../sources/progetto-python.md).
I conteggi e le verifiche della prima esecuzione sono nel [registro](../log.md).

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
- [main.py](../../main.py): comportamento dell'entry point.
- [pyproject.toml](../../pyproject.toml): versione Python e dipendenze.
- [Consegna](../sources/consegna-esame.md): percorsi d'esame e valutazione.
- [Audit](../sources/audit-dati.md): Indicazioni per le prossime analisi.
- [Schema della wiki](../AGENTS.md): manutenzione e conservazione degli originali.
