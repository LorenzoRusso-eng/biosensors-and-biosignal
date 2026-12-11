---
type: synthesis
updated: 2026-12-11
status: active
---

# Quadro del progetto

Il progetto studia la classificazione di cinque fonemi usando EEG, fEMG e la
loro combinazione. La consegna propone quattro percorsi: feature engineering,
fusione multimodale, confronto di classificatori e modelli sequenziali. La
scelta del percorso è ancora aperta; vedi [consegna](sources/consegna-esame.md)
e [decisioni](project/decisioni.md).

## Cosa sappiamo

L'[audit locale](sources/audit-dati.md) documenta 21 XDF e 18 MAT di epoche.
Nei MAT ci sono 2.550 epoche EEG, 2.250 EMG prima delle esclusioni e 1.942 EMG
nella variante ripulita, per Sub1-Sub9. Sono rappresentazioni in parte
alternative: questi numeri non si sommano come osservazioni indipendenti.
Sub10 ha solo XDF; Sub0 è una misura di prova.

Il [protocollo](concepts/protocollo-e-segnali.md) registra cinque classi con EEG
a 64 canali e fEMG a otto canali. I MAT EEG sono già ricampionati; i MAT EMG
contengono envelope normalizzati. Lo stato di elaborazione dei dati condiziona
quali [feature](concepts/preprocessing-e-feature.md) si possono ricavare.

La baseline documentata usa sLDA, finestre di 0,5 e 1 s e cinque fold. Il massimo
81,87% citato nel PDF è un risultato di riferimento, non un risultato Python
del progetto. La fusione nella tabella della consegna riguarda Sub5, Sub6, Sub8
e Sub9; non rappresenta tutti i dieci soggetti.
[Fonti: consegna, tabella 7.2 e abstract](sources/consegna-esame.md).

## Cosa limita le prossime analisi

La priorità è ricostruire la provenienza e l'[allineamento dei trial](concepts/allineamento-trial.md).
Etichette con lo stesso fonema non dimostrano che EEG ed EMG descrivano lo stesso
evento. Sub2, Sub3 e Sub4 richiedono controlli specifici; i vettori EMG
sovradimensionati non vanno corretti tagliandoli senza evidenza.

La prima esecuzione Python aveva usato epoche estratte dagli XDF.
`code/main.py` legge le epoche EEG e fEMG al cue di Sub1 e Sub3–Sub9.
Applica l'IQR al fEMG prima della fusione e usa i marker XDF di Sub3 per
il taglio dei primi 15 minuti. [Comandi e scelte](../README.md#riprodurre-la-baseline-del-problema),
[allineamento](concepts/allineamento-trial.md), [stato](project/stato-e-roadmap.md).

## Come usare questa wiki

Per scegliere un percorso di lettura, consulta la [guida alla wiki](readme.md).

Partire dall'[indice](index.md), seguire le schede fonte per i dettagli e
conservare le nuove sintesi utili nelle pagine pertinenti. La
[validazione](concepts/validazione.md) e la provenienza dei dati devono essere
definite prima del confronto dei modelli. Il
[modello LLM Wiki](sources/modello-llm-wiki.md) spiega perché le conoscenze
vengono mantenute in questi file anziché restare solo nella chat.

## Fonti

- [Consegna d'esame](sources/consegna-esame.md): sezioni 3-7, Tracks, appendici A-B.
- [Audit dei dati](sources/audit-dati.md): Risultati principali e Codice fornito e riproducibilità.
- [Codice MATLAB](sources/codice-matlab.md): limiti dell'esecuzione end-to-end.
- [README del progetto](../README.md): Stato del progetto e Ambiente e avvio.
- [Progetto Python](sources/progetto-python.md): entry point e configurazione.
- [Modello della wiki](sources/modello-llm-wiki.md): architettura e operazioni.
