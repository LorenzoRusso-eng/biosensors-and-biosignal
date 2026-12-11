---
type: index
updated: 2026-12-11
status: active
---

# Wiki di Biosensors and Biosignal

Base di conoscenza del progetto sulla classificazione di cinque fonemi da EEG
e fEMG. Prima compilazione: 17 novembre 2026, a partire dalle fonti locali e
dall'audit del 12 novembre. La [classificazione Python](sources/progetto-python.md)
esegue la fusione EEG–fEMG al cue per Sub1 e Sub3–Sub9 e conserva gli
assi canali × campioni × trial. La early fusion concatena la bandpower EEG
con le statistiche dell'inviluppo fEMG. La [mid fusion](concepts/validazione.md#mid-fusion-con-latenti-slda)
classifica i latenti ottenuti dalle due proiezioni sLDA per fold.
La [late fusion](concepts/validazione.md#late-fusion-con-soft-voting)
fa la media delle probabilità prodotte dalle sLDA delle due modalità.
La [fusione con latenti EEG](concepts/validazione.md#fusione-con-latenti-eeg)
classifica le coordinate EEG insieme alle feature fEMG originali.
Le [classificazioni solo EEG e solo fEMG](concepts/validazione.md#classificazione-su-una-sola-modalità)
usano le stesse coppie e partizioni della fusione a parità di seme e
impostazione dello scarto. Il solo EEG usa l'intera epoca da −3 a +4 s
dal cue nella scansione esplorativa a `tmax` e con `--all-windows`.
La [validazione annidata del tmax](concepts/validazione.md#validazione-annidata-del-tmax)
cerca la finestra fra −2 e +2 s anche per il solo EEG e valuta una
predizione per trial dei fold esterni.
Il [registro delle verifiche](log.md#2026-12-05-ingest--classificazione-eeg-e-femg-sui-trial-comuni)
riporta la scansione fEMG completa e la prova EEG con finestre campionate
sull'intervallo comune della prima versione.
La [verifica sull'intera epoca EEG](log.md#2026-12-05-ingest--solo-eeg-sullintera-epoca)
documenta la prova su Sub1.
La [valutazione di tutte le finestre](concepts/validazione.md#valutazione-di-tutte-le-finestre)
addestra una pipeline per fold sui trial di training e salva tutte le
predizioni fuori campione raggruppate per trial.
Il [confronto delle dodici run](concepts/validazione.md#confronto-delle-dodici-run-con-e-senza-scarto)
riporta le accuracy dei sei metodi con 1.586 coppie dopo lo scarto e
2.017 coppie senza scarto, con verifiche a parità di trial e intervallo.
Il [confronto tra all-windows e nested-tmax](concepts/validazione.md#confronto-tra-all-windows-e-nested-tmax)
include le dodici run annidate del 7 dicembre e l'accuracy dei due modelli
sugli stessi trial, fold e centri di test. La panoramica locale in
`results/panoramica-all-windows-nested-tmax.html` affianca anche i risultati
con e senza scarto sulle coorti originali o sulle coppie di test comuni.
L'[F1 individuale e generale](concepts/validazione.md#f1-individuale-e-generale)
è riportato nelle viste del report. Sono disponibili sia la media a pari
peso sia l'aggregazione pesata per numerosità di test.
Il [confronto F1 con e senza scarto](concepts/validazione.md#f1-con-e-senza-scarto-dei-trial)
quantifica risultati e incertezza sulle coorti originali e sulle coppie di test comuni.
La [griglia per fonema e modello](concepts/validazione.md#metriche-per-fonema-e-modello)
confronta recall, precisione e F1 dei sei metodi, anche sulle sole coppie
scartate.
Le [matrici di confusione per metodo](concepts/validazione.md#matrici-di-confusione-per-metodo-e-soggetto)
si possono filtrare per soggetto, durata, protocollo, scarto e
normalizzazione. La vista di gruppo include la media a pari peso per soggetto.
Le [schede sugli scarti e sui t-SNE](concepts/validazione.md#trial-scartati-per-fonema-e-t-sne)
mostrano i motivi di scarto per fonema e le feature dei trial conservati e
scartati nella stessa proiezione.
Il [confronto della fusione per fonema](concepts/validazione.md#confronto-della-fusione-per-fonema)
riporta gli scambi /ee/–/ar/, il F1 pesato e il guadagno di recall per ogni
fusione. Il report locale include i t-SNE di un fold di test di Sub5.
Una [verifica dello screening EEG](log.md#2026-12-05-query--screening-eeg-nei-quattro-secondi-comuni-al-cue)
quantifica le coppie recuperabili applicando la soglia all'intervallo
comune della fusione da −2 a +2 s dal cue.
La [verifica della normalizzazione per trial](concepts/preprocessing-e-feature.md#scarto-dei-trial-dopo-normalizzazione-e-signed-log)
riporta gli scarti EEG, fEMG e delle coppie dopo z-score e signed log.
I dati dei soggetti sono in `data/` e i sorgenti MATLAB in `matlab code/`.
L'[estrazione fEMG in MATLAB](concepts/preprocessing-e-feature.md#estrazione-femg-in-matlab)
genera un MAT per soggetto. Python [abbina i trial](concepts/allineamento-trial.md#epoche-femg-con-pulizia-iqr)
per la fusione e permette di [disattivare lo scarto EEG e fEMG](../README.md#controllare-lo-scarto-dei-trial).
Il [registro](log.md) documenta l'esecuzione storica dagli `.npz` e il primo
run della early fusion su 1.586 coppie al cue in `results/run-early-fusion/`.
Documenta anche il preprocessing nativo in MATLAB, con otto MAT fEMG al cue
nelle cartelle dei soggetti in `data/`.
La [scansione completa della fusione con latenti EEG](log.md#2026-12-02-query--scansione-completa-della-fusione-con-latenti-eeg)
riporta i risultati di Sub1 e Sub3–Sub9 per le due durate.
La [misura dei tempi su Sub9](log.md#2026-11-28-query--tempi-di-mid-ed-early-fusion-su-sub9)
confronta mid ed early fusion sulle 268 coppie utilizzabili del soggetto.
Le due scansioni sono state [ripetute con l'alimentatore collegato](log.md#2026-11-29-query--ripetizione-su-sub9-con-alimentatore).
Un [confronto dei thread numerici](log.md#2026-11-29-query--effetto-dei-thread-numerici-su-sub9)
misura l'effetto dei limiti da 1 a 16 su un campione di finestre di Sub9.
Una [prova sui fold esterni](log.md#2026-12-07-query--prova-di-parallelismo-dei-fold-esterni)
misura la classificazione annidata campionata su Sub5 con uno, due e quattro worker.
Il [confronto fra finestre singole e blocchi](log.md#2026-12-07-query--raggruppamento-delle-finestre-nella-validazione-annidata)
misura l'effetto del raggruppamento dei lavori inviati ai due worker.
Il [confronto tra fold interni ed esterni](log.md#2026-12-07-query--confronto-tra-fold-interni-ed-esterni-in-parallelo)
misura la classificazione in sequenza e con due worker per early fusion e solo fEMG.
Una [misura della RAM](log.md#2026-11-29-query--picco-di-ram-su-sub9)
riporta i picchi residenti dei due metodi su Sub9.
Una [prova con due processi](log.md#2026-11-29-query--due-processi-in-parallelo-per-la-fusione)
confronta mid ed early fusion eseguite in sequenza e in parallelo.

Inizia dalla [sintesi](overview.md), poi consulta lo
[stato del progetto](project/stato-e-roadmap.md) e le
[questioni aperte](project/questioni-aperte.md). Le regole operative sono nello
[schema](AGENTS.md) e i comandi di avvio sono nel [README](../README.md#ambiente-e-avvio).

Per studiare il codice, leggi il [report MATLAB in due parti](../reports/report_codice_matlab.md):
panoramica della pipeline e schede dettagliate di tutti i 41 file `.m`.
Lo [snapshot del codice](../reports/matlab_code_inventory.json) ne registra
la copertura e gli hash; l'esame completo ha aggiunto le questioni Q09-Q11.

Il [report dei controlli](../reports/report_controlli.md) documenta dove
vengono verificate struttura, dimensioni, selezione dei trial e integrità
delle fonti, con l'esito di ciascun controllo e i riferimenti al codice.

## Sintesi

| Pagina | Contenuto |
| --- | --- |
| [Guida alla wiki](readme.md) | Percorsi di lettura, consultazione locale e comando di verifica. |
| [Quadro del progetto](overview.md) | Obiettivo, dati disponibili, limiti e percorso di lettura. |

## Fonti integrate

| Pagina | Contenuto |
| --- | --- |
| [Consegna d'esame](sources/consegna-esame.md) | Protocollo, regola di onset, limiti della replica ICA, baseline e requisiti del PDF. |
| [Audit dei dati](sources/audit-dati.md) | Snapshot del 12 novembre, disponibilità effettiva e limiti della scansione. |
| [Note del dataset](sources/note-dataset.md) | Indicazioni originali su Sub0, Sub2, Sub3, Sub4 e script principale. |
| [Codice MATLAB](sources/codice-matlab.md) | Esame statico dei 41 file, report dettagliato, scelte e ostacoli alla riproduzione. |
| [Modello LLM Wiki](sources/modello-llm-wiki.md) | Origine dell'architettura della wiki e adattamenti al progetto. |
| [Progetto Python](sources/progetto-python.md) | Caricamento MAT, feature, sLDA con QIS, matrici di confusione per entrambe le durate e ambiente. |

## Concetti e metodo

| Pagina | Contenuto |
| --- | --- |
| [Protocollo e segnali](concepts/protocollo-e-segnali.md) | Classi, stream, canali, frequenze e dizionario delle variabili MAT. |
| [Preprocessing e feature](concepts/preprocessing-e-feature.md) | Pipeline descritta, verifica della replica fEMG dagli XDF e vincoli dei dati già elaborati. |
| [Allineamento dei trial](concepts/allineamento-trial.md) | Identità dei trial, intervallo comune al cue, selezione di Sub3 e verifiche storiche sui MAT. |
| [Validazione e reporting](concepts/validazione.md) | sLDA con QIS, confronto nativo con MATLAB su Sub5, modalità singole e fusione, selezione annidata di `tmax`. |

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
la **radice del progetto** per aprire anche i link a `docs/`, `data/`,
`matlab code/` e `reports/`. Non occorrono plugin o configurazioni aggiuntive.
