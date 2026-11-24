# Report sui dati EEG e fEMG

Data della ricognizione: **12 novembre 2026**.

## Risultati principali

La ricognizione ha censito **99 file per 11.376.461.366 byte**, pari a
**11,38 GB decimali / 10,60 GiB**, oggi distribuiti in `data/` e
`matlab code/`. L'inventario mostra i percorsi attuali e le misure del
12 novembre. Sono presenti 21 registrazioni XDF, 18 file MAT di epoche per
Sub1-Sub9 e codice MATLAB di riferimento. Sub0 è una misura di prova;
Sub10 ha solo le registrazioni XDF.

La scansione completa non ha rilevato NaN o infiniti nelle variabili numeriche
MAT, nei campioni numerici XDF o nei timestamp XDF. Tutti i 61 stream XDF hanno
conteggi di campioni coerenti con i rispettivi footer e l'importatore non ha
segnalato errori o warning. Questo controllo di leggibilità non risolve i
problemi di selezione e allineamento:

- Gli stream EMG di `Sub2/block2.xdf` e `Sub4/block1.xdf` esistono negli header
  ma contengono **zero campioni**.
- Sette MAT EMG hanno più etichette `markers` che epoche `MATclass_env`.
- In Sub4 anche le tre rappresentazioni EEG allineate al movimento hanno
  150 epoche, a fronte delle 300 etichette disponibili.
- Le selezioni di etichette per Sub2 e Sub4 nello script MATLAB principale
  contrastano con le sequenze effettive dei marker e con i blocchi senza EMG.
- Il codice MATLAB richiama file intermedi, partizioni e funzioni non inclusi;
  la baseline non è riproducibile integralmente nello stato attuale.

Sono disponibili **2.550 epoche EEG**, **2.250 epoche EMG prima della rimozione
degli outlier** e **1.942 epoche EMG nella variante con outlier rimossi**.
Questi totali descrivono rappresentazioni alternative degli stessi esperimenti:
non vanno sommati per ottenere il numero di osservazioni indipendenti.

## Ambito, fonti e metodo

La lettura ha coperto configurazione Python, README e istruzioni del progetto,
note dei soggetti, consegna d'esame di 21 pagine, manuale ERDS di tre pagine,
inventario del codice MATLAB/C e dei file di supporto, contenuto di tutti i MAT
e tutti i chunk di campioni dei 21 XDF. I binari MEX sono stati inventariati e
identificati tramite hash, senza eseguirli. Il codice MATLAB è stato esaminato
staticamente; non sono stati eseguiti classificatori o procedure ICA.

Le fonti locali sono:

1. [Consegna d'esame](../docs/Exam_B&B_2026.pdf): protocollo e preprocessing
   alle pp. 3-6, baseline alle pp. 6-11, percorsi d'esame alle pp. 12-14 e
   criteri di valutazione alle pp. 15-18.
2. [Note generali](../data/readme.md) e note di
   [Sub2](../data/Sub2/Anleitung.md),
   [Sub3](../data/Sub3/Anleitung.md) e
   [Sub4](../data/Sub4/Anleitung.md).
3. [Script principale MATLAB](../matlab%20code/combine_data2.m) e
   [pipeline di estrazione](../matlab%20code/gtec_pipeline_eeg.m).
4. [Coordinate dei canali](../matlab%20code/locs.ced) e
   [manuale ERDS](../matlab%20code/ERDS_maps/ERDS_maps/Manual/erds.pdf).
5. [Inventario misurato](data_inventory.json), generato con
   [audit_data.py](../scripts/audit_data.py).

L'audit usa Python 3.12.13, NumPy 2.5.4, SciPy 1.18.1 e pyxdf 1.18.0.
Per ogni file censito registra percorso, dimensione e SHA-256. I MAT sono
caricati con verifica dell'integrità dei blocchi compressi. Le statistiche XDF
sono calcolate su tutti i campioni prima di conservare soltanto gli estremi di
ogni chunk numerico: la riduzione in memoria non limita la scansione statistica.
I marker sono conservati integralmente. Per le durate viene applicata la
sincronizzazione degli orologi di pyxdf; il dejitter dei timestamp è disabilitato
per distinguere le caratteristiche originali dalla loro regolarizzazione.

Non sono stati applicati filtri o correzioni ai sorgenti. Dimensioni e date di
modifica di tutti i 99 file sono risultate invariate durante la scansione.
Gli hash identificano questo snapshot; non sono confrontati con un manifesto
ufficiale del dataset.

## Protocollo e significato delle etichette

La consegna descrive uno studio su dieci partecipanti, con cinque fonemi e
60 ripetizioni per fonema, per un totale nominale di 300 trial per partecipante.
Il paradigma registra cue visivi tramite LSL insieme a EEG e fEMG. Il codice
associa i codici numerici ai fonemi nel seguente ordine:

| Codice | Fonema | Esempio |
| --- | --- | --- |
| 1 | /sh/ | ship |
| 2 | /ee/ | tree |
| 3 | /oo/ | book |
| 4 | /p/ | pizza |
| 5 | /ar/ | car |

Tutti i marker osservati appartengono a queste cinque classi. Le registrazioni
denominate `block1.xdf` o `block2.xdf` contengono 150 marker ciascuna, 30 per
classe. L'ordine delle classi nel testo della consegna non va usato per dedurre
il codice: la mappa sopra deriva dal vettore `phonemes` negli script.

L'abstract cita parlato sonoro e silenzioso, ma non è presente una tabella che
assegni esplicitamente una condizione a ogni trial. Soltanto
`Sub1/rec2silent.xdf` identifica il silenzio nel nome: contiene 30 trial,
sei per fonema. La condizione non è codificata nei marker, che restano 1-5.
Non si può quindi trattare automaticamente l'archivio come un dataset completo
e bilanciato per entrambe le condizioni.

## Inventario dei formati

| Contenuto | File | Dimensione complessiva | Uso |
| --- | ---: | ---: | --- |
| Registrazioni XDF | 21 | 6.113.981.514 byte | Segnali e marker con timestamp |
| MAT di epoche EEG/EMG | 18 | 5.261.997.071 byte | Rappresentazioni già estratte |
| MAT colormap | 1 | 3.797 byte | `erdcolormap`, matrice RGB 250 × 3 |
| Codice MATLAB `.m` | 41 | 363.035 byte | Elaborazione, classificazione e toolbox |
| Altri supporti | 18 | 115.949 byte | Note, coordinate, manuale, sorgente C e MEX |
| **Totale** | **99** | **11.376.461.366 byte** | |

Gli altri supporti includono sei Markdown, due `.DS_Store`, due file di
coordinate (`.ced`, `.xyz`), il manuale PDF con sorgente TeX, un sorgente C,
quattro binari MEX per piattaforme diverse e un README testuale.
Il README di Sub0 è vuoto. Il conteggio copre i file censiti in `data/` e
`matlab code/`. La consegna è in `docs/`.

## Disponibilità per soggetto

I conteggi delle epoche si riferiscono alle variabili principali cue-aligned.
Il simbolo `-` indica un formato non presente nella cartella.

| Soggetto | XDF presenti | Epoche EEG | Epoche EMG `env` | Epoche EMG `envrm` | Osservazioni |
| --- | --- | ---: | ---: | ---: | --- |
| Sub0 | `rec1`, `rec2_1h` | - | - | - | Prova EMG; nessuno stream EEG a 64 canali |
| Sub1 | `block1`, `rec2silent` | 150 | 150 | 138 | EMG a 512 Hz; il MAT non include i 30 trial silent |
| Sub2 | `block2` | 300 | 150 | 135 | `block1.xdf` assente; EMG di block2 vuoto |
| Sub3 | `block1`, `block2` | 300 | 300 | 268 | Nota: escludere i primi 15 min di block1 |
| Sub4 | `block1`, `block2` | 300 | 150 | 128 | EMG di block1 vuoto; EEG `_mo` limitato a 150 trial |
| Sub5 | `block1`, `block2` | 300 | 300 | 245 | Vettore EMG `markers` sovradimensionato |
| Sub6 | `block1`, `block2` | 300 | 300 | 245 | Vettore EMG `markers` sovradimensionato |
| Sub7 | `block1`, `block2` | 300 | 300 | 225 | Vettore EMG `markers` sovradimensionato |
| Sub8 | `block1`, `block2` | 300 | 300 | 293 | Vettore EMG `markers` sovradimensionato |
| Sub9 | `block1`, `block2` | 300 | 300 | 265 | Vettore EMG `markers` sovradimensionato |
| Sub10 | `block1`, `block2` | - | - | - | Entrambe le modalità nei raw; nessun MAT estratto |
| **Totale nei MAT** | | **2.550** | **2.250** | **1.942** | Sub1-Sub9 |

Le epoche EEG hanno 30 osservazioni per classe per Sub1 e 60 per classe per
Sub2-Sub9: **510 per classe complessivamente**, prima di ulteriori esclusioni.
I 2.970 marker nei raw includono 240 trial di prova di Sub0, 30 silent di Sub1
e 2.700 nei file `block*`. Non sono tutti rappresentati nei MAT; viceversa,
per Sub2 i MAT includono dati del primo blocco il cui XDF non è disponibile.

## Struttura delle registrazioni XDF

Gli header distinguono tre stream:

| Nome | Interpretazione | Canali | Frequenza nominale | Unità dichiarata |
| --- | --- | ---: | --- | --- |
| `EEGstreamANTNeuro 000013` | EEG ANT Neuro | 64 | 512 Hz | `microvolts` |
| `UB-2009.07.07` | fEMG g.Tec | 8 | 2.400 Hz; 512 Hz per Sub1 | `uV` |
| `Stringstream` | Cue / classi | 1 | 0 Hz, eventi irregolari | Stringhe 1-5 |

**Lo stream fEMG è dichiarato di tipo `EEG` anche nei suoi metadati.**
Selezionare i dati soltanto con `type == EEG` mescolerebbe le modalità.
Occorre usare nome dello stream, numero dei canali e metadati del dispositivo.
Anche l'ordine degli stream nel file cambia tra registrazioni.

Sono presenti 61 stream: 40 numerici e 21 di marker. Due stream numerici sono
vuoti; i restanti 38 sono stati analizzati integralmente. Le durate nella tabella
sono l'intervallo massimo tra primo e ultimo campione sincronizzato degli stream
del file, espresso in minuti, e non la somma delle durate dei trial.

| Soggetto | File XDF | Campioni EEG per canale | Campioni EMG per canale | Hz EMG | Marker | Durata min |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Sub0 | `rec1.xdf` | - | 3.206.976 | 2.400 | 150 | 22,27 |
| Sub0 | `rec2_1h.xdf` | - | 1.934.240 | 2.400 | 90 | 13,43 |
| Sub1 | `block1.xdf` | 823.522 | 823.680 | 512 | 150 | 26,81 |
| Sub1 | `rec2silent.xdf` | 181.213 | 181.248 | 512 | 30 | 5,90 |
| Sub2 | `block2.xdf` | 829.463 | 0 | 2.400 | 150 | 27,00 |
| Sub3 | `block1.xdf` | 831.995 | 3.899.592 | 2.400 | 150 | 27,08 |
| Sub3 | `block2.xdf` | 831.528 | 3.898.208 | 2.400 | 150 | 27,07 |
| Sub4 | `block1.xdf` | 843.994 | 0 | 2.400 | 150 | 27,47 |
| Sub4 | `block2.xdf` | 825.869 | 3.870.840 | 2.400 | 150 | 26,88 |
| Sub5 | `block1.xdf` | 821.840 | 3.852.632 | 2.400 | 150 | 26,75 |
| Sub5 | `block2.xdf` | 834.716 | 3.912.424 | 2.400 | 150 | 27,17 |
| Sub6 | `block1.xdf` | 823.750 | 3.861.560 | 2.400 | 150 | 26,82 |
| Sub6 | `block2.xdf` | 834.169 | 3.910.288 | 2.400 | 150 | 27,15 |
| Sub7 | `block1.xdf` | 825.728 | 3.871.488 | 2.400 | 150 | 26,88 |
| Sub7 | `block2.xdf` | 825.254 | 3.869.232 | 2.400 | 150 | 26,87 |
| Sub8 | `block1.xdf` | 830.551 | 3.893.400 | 2.400 | 150 | 27,04 |
| Sub8 | `block2.xdf` | 831.239 | 3.896.560 | 2.400 | 150 | 27,06 |
| Sub9 | `block1.xdf` | 833.857 | 3.908.136 | 2.400 | 150 | 27,14 |
| Sub9 | `block2.xdf` | 821.823 | 3.852.432 | 2.400 | 150 | 26,75 |
| Sub10 | `block1.xdf` | 827.332 | 3.878.104 | 2.400 | 150 | 26,93 |
| Sub10 | `block2.xdf` | 829.392 | 3.887.848 | 2.400 | 150 | 27,00 |

`rec2_1h.xdf` dura circa 13,43 minuti: il suffisso non è una misura affidabile
della durata. Le etichette numeriche dei canali g.Tec sono `1, 3, 5, 7, 9, 11,
13, 15`; l'associazione agli otto muscoli è fornita dal codice MATLAB:
Levator labii superioris, Orbicularis oris superior, Zygomaticus major,
Buccinator/Risorius, Masseter, Depressor anguli oris, Orbicularis oris inferior
e Mentalis. Questa associazione dipende dall'ordine dei canali e non è scritta
come nome muscolare negli header XDF.

Le unità in tabella sono quelle dichiarate, non una calibrazione indipendente.
I MAT non hanno campi dedicati a unità o frequenza; queste informazioni si
ricavano da documentazione, codice e lunghezza delle epoche. Eventuali conversioni
di scala devono essere rese esplicite prima di confrontare raw e dati estratti.

## Struttura delle epoche MATLAB

I MAT sono in formato MATLAB 5.0, leggibile da SciPy. Le matrici dei segnali
sono `float64`; i vettori `markers` e `mark` sono `uint8`. L'ordine degli assi
delle matrici di segnali è **canali × campioni nel tempo × trial**.

| Variabile | Dimensione tipica | Interpretazione |
| --- | --- | --- |
| `MATclasseeg` | 64 × 1.793 × N | EEG cue-aligned, 256 Hz, da -3 a +4 s |
| `MATclasseeg_mo` | 64 × 1.793 × N | Variante allineata al movimento |
| `MATclassmrcp` | 64 × 113 × N | MRCP a 16 Hz, stessa finestra di 7 s |
| `MATclassmrcp_car` | 64 × 113 × N | MRCP con common average reference |
| `MATclassmrcp_mo` | 64 × 113 × N | MRCP allineato al movimento |
| `MATclassmrcp_mo_car` | 64 × 113 × N | MRCP allineato al movimento e CAR |
| `MATclass_env` | 8 × 9.601 × N | Envelope EMG normalizzato, 2.400 Hz, da -2 a +2 s |
| `MATclass_envrm` | 8 × 9.601 × N ridotto | Envelope EMG dopo rimozione outlier |
| `markers` | 1 × M | Etichette della variante non ridotta; M non sempre uguale a N |
| `mark` | 1 × N ridotto | Etichette associate a `MATclass_envrm` |

Le lunghezze includono entrambi gli estremi temporali: `7 × 256 + 1 = 1793`,
`7 × 16 + 1 = 113`, `4 × 2400 + 1 = 9601`. In Sub1 l'EMG è invece
8 × 2.049 × N, coerente con 512 Hz e quattro secondi.

Sub2 non contiene le variabili EEG `_mo`. Sub4 le contiene per soli 150 trial,
mentre le rappresentazioni cue-aligned e `markers` ne hanno 300. Non è corretto
assumere che tutte le variabili di uno stesso MAT abbiano identica disponibilità.

Nei MAT EMG sono salvati gli **envelope**, non le forme d'onda EMG originali.
Le ampiezze osservate sono non negative e inferiori a uno, coerentemente con la
normalizzazione del codice; non rappresentano più ampiezze fisiche in microvolt.
Per feature che richiedono la forma d'onda o il suo spettro, come zero crossing
o potenze in banda dell'EMG originale, occorre partire dagli XDF.

Nel codice la normalizzazione per canale usa massimi calcolati sull'insieme
dei trial prima degli split di cross-validation. Se il protocollo richiede che
anche questi parametri siano stimati soltanto sul training, occorre ricalcolarli
dal segnale precedente alla normalizzazione; i MAT forniti incorporano già
questa scelta di preprocessing.

## Etichette e allineamento tra modalità

### Vettori EMG sovradimensionati

| Soggetti | Epoche `MATclass_env` | Lunghezza `markers` | Esito |
| --- | ---: | ---: | --- |
| Sub1, Sub2 | 150 | 150 | Numerosità coerente |
| Sub3, Sub5, Sub6, Sub7, Sub8, Sub9 | 300 | 450 | 150 etichette in eccesso |
| Sub4 | 150 | 300 | 150 etichette in eccesso |

Per Sub3 e Sub5-Sub9 è verificata anche una struttura precisa:
`EMG.markers == EEG.markers[:150] + EEG.markers`. Il primo blocco di 150 classi
è quindi ripetuto prima della sequenza EEG completa. È un'anomalia misurata nel
vettore delle etichette; non prova che anche le epoche numeriche siano duplicate.

In tutti e nove i file EMG, `mark` ha invece la stessa numerosità di
`MATclass_envrm`. I suoi conteggi per classe sono:

| Soggetto | /sh/ | /ee/ | /oo/ | /p/ | /ar/ | Totale |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sub1 | 29 | 25 | 29 | 29 | 26 | 138 |
| Sub2 | 27 | 26 | 26 | 28 | 28 | 135 |
| Sub3 | 55 | 54 | 54 | 56 | 49 | 268 |
| Sub4 | 28 | 24 | 28 | 27 | 21 | 128 |
| Sub5 | 48 | 50 | 51 | 49 | 47 | 245 |
| Sub6 | 50 | 54 | 44 | 43 | 54 | 245 |
| Sub7 | 50 | 42 | 48 | 42 | 43 | 225 |
| Sub8 | 57 | 59 | 59 | 60 | 58 | 293 |
| Sub9 | 53 | 50 | 55 | 52 | 55 | 265 |
| **Totale** | **397** | **384** | **394** | **386** | **381** | **1.942** |

Il bilanciamento perfetto iniziale non è preservato dopo le esclusioni. I MAT
non includono una lista esplicita degli identificativi originali dei trial
rimossi. La sola classe non basta a ricostruire la corrispondenza: lo stesso
fonema compare molte volte.

### Contrasti con lo script MATLAB

Per **Sub2**, i 150 `EMG.markers` coincidono esattamente con i primi 150
`EEG.markers`. I marker del solo `block2.xdf` disponibile coincidono con gli
ultimi 150 EEG e quello stream EMG è vuoto. Lo script `combine_data2.m` assegna
però all'EMG `mark(151:end)`, ossia l'altra metà, le cui classi non coincidono.

Per **Sub4**, solo block2 contiene campioni EMG. Le 128 etichette ripulite
`mark` sono una sottosequenza dei marker del secondo blocco, non del primo.
Lo script assegna invece `mark(1:150)` all'EMG. Anche questa scelta va corretta
o giustificata attraverso una ricostruzione della provenienza delle epoche.

Per **Sub3**, la nota richiede di escludere i primi 15 minuti di block1.
Il codice aggregato elimina invece gli indici EMG MATLAB 151-225, mentre la
scansione trova 150 marker in ciascun blocco e 300 epoche in entrambe le modalità.
La relazione tra una finestra temporale nel raw e quegli indici non è documentata:
non è stato applicato un taglio automatico durante l'audit.

Prima della fusione serve una tabella con almeno `subject`, `block`, `trial_id`,
timestamp del cue, classe, condizione, indice EEG, indice EMG ed eventuale motivo
di esclusione. L'uguaglianza delle classi è un controllo necessario, ma non
dimostra da sola l'identità del trial o il corretto allineamento temporale.

## Qualità numerica e temporale

### Valori mancanti e dati nulli

Non sono stati osservati NaN o infiniti nelle variabili numeriche dei 19 MAT,
nei 1.482.134.144 valori numerici XDF o nei timestamp. Le matrici tridimensionali
MAT non contengono canali globalmente costanti o interi trial a zero.
Questi controlli non escludono artefatti, saturazioni locali o contaminazione
muscolare dell'EEG.

Il canale **32, GND**, è presente sia nei metadati EEG sia in `locs.ced`.
Non è nullo nei dati salvati e può dominare gli estremi globali: in Sub5
`MATclasseeg` arriva a circa 133.750 unità sul GND, mentre escludendolo gli
estremi sono circa -440 e +456. Il codice lo esclude dalla media CAR e dal
controllo di soglia. Non va usato come normale canale corticale o incluso
acriticamente nelle statistiche globali.

### Screening EEG della baseline

Applicando ai soli `MATclasseeg` la formula del codice, cioè CAR sui 63 canali
diversi da GND e rifiuto del trial se uno di essi supera ±100 unità memorizzate
(interpretate dal codice come µV), si ottengono:

| Soggetto | Trial iniziali | Segnalati | Restanti | Percentuale segnalata |
| --- | ---: | ---: | ---: | ---: |
| Sub1 | 150 | 7 | 143 | 4,67% |
| Sub2 | 300 | 8 | 292 | 2,67% |
| Sub3 | 300 | 43 | 257 | 14,33% |
| Sub4 | 300 | 8 | 292 | 2,67% |
| Sub5 | 300 | 8 | 292 | 2,67% |
| Sub6 | 300 | 12 | 288 | 4,00% |
| Sub7 | 300 | 31 | 269 | 10,33% |
| Sub8 | 300 | 84 | 216 | 28,00% |
| Sub9 | 300 | 12 | 288 | 4,00% |
| **Totale** | **2.550** | **213** | **2.337** | **8,35%** |

Questa è una simulazione del criterio sullo snapshot: gli originali non sono
stati ripuliti. Sub8 ha una perdita sensibilmente maggiore degli altri soggetti.
Non sono stati combinati questi rifiuti con quelli EMG: ciò richiede prima la
mappa condivisa dei trial.

### Screening EMG

Le varianti `envrm` contengono complessivamente 308 trial in meno rispetto a
`env`, pari al 13,69%. I dati sono già stati sottoposti a una procedura di
selezione e normalizzazione; non è disponibile l'elenco completo delle decisioni
che l'ha prodotta.

Come controllo descrittivo è stata calcolata la skewness corretta per bias su
ogni canale di `MATclass_envrm`, concatenando tempi e trial. Sotto la soglia 1
usata come screening nelle note risultano:

| Soggetto | Canale nell'array | Muscolo secondo il codice | Skewness |
| --- | ---: | --- | ---: |
| Sub4 | 3 | Zygomaticus major | 0,265 |
| Sub5 | 8 | Mentalis | 0,205 |
| Sub6 | 1 | Levator labii superioris | 0,167 |
| Sub6 | 3 | Zygomaticus major | 0,505 |
| Sub6 | 6 | Depressor anguli oris | 0,751 |

Sono segnali da approfondire, non una diagnosi di elettrodo guasto. Nel codice
aggregato la rimozione dei canali con skewness bassa è commentata: la descrizione
metodologica nella consegna non implica che sia stata applicata ai file presenti.

### Timestamp e copertura degli eventi

Nessun marker è fuori dall'intervallo del rispettivo stream numerico non vuoto
dopo la sincronizzazione degli orologi. Negli stream EMG vuoti, ovviamente, tutti
i 150 eventi del blocco sono privi della corrispondente registrazione EMG.

I timestamp originali dei segnali non sono strettamente crescenti: si osservano
910.748 differenze non positive negli stream EEG e 542.881 negli stream EMG.
Gli eventi di marker hanno invece timestamp strettamente crescenti. Questo
conteggio riguarda i timestamp locali prima del dejitter e non dimostra da solo
perdite di campioni.

L'audit segnala anche intervalli positivi superiori a `max(10 ms, 5/Fs)`:
tre nell'EEG e 642 nell'EMG, inclusa la prova Sub0. Il massimo intervallo
osservato è 13,42 ms nell'EEG e 64,39 ms nell'EMG. Sono indicatori descrittivi
di irregolarità temporale, non una stima automatica di dropout. Per un loader
analitico servono sincronizzazione LSL, regolarizzazione dei timestamp e
controllo delle finestre rispetto agli eventi; ordinare semplicemente i
timestamp cambierebbe l'ordine dei campioni.

## Codice fornito e riproducibilità

`matlab code/Anleitung.md` indica `combine_data2.m` come script principale.
Il materiale comprende:

| Componente | Funzione |
| --- | --- |
| `gtec_pipeline_eeg.m` | Caricamento XDF, elaborazione EMG, MRCP ed estrazione epoche |
| `combine_data2.m` | Aggregazione soggetti, screening, classificazione e grafici |
| `classifydata*.m` | Feature temporali EMG, campioni MRCP e bandpower EEG |
| `lda_train.m`, `lda_predict.m`, `QIS.m` | LDA con stima regolarizzata della covarianza |
| `statsOfMeasure.m`, `cohensKappa.m` | Accuracy e kappa |
| `load_xdf-1.11/` | Importatore MATLAB, sorgente C e quattro MEX |
| `ERDS_maps/ERDS_maps/` | Mappe tempo-frequenza, statistiche e funzioni di plotting |
| `pop_viewprops.m`, `pop_prop_extended.m`, `scrollplot.m` | Supporti di ispezione legati a EEGLAB |

Per riprodurre la baseline sono da risolvere almeno questi punti:

1. `combine_data2.m` itera su Sub1-Sub10, ma i MAT di Sub10 non sono presenti.
2. `gtec_pipeline_eeg.m` richiede `Sub*/DATAicaclean*.mat`, non inclusi. Inizia
   inoltre con `sub = 2; block = 1`, il cui XDF non è presente.
3. I file caricati `cvemg*.mat` e `cvmrcp*.mat` non sono inclusi; le istruzioni
   per generarli sono commentate. Non si possono recuperare gli split originali.
4. `combine_data2.m` chiama `classifydata2`, non presente. Ci sono inoltre
   discrepanze tra nome del file e funzione principale in alcuni classificatori
   e varianti del toolbox; richiedono verifica in MATLAB.
5. La pipeline usa `onset` mentre il blocco che lo calcola è commentato; i
   salvataggi delle epoche sono a loro volta commentati. Il flusso non è uno
   script completo eseguibile dall'inizio alla fine.
6. Le chiamate EEGLAB e i toolbox MATLAB per segnali, statistica e, dove
   usato `parfor`, elaborazione parallela non sono forniti dall'ambiente Python.
   Gli esempi ERDS basati su GDF richiamano anche reader e dati assenti.
7. Le bande non sono identiche tra tabella della consegna e codice: per esempio
   theta è 4-7 Hz nella tabella e 4-8 Hz nelle funzioni; alpha 8-12 contro
   8-13 Hz. La definizione operativa deve essere fissata e riportata.
8. Il codice include scelte manuali di tempi e grafici con valori inseriti
   direttamente, oltre a permutazioni casuali senza un seme esplicito. Questi
   grafici non sono risultati ricalcolati dall'audit.

La consegna riporta una massima accuracy multimodale di 81,87% e una tabella
in cui la fusione è valutata solo su Sub5, Sub6, Sub8 e Sub9. Sono risultati
di riferimento del documento, non performance ottenute in questa ricognizione
e non una media su tutti e dieci i soggetti.

## Indicazioni per le prossime analisi

La parte più immediatamente utilizzabile per uno studio EEG cue-aligned è
`MATclasseeg` con `markers` per Sub1-Sub9, applicando e tracciando le esclusioni.
Per uno studio EMG separato, `MATclass_envrm` e `mark` hanno numerosità coerenti
per tutti i nove soggetti, tenendo conto di normalizzazione e selezione già
effettuate. Le classi da sole non consentono però di unirli automaticamente
all'EEG.

Per la fusione, la priorità è ricostruire il registro dei trial e verificare
le corrispondenze fra raw, epoche, blocchi e maschere di esclusione, con attenzione
a Sub2, Sub3 e Sub4. Sub10 richiede l'estrazione dai raw per essere incluso.
Sub0 deve restare distinto dalla coorte principale; i trial silent richiedono
una codifica della condizione verificata.

Le nuove valutazioni dovrebbero seguire la consegna: cross-validation a cinque
fold documentata, weighted F1, accuracy, precision, recall, matrici di confusione,
media e deviazione standard per soggetto, numero effettivo di trial, finestra e
dimensionalità delle feature. Per confrontare EEG, EMG e fusione servono gli
stessi trial e gli stessi split. Feature selection, normalizzazione appresa e
tuning devono essere stimati sul training; la selezione del tempo di massima
accuracy va separata dalla valutazione finale per evitare ottimismo nella stima.

Non sono stati effettuati training, confronto di modelli, verifica indipendente
della calibrazione, analisi spettrale degli artefatti o validazione dell'ICA.
Non sono presenti metadati strutturati su demografia, condizioni per trial,
componenti ICA escluse o decisioni manuali di pulizia.

## Riproduzione

Dalla radice del progetto:

```powershell
uv sync --locked --group audit
uv run --group audit python scripts/audit_data.py
```

L'esecuzione riscrive `reports/data_inventory.json`, includendo versioni,
manifesto dei file, schemi MAT, conteggi per classe, controlli di numerosità,
screening EEG, statistiche XDF, metadati dei canali e confronti fra sequenze di
etichette. Il report Markdown è una lettura ragionata di quello snapshot e va
aggiornato quando cambiano i dati. In un ambiente con cache globale non
scrivibile, usare `uv --cache-dir .uv-cache` al posto di `uv`.
