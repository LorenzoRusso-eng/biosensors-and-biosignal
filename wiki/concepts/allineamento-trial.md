---
type: concept
updated: 2026-11-18
status: active
---

# Allineamento e identità dei trial

La fusione richiede che le due modalità rappresentino **lo stesso trial**.
Uguaglianza della classe e stessa lunghezza degli array sono controlli necessari,
ma insufficienti: ogni classe compare molte volte. La tabella riassume le
anomalie dell'[audit](../sources/audit-dati.md) e il confronto delle varianti
EEG `_mo` di Sub4.

## Casi da risolvere

| Caso | Evidenza | Impatto |
| --- | --- | --- |
| Sub2 | `block1.xdf` assente; EMG block2 vuoto. I 150 marker EMG coincidono con la prima metà EEG; il codice assegna la seconda. | Non accettare automaticamente la selezione MATLAB per il pairing. |
| Sub3 | La nota richiede l'esclusione dei primi 15 min di block1; il codice taglia indici EMG MATLAB 151-225. | Ricostruire il legame tra tempi raw e indici, senza equiparare i due tagli. |
| Sub4 | EMG block1 vuoto; `mark` ripulito è sottosequenza dei marker del secondo blocco, mentre il codice sceglie la prima metà. | Servono provenienza delle epoche e maschera di selezione. |
| Sub3 e Sub5-Sub9 | 300 epoche `env`, 450 `markers`; struttura `EEG.markers[:150] + EEG.markers`. | Le etichette hanno un prefisso duplicato; questo non prova epoche duplicate. |
| Sub4 | 150 epoche `env`, 300 `markers` EMG. Le 150 epoche EEG `_mo` corrispondono alle epoche EEG 151–300 allineate al cue. | Per le varianti EEG `_mo`, le etichette sono `markers(151:300)` del MAT EEG. Il pairing con EMG richiede la provenienza dei trial. |
| Tutti i MAT EMG | `envrm` e `mark` hanno pari numerosità; mancano ID espliciti dei trial rimossi. | Numerosità coerente non ricostruisce l'unione con EEG. |

Le [note originali](../sources/note-dataset.md) e il
[codice](../sources/codice-matlab.md) restano consultabili separatamente.
Le questioni hanno ID Q01-Q03 nel [registro delle lacune](../project/questioni-aperte.md).

## Allineamento al movimento: regola disponibile nella consegna

**Descrizione della consegna:** il §6.3, p. 5, definisce per ogni trial
una finestra di ricerca EMG di circa -0,5/+0,5 s rispetto al cue. Individua
il massimo dell'ampiezza nella finestra e assume come onset il primo istante
in cui il segnale supera il 20% di quel massimo. Dopo l'allineamento, le
finestre sono -2/+2 s per EMG e -3/+4 s per EEG. La regola principale può
essere implementata in Python a partire dagli XDF con EMG disponibile.
Fonte: [consegna](../sources/consegna-esame.md), §6.3.

**Comportamento letto nel codice:** `gtec_pipeline_eeg.m`, righe 131-136,
ha un tentativo commentato che usa envelope, normalizzazione dei canali,
media e smoothing; cerca il campione pre-picco più vicino a una soglia
espressa con `0.2*peak_i`, dove `peak_i` è l'indice del picco e non la sua
ampiezza. Le righe attive 144-150 usano `onset` senza calcolarlo. Non è
quindi una traduzione eseguibile e verificata della regola della consegna.
Fonte: [codice](../sources/codice-matlab.md), report M01.

**Interpretazione per una reimplementazione:** si può seguire la regola
del testo senza inventare da zero un metodo di onset. Occorre dichiarare
la rappresentazione EMG e l'aggregazione dei canali usate dal rilevatore,
l'eventuale smoothing e il trattamento dei trial senza una rilevazione
affidabile. Il PDF lascia aperti questi dettagli. Resta da verificare se gli
onset stimati con la regola della consegna coincidano con quelli usati per
produrre le varianti `_mo` distribuite. La consegna riferisce
che la maggior parte dei risultati usa il cue, senza un chiaro vantaggio
dell'onset: è un risultato della fonte, non misurato dal progetto Python.

**Verifica diretta di Sub4 (18 novembre 2026):** per ciascuna delle 150
epoche in `MATclasseeg_mo`, `MATclassmrcp_mo` e `MATclassmrcp_mo_car`,
è stata trovata una sola corrispondenza dopo traslazione nella rispettiva
variante allineata al cue. Tutti i campioni sovrapposti coincidono
esattamente sui 64 canali. L'ordine è quello delle epoche 151–300 per
tutte e tre le varianti. La verifica riguarda le epoche EEG nello stesso
file. [MAT EEG di Sub4](../../data/Recordings/Sub4/EEGextracted2.mat).

## Registro dei trial proposto

Il report raccomanda una tabella di provenienza; la struttura seguente è una
**proposta per l'implementazione**, non un file già esistente:

| Campo | Significato |
| --- | --- |
| `subject`, `block`, `trial_id` | Identità univoca e persistente del trial; non la sola classe. |
| `cue_timestamp_s`, `label` | Timestamp del cue in secondi e marker 1-5. |
| `condition` | Loud/silent solo con evidenza; altrimenti condizione sconosciuta esplicita. |
| `eeg_index`, `emg_index` | Indici delle epoche, con convenzione 0-based o 1-based dichiarata e valore mancante se assenti. |
| `source_file`, `representation` | Provenienza e variante cue/movement, `env`/`envrm`, ecc. |
| `included`, `exclusion_reason` | Maschere tracciabili e motivo dell'esclusione. |

La forma concreta e l'eventuale separazione in più tabelle restano da decidere.
Per confronti tra modalità selezionare gli stessi trial e riusare gli stessi
split, come descritto nella [validazione](validazione.md).

## Identità del trial nella baseline Python

Gli `.npz` conservano una riga per marker XDF con `block`, `cue_s`,
`reference_s` e `labels`, più gli indici 0-based `eeg_rows` e `emg_rows` delle
epoche conservate. La fusione usa l'intersezione degli indici e corregge la
differenza fra l'origine EEG a −3 s e quella fEMG a −2 s. Il cue è il
riferimento predefinito. Per l'onset si usa il massimo degli envelope fEMG
disponibili a ogni campione, prima della normalizzazione. Le epoche sono
interpolate sui timestamp LSL sincronizzati e regolarizzati. In modalità
onset, i blocchi senza fEMG non contribuiscono epoche.
[Preprocessing](../../preprocessing/main.py), [classificazione](../../classification/main.py).

Nell'esecuzione onset su Sub5, 228 dei 299 marker con almeno un'epoca
conservata superano la soglia nei primi 5 ms della ricerca. Il riferimento
di quei trial è vicino al limite iniziale di −0,5 s. [Registro dell'esecuzione](../log.md).

## Controlli prima della fusione

Verificare unicità degli ID, corrispondenza tra epoche ed etichette, copertura
delle finestre e identità degli eventi. Controllare sincronizzazione LSL,
Fs e offset: EEG cue-aligned parte da -3 s, EMG da -2 s.

La funzione di fusione distribuita converte `n` in `n_emg` con il rapporto
delle frequenze, senza correggere tale differenza delle origini. Passare
direttamente le epoche complete produce finestre su tempi fisici diversi.
Il parametro `t` è convertito in indice dall'origine dell'array; non è già
un tempo rispetto al cue. Questa criticità è indipendente dall'identità dei
trial e richiede un asse comune esplicito: [report MATLAB, M06](../../reports/report_codice_matlab.md),
`classifydata_emg_eeg.m`, righe 28-62; [Q11](../project/questioni-aperte.md).

L'audit ha lasciato il dejitter disabilitato e osserva timestamp numerici non
strettamente crescenti; non interpretarli automaticamente come dropout e non
ordinare i timestamp separatamente dai campioni.

La modalità con meno trial non va ottenuta troncando l'altra per far coincidere
le dimensioni. Ogni esclusione deve lasciare traccia nel registro e nei
conteggi riportati. Vedi [protocollo e segnali](protocollo-e-segnali.md).

## Fonti

- [Consegna](../sources/consegna-esame.md): §6.3, p. 5, regola di onset, finestre e limiti descritti dallo studio.
- [Audit](../sources/audit-dati.md): Etichette e allineamento tra modalità; Timestamp e copertura degli eventi; Indicazioni per le prossime analisi.
- [Note](../sources/note-dataset.md): esclusioni Sub2-Sub4.
- [Codice](../sources/codice-matlab.md): selezioni per soggetto in `combine_data2.m`.
- [MAT EEG di Sub4](../../data/Recordings/Sub4/EEGextracted2.mat): confronto delle tre varianti `_mo` con le rispettive epoche allineate al cue, documentato nel [registro](../log.md).
- [Pipeline Python](../sources/progetto-python.md): formato `.npz` e associazione per riga del marker.
