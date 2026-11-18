---
type: source
updated: 2026-11-17
status: active
---

# Fonte: consegna d'esame

**Originale:** [Exam B&B 2026](../../docs/Exam_B&B_2026.pdf), 21 pagine.
**Lettura:** 17 novembre 2026; testo completo, verifica visiva delle tabelle e
dei contenuti alle pp. 4-6 e 8-9. Approfonditi ICA e movement onset nei
§§6.1 e 6.3. Non è una riproduzione sperimentale dei risultati.

## Contenuto utile

| Pagine | Contenuto |
| --- | --- |
| 1-4 | Motivazione, dieci partecipanti, cinque fonemi, 60 ripetizioni per fonema, paradigma a cue visivo e acquisizione LSL. |
| 4-6 | Filtri, ICA EEG, envelope EMG, epoche, allineamento e criteri di qualità. |
| 6-10 | Feature EMG, MRCP, bandpower, early fusion, finestre di 0,5 e 1 s, sLDA e cinque fold. |
| 10-11 | Matrici di confusione e t-SNE di riferimento. |
| 12-14 | Quattro percorsi d'esame: feature, fusione, classificatori, modelli sequenziali. |
| 15-18 | Metriche, reporting, selezione delle feature nel training e sviluppo dei modelli. |
| 19-21 | Elettrodi tattoo PEDOT:PSS, otto muscoli, adesione e qualità dei canali. |

La fusione baseline concatena feature temporali fEMG e bandpower EEG, escludendo
gli MRCP da quella combinazione (§7.3). La tabella 7.2 a p. 9 riporta la fusione
solo per Sub5, Sub6, Sub8 e Sub9. Il massimo di **81,87%** è per Sub8, finestra
di 1 s; è accuracy riportata dalla fonte. Non è una media sulla coorte né una
misura ottenuta dal progetto Python.

L'appendice A richiede weighted F1, altre metriche, matrici di confusione,
numerosità, variabilità e configurazione della valutazione. L'appendice B
richiede separazione tra training e test e feature selection nel training.

## ICA e movement onset: quanto specifica il testo

Il §6.1, p. 4, descrive ICA dopo filtraggio e ricampionamento a 256 Hz:
identificazione automatica con procedure EEGLAB delle componenti associate a
movimenti oculari, attività muscolare e canali rumorosi, più un'ispezione
aggiuntiva delle componenti muscolari legate al parlato nelle regioni temporali.
Il testo cita criteri di rifiuto predefiniti, ma non li elenca; non specifica
algoritmo e parametri ICA, soglie del rilevatore o componenti rimosse nelle
singole registrazioni. Si può reimplementare una procedura coerente con questa
descrizione dichiarando le scelte, senza certificare l'identità numerica con
la pulizia originaria. L'assenza degli intermedi, da sola, non impedisce di
eseguire una nuova ICA dagli XDF.

Il §6.3, p. 5, fornisce invece una regola operativa per l'onset: massimo
dell'ampiezza EMG in una finestra di circa -0,5/+0,5 s rispetto al cue e
primo istante in cui il segnale supera il 20% di quel massimo. La regola
principale è quindi implementabile dal testo, anche se il codice distribuito
è incompleto. Restano da esplicitare dettagli come l'aggregazione dei canali
e la gestione dei trial senza una rilevazione affidabile; vedi
[allineamento](../concepts/allineamento-trial.md).

La fonte riferisce inoltre che l'allineamento al movimento non ha mostrato
un chiaro miglioramento e che la maggior parte delle analisi rimane basata
sul cue. È una descrizione dello studio nel documento, non un nuovo risultato
del progetto Python.

## Limiti e contrasti

La descrizione nominale non coincide automaticamente con i file distribuiti.
L'[audit](audit-dati.md) trova blocchi mancanti, MAT non uniformi e metadati di
condizione incompleti. La consegna cita loud e silent, ma i marker non
identificano la condizione trial per trial.

Le bande della tabella 7.1 sono theta 4-7 Hz e alpha 8-12 Hz; il
[codice](codice-matlab.md) usa anche 4-8 Hz e 8-13 Hz. Il preprocessing EEG
descritto include ICA, ma gli intermedi richiesti dallo script non sono presenti.
Questi contrasti restano nelle [questioni aperte](../project/questioni-aperte.md).

## Pagine interessate

[Protocollo](../concepts/protocollo-e-segnali.md),
[preprocessing e feature](../concepts/preprocessing-e-feature.md),
[allineamento](../concepts/allineamento-trial.md),
[validazione](../concepts/validazione.md),
[roadmap](../project/stato-e-roadmap.md).

## Fonti

- [PDF originale](../../docs/Exam_B&B_2026.pdf): sezioni e pagine indicate sopra.
