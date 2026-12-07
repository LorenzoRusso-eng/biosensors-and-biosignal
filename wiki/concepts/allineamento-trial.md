---
type: concept
updated: 2026-12-07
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
| Sub2 | `block1.xdf` assente, EMG block2 vuoto e EEG `_mo` assente. | Escluso dalla classificazione dai MAT. |
| Sub3 | La nota richiede l'esclusione dei primi 15 min di block1. | Il caricatore rimuove i trial 1–83 ricavati dai timestamp XDF. |
| Sub4 | L'fEMG e l'EEG `_mo` provengono da block2, con inizio alla riga 151 dell'EEG cue. | Il caricatore incrocia l'fEMG con questo blocco. |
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
espressa con `0.2*peak_i`, dove `peak_i` indica la posizione del picco.
Le righe attive 144-150 usano `onset` senza calcolarlo.
Fonte: [codice](../sources/codice-matlab.md), report M01.

**Verifica sui MAT fEMG (19 novembre 2026):** il calcolo commentato
dell'indice di onset e il ritaglio commentato attorno a quell'indice
riproducono i centri delle epoche fEMG distribuite nei blocchi con XDF e
MAT. [Confronto campione per campione](preprocessing-e-feature.md#replica-degli-inviluppi-femg-dagli-xdf).

**Interpretazione per una reimplementazione:** si può seguire la regola
del testo senza inventare da zero un metodo di onset. Occorre dichiarare
la rappresentazione EMG e l'aggregazione dei canali usate dal rilevatore,
l'eventuale smoothing e il trattamento dei trial senza una rilevazione
affidabile. Il PDF lascia aperti questi dettagli. Per le varianti EEG
`_mo` resta da confrontare lo spostamento effettivo con quello stimato
dalla regola della consegna. La consegna riferisce
che la maggior parte dei risultati usa il cue, senza un chiaro vantaggio
dell'onset: è un risultato della fonte, non misurato dal progetto Python.

**Verifica diretta di Sub4 (18 novembre 2026):** per ciascuna delle 150
epoche in `MATclasseeg_mo`, `MATclassmrcp_mo` e `MATclassmrcp_mo_car`,
è stata trovata una sola corrispondenza dopo traslazione nella rispettiva
variante allineata al cue. Tutti i campioni sovrapposti coincidono
esattamente sui 64 canali. L'ordine è quello delle epoche 151–300 per
tutte e tre le varianti. La verifica riguarda le epoche EEG nello stesso
file. [MAT EEG di Sub4](../../data/Sub4/EEGextracted2.mat).

**Recupero del ritardo dai MAT (18 novembre 2026).** Gli header dei 18 MAT
EEG e fEMG di Sub1–Sub9 contengono epoche ed etichette. I timestamp dei cue e
gli offset per trial non sono salvati. Per recuperare l'offset si cerca nella
versione cue lo stesso campione che si trova a 0 s nella versione
`MATclasseeg_mo`, quindi si confronta l'intera sovrapposizione sui 64 canali.
Il controllo ha trovato una traslazione unica ed esatta per tutte le 2.100
epoche EEG `_mo` disponibili. La griglia è di 1/256 s. Sub2 è privo di
`MATclasseeg_mo`. In Sub1 il ritardo più positivo è di 129 campioni
(503,9 ms), per cui una ricerca strettamente limitata a ±128 campioni
perde almeno una corrispondenza.

Posto che lo zero nativo fEMG sia l'onset dello stesso trial, si colloca
l'epoca fEMG sul tempo del cue aggiungendo il ritardo onset meno cue
all'asse nativo. Per Sub5, Sub6, Sub8 e Sub9 gli offset EEG osservati vanno
da −0,5 a +0,5 s. La copertura nominale comune ai loro trial è quindi
[−1,5, +1,5] s rispetto al cue, date le epoche fEMG da −2 a +2 s rispetto
all'onset. La verifica delle coppie EEG–fEMG è distinta dal confronto
delle due versioni EEG ed è documentata sotto.
[MAT EEG di Sub1](../../data/Sub1/EEGextracted.mat),
[MAT EEG di Sub5](../../data/Sub5/EEGextracted2.mat),
[registro del controllo](../log.md).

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
riferimento predefinito. Il preprocessing storico ha stimato l'onset sul
massimo degli envelope fEMG a ogni campione, prima della normalizzazione.
Ha interpolato le epoche sui timestamp LSL sincronizzati e regolarizzati.
Per la variante onset ha escluso i blocchi senza fEMG.
[Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python),
[classificazione](../../code/main.py).

Nell'esecuzione onset su Sub5, 228 dei 299 marker con almeno un'epoca
conservata superano la soglia nei primi 5 ms della ricerca. Il riferimento
di quei trial è vicino al limite iniziale di −0,5 s. [Registro dell'esecuzione](../log.md).

## Coppie nella classificazione dai MAT

**Confronto con gli originali del 18 novembre 2026.** Per Sub5, Sub6, Sub8 e
Sub9 sono stati confrontati i 150 trial di ciascuno dei due blocchi XDF con
`MATclasseeg` e `MATclass_env`. Per ogni epoca la massima correlazione con i
cue candidati dello stesso blocco ha identificato l'indice atteso in tutte
le 1.200 epoche EEG e 1.200 epoche fEMG. Le forme confrontate erano quelle di
canali EEG MATLAB 1, 5, 6, 11, 16, 21, 31, 36, 41, 48, 51 e 64 filtrati a
0,8–16 Hz e confrontati a 32 Hz fra −2,25 e +3,25 s. Per l'fEMG sono stati
confrontati gli otto inviluppi RMS di 100 ms a 40 Hz fra −1,5 e +1,5 s,
dopo passa-banda 20–400 Hz e notch ±1 Hz alle armoniche di 50 Hz fino a
1.150 Hz. La correlazione è
su forme centrate e normalizzate per canale e usa il massimo su una griglia
di spostamenti rispetto al cue. [Script MATLAB di estrazione](../../matlab%20code/gtec_pipeline_eeg.m),
[esempio XDF](../../data/Sub8/block1.xdf), [registro](../log.md).

Per quei quattro soggetti i campioni EEG cue e `_mo` coincidono esattamente
nelle sovrapposizioni per tutti i 64 canali, dopo una traslazione per trial
entro ±0,5 s. Il ritardo misurato confrontando fEMG e XDF segue la stessa
traslazione, con scarto assoluto massimo di 15 ms dopo la correzione del
piccolo scarto EEG/XDF. La ricerca dei ritardi fEMG usa passi di 10 ms in
±0,8 s, quella EEG passi di 7,8125 ms in ±0,125 s. Il riscontro identifica
il riferimento nativo fEMG all'onset per questa coorte nei MAT distribuiti.

**Confronto esteso del riferimento fEMG (18 novembre 2026).** Lo stesso
riscontro fra cue XDF, EEG `_mo` e `MATclass_env` identifica l'onset anche
nei blocchi fEMG disponibili di Sub1, Sub3, Sub4 e Sub7. I dati di Sub4
provengono dal blocco 2. Tutte le epoche nei sei blocchi aggiuntivi risultano
entro 20 ms dalla traslazione EEG `_mo` dopo la correzione dello scarto
EEG/XDF. La correlazione è calcolata sui segnali per canale normalizzati
come sopra. A 512 Hz per Sub1 si usa il passa-alto di 20 Hz, il notch alle
armoniche di 50 Hz fino a 200 Hz e un RMS di 51 campioni.

| Soggetto e blocco | Epoche fEMG `env` | Scarto massimo rispetto all'onset EEG |
| --- | ---: | ---: |
| Sub1/block1 | 150 | 11,7 ms |
| Sub3/block1 | 150 | 10,9 ms |
| Sub3/block2 | 150 | 12,8 ms |
| Sub4/block2 | 150 | 11,1 ms |
| Sub7/block1 | 150 | 9,8 ms |
| Sub7/block2 | 150 | 13,0 ms |

Per Sub3/block1 il confronto sulle finestre fEMG filtrate a tratti lasciava
sei risultati oltre 20 ms. La verifica finale usa l'RMS dopo filtraggio
continuo dell'intero blocco e ricerca il ritardo del trial atteso a passi di
5 ms in ±2 s. La correlazione media fra canali è almeno 0,977 per ogni
trial e lo scarto massimo è 10,9 ms. Complessivamente sono compatibili con
l'onset tutte le 2.100 epoche `env` per cui esiste l'XDF fEMG corrispondente.
Per Sub2 l'XDF del blocco 1 è assente e il blocco 2 ha lo stream EMG vuoto.
Il riferimento assoluto fEMG di Sub2 resta indeterminato.
[Registrazione originale di Sub3](../../data/Sub3/block1.xdf),
[disponibilità dei blocchi](../../reports/data_report.md).

Il confronto `envrm`/`env` sulle forme d'onda riscalate ha confermato le
stesse finestre temporali per tutte le 1.942 epoche ridotte. Gli indici si
ricostruiscono cercando il candidato sui 33 campioni con distanza assoluta
aggregata e poi verificando tutti i campioni come nel controllo di fusione.
Per Sub2 questo stabilisce l'uguaglianza del riferimento tra le due versioni
nel MAT. [Variabili e finestre](protocollo-e-segnali.md#epoche-mat).

**Caricatore storico dei MAT distribuiti (19 novembre 2026).** Verificava
le ultime etichette fEMG contro le righe EEG del blocco corrispondente.
Ricavava gli offset dal confronto esatto tra EEG cue e `_mo`, con un
campione di margine oltre ±0,5 s a 256 Hz per Sub1. La ricerca estraeva
10 dei 63 canali dello scalpo senza ripetizione per soggetto. La verifica
confrontava tutti i campioni sovrapposti sui 64 canali. Il classificatore
usava questi offset per collocare gli inviluppi distribuiti nel tempo EEG
e ritagliare le coppie. [Registro delle verifiche](../log.md).

**Verifica dell'unicità sui MAT (19 novembre 2026).** Il caricatore con
seme 42 ha recuperato gli offset per tutte le 2.100 epoche EEG `_mo` di
Sub1 e Sub3–Sub9. Per ogni trial sono stati confrontati i 259 candidati sui
63 canali dello scalpo. Il candidato corretto coincideva su tutti i 63 e
gli altri su zero. Nei MAT verificati qualunque estrazione di 10 canali
dello scalpo individua quindi lo stesso offset. Nelle 1.822 coppie
conservate, gli offset sono quelli dei rispettivi trial originali.
[Registro della verifica](../log.md).

**Taglio temporale di Sub3.** I 150 cue di `block1.xdf` sono in ordine
cronologico e le loro etichette coincidono con le prime 150 del MAT EEG.
Il limite è il primo campione EEG sincronizzato più 900 s. Il caricatore
scarta l'intero trial quando l'epoca EEG inizia prima del limite
(cue −3 s). L'epoca fEMG inizia un secondo dopo, a cue −2 s.
I trial 1–83 risultano esclusi.
Il trial 83 ha cue a 897,046 s e fEMG interamente prima del limite. Il cue
84 è a 907,416 s e il trial è interamente dopo il limite.
[Nota di acquisizione](../../data/Sub3/Anleitung.md),
[Q03](../project/questioni-aperte.md#q03---esclusione-temporale-di-sub3).

### Epoche fEMG con pulizia IQR

Il caricatore usa `trial_blocks` e l'ordine dei marker
per ricostruire la riga EEG di ciascuna epoca fEMG prima dell'IQR.
La riga MATLAB è `150 × (blocco − 1) + numero del trial nel blocco`. Per
Sub4 il blocco 2 corrisponde così alle righe EEG 151–300. Il caricatore
verifica le etichette sulle righe ricostruite.

EEG e fEMG sono centrati sul cue. Il taglio di Sub3 usa le righe originali.
Con `--exclude-trials`, la fusione interseca i trial EEG che passano lo
screening e i trial fEMG che passano l'IQR. Con `--no-exclude-trials`,
abbina tutte le epoche disponibili dopo il taglio di Sub3. In entrambi i
casi si applica il CAR. La fusione ritaglia le coppie da −2 a +2 s dal cue
alle frequenze native.
[Caricatore](../../code/mat_data.py), [provenienza dei blocchi](../../code/EMG_preproc.m).

Le classificazioni solo EEG e solo fEMG usano gli stessi indici delle
coppie, nello stesso ordine. Nella scansione a `tmax` e con `--all-windows`,
il solo EEG usa tutti i campioni dell'epoca da −3 a +4 s. Il solo fEMG
usa l'intervallo comune da −2 a +2 s. In validazione annidata anche il
solo EEG usa l'intervallo comune.
[Classificazione delle singole modalità](validazione.md#classificazione-su-una-sola-modalità),
[validazione annidata](validazione.md#validazione-annidata-del-tmax).

### Maschere nei MAT distribuiti

**Ricalcolo della maschera fEMG sui MAT (18 novembre 2026).** La regola
`picco > mediana + 9 × IQR` è applicata in `gtec_pipeline_eeg.m` alle epoche
prima della normalizzazione e della sottrazione del minimo per trial. Sui
`MATclass_env` distribuiti il massimo misura quindi un picco rispetto al
minimo dell'epoca. Le scale possono anche differire tra blocchi. È stata
ricalcolata la regola sui massimi salvati, separatamente per fonema e
canale, scartando un trial se almeno un canale supera la soglia. Sono
state usate le etichette EEG verificate, con percentili 25 e 75 secondo
il metodo midpoint di MATLAB (`method="hazen"` in NumPy).

| Soggetto | Trial in `envrm` | Ricalcolo per blocco | Trial diversi | Ricalcolo per soggetto | Trial diversi |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sub5 | 245 | 244 | 1 | 233 | 58 |
| Sub6 | 245 | 245 | 0 | 240 | 41 |
| Sub8 | 293 | 289 | 4 | 289 | 10 |
| Sub9 | 265 | 264 | 7 | 281 | 28 |

«Trial diversi» conta le righe nella differenza simmetrica tra la maschera
ricalcolata e quella ricostruita con `recover_emg_rows`. Il ricalcolo può
definire una nuova selezione e conservarne gli indici. Per riusare esattamente
`envrm` distribuito, la corrispondenza delle forme d'onda ricostruisce le righe
effettivamente salvate. [Regola e salva-dati MATLAB](../../matlab%20code/gtec_pipeline_eeg.m),
[ricalcolo nel chiamante MATLAB](../../matlab%20code/combine_data2.m),
[percentili MathWorks](https://www.mathworks.com/help/matlab/ref/prctile.html).

## Controlli prima della fusione

Verificare unicità degli ID, corrispondenza tra epoche ed etichette, copertura
delle finestre e identità degli eventi. Controllare sincronizzazione LSL,
frequenze e origini delle epoche. Nel percorso Python EEG e fEMG partono
rispettivamente da −3 s e −2 s rispetto al cue.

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
- [MAT EEG di Sub4](../../data/Sub4/EEGextracted2.mat): confronto delle tre varianti `_mo` con le rispettive epoche allineate al cue, documentato nel [registro](../log.md).
- [Pipeline Python](../sources/progetto-python.md): formato `.npz` e associazione per riga del marker.
- [Caricatore MAT](../../code/mat_data.py): identificazione delle coppie, traslazioni EEG e origine comune.
