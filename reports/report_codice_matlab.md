# Report sul codice MATLAB: cosa fa, come e perché

**Data:** 17 novembre 2026. **Ambito:** tutti i 41 file `.m` presenti in
`data/Recordings/Processing/`, comprese le sottocartelle: 9.338 righe e
363.035 byte. Il censimento con hash è nell'[inventario del codice](matlab_code_inventory.json).

Il documento è diviso nelle due parti richieste. La prima ricostruisce il
progetto e il ruolo di ogni file; la seconda entra nelle scelte dei singoli
script e delle singole funzioni. Nel linguaggio MATLAB, infatti, molti file
qui chiamati informalmente «script» sono funzioni con argomenti e risultati.

**Metodo di lettura.** Le istruzioni attive determinano il comportamento
descritto; le righe commentate documentano alternative o lavorazioni precedenti.
Quando il codice non spiega una motivazione, il «perché» è presentato come
interpretazione tecnica, senza attribuirlo con certezza agli autori. Le
criticità numeriche sono dedotte dalle formule e dagli indici presenti, non
da nuove misure sui segnali. Non sono stati eseguiti preprocessing, ICA,
classificatori o nuove stime delle prestazioni.

**Verifiche e limiti.** Sono stati letti i 41 sorgenti e confrontati i richiami
con i file distribuiti, le note originali e la wiki. Il tentativo di avviare
`checkcode -id` con MATLAB R2026a non ha raggiunto l'analizzatore: dopo avere
spostato le preferenze in una cartella locale scrivibile, l'avvio si è fermato
con l'errore MathWorks 5202. Quindi questo report non certifica la parsabilità
o l'esecuzione in MATLAB. I rilievi sul dataset già noti provengono
dall'[audit del 12 novembre](data_report.md), che non è stato rieseguito.

**Navigazione:** [Parte 1 — quadro generale](#parte-1--report-generale) ·
[Parte 2 — analisi dei 41 file](#parte-2--analisi-dettagliata-dei-singoli-file).
Gli identificativi M01–M41 collegano il censimento alle schede dettagliate.

## Parte 1 — Report generale

### 1.1 Obiettivo del materiale

Il codice studia la possibilità di distinguere cinque fonemi attraverso
l'attività elettrica dei muscoli facciali, fEMG, e l'EEG. Sono due descrizioni
diverse dello stesso evento: l'EMG rappresenta l'attivazione periferica dei
muscoli; l'EEG viene esaminato sia attraverso oscillazioni sia attraverso
variazioni lente legate al movimento, chiamate MRCP. Il codice consente
analisi separate e contiene una funzione per combinarne le feature.

L'ordine delle classi è fissato da `phonemes`: 1 = /sh/ («ship»), 2 = /ee/
(«tree»), 3 = /oo/ («book»), 4 = /p/ («pizza»), 5 = /ar/ («car»).
L'eventuale sesta voce «all trials» serve per grafici aggregati: non è una
sesta classe di classificazione. I nomi `ind_loud` non dimostrano che il
codice distingua produzioni sonore e silenziose: le etichette utilizzate
sono i numeri 1–5. Fonte: [combine_data2.m](../data/Recordings/Processing/combine_data2.m),
righe 14 e 284–293.

La domanda operativa dei classificatori è: **quanto il segnale contenuto in
una finestra permette di riconoscere il fonema del trial?** Le mappe ERDS e
le topografie rispondono invece a domande descrittive: dove e quando cambiano
potenza o ampiezza medie. Una mappa visivamente diversa non equivale, da sola,
a una prestazione predittiva verificata.

### 1.2 Organizzazione logica della pipeline

```mermaid
flowchart TD
    X[Registrazioni XDF: EEG, fEMG e marker] --> L[load_xdf]
    L --> G[gtec_pipeline_eeg: elaborazione ed epoche]
    I[EEG già ripulito: DATAicaclean, non incluso] --> G
    G -. salvataggi commentati .-> M[MAT EEGextracted ed EMGextracted]
    M --> C[combine_data2: soggetti, selezioni e controllo qualità]
    C --> E[Feature temporali EMG]
    C --> R[Campioni MRCP]
    C --> B[Bandpower EEG: richiamo attivo a classifydata2 assente]
    E --> D[LDA e QIS]
    R --> D
    B --> D
    F[classifydata_emg_eeg: fusione disponibile come funzione] --> D
    D --> S[Accuracy, kappa e confronto con permutazione]
    C --> V[Topografie e mappe ERDS]
    T[Toolbox ERDS] --> V
    U[Funzioni EEGLAB di ispezione] -. supporto visivo .-> I
```

Le frecce descrivono collegamenti logici. Non implicano che tutto il percorso
sia eseguibile: alcuni passaggi dipendono da elaborazioni esterne, altri sono
commentati, altri ancora richiamano file assenti. In particolare, la funzione
di fusione è inclusa ma non viene chiamata dallo script principale distribuito.

Esistono tre livelli di materiale. Il **nucleo sperimentale** importa,
prepara e classifica i segnali. Le **funzioni numeriche** implementano LDA,
regolarizzazione e metriche. I **toolbox di supporto** importano XDF, producono
mappe ERDS o aprono interfacce EEGLAB. Gli esempi GDF su movimenti di mani e
piedi appartengono al toolbox: non descrivono l'esperimento sui fonemi.

### 1.3 Segnali, frequenze, finestre e unità

| Rappresentazione | Frequenza usata dal codice | Epoca rispetto al cue | Significato |
| --- | --- | --- | --- |
| fEMG filtrato e relativo envelope | 2.400 Hz; 512 Hz per Sub1 | −2…+2 s, estremi inclusi | Forma d'onda muscolare o andamento RMS; i MAT usati dall'aggregatore contengono l'envelope normalizzato. |
| EEG importato dagli XDF | Assunto a 512 Hz nei calcoli degli indici | Registrazione continua | Il dato raw viene letto, ma il ramo EEG operativo carica un intermedio ICA esterno. |
| EEG da intermedio ICA | Assunto a 256 Hz | −3…+4 s, 1.793 campioni | Segnale per bandpower, topografie e mappe. |
| MRCP | 16 Hz dopo passa-basso a 5 Hz | −3…+4 s, 113 campioni | Andamenti lenti; nell'aggregatore viene selezionata una porzione di 64 campioni. |

Le matrici di epoche hanno assi **canali × campioni × trial**. I classificatori
le trasformano in **trial × feature**, perché ogni trial è un'osservazione.
Nel toolbox ERDS il segnale continuo è invece **campioni × canali**: le
trasposizioni non sono accessorie, stabiliscono lungo quale asse si filtra.
Fonti: [gtec_pipeline_eeg.m](../data/Recordings/Processing/gtec_pipeline_eeg.m),
righe 28–33, 100–151; [classifydata.m](../data/Recordings/Processing/classifydata.m),
righe 91–100; [calcErdsMap.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMap.m),
documentazione degli ingressi.

Le unità dei raw sono dichiarate nei metadati e interpretate dalla pipeline
come microvolt; il codice MATLAB non contiene una verifica indipendente della
calibrazione. Dopo divisione per un massimo, l'envelope EMG è adimensionale.
Moltiplicarlo per 1.000 in `combine_data2` cambia la scala numerica e non
ripristina un'ampiezza in microvolt. Le potenze EEG hanno unità quadrate
dell'ampiezza; i rapporti di potenza e gli ERDS relativi sono adimensionali.

### 1.4 Perché vengono fatte queste trasformazioni

Il filtraggio EMG isola l'attività più rapida e attenua componenti lente; i
notch riducono disturbi a multipli di 50 Hz. L'envelope RMS di 100 ms riassume
l'intensità dell'attivazione e rende più leggibili contrazioni che, nella
forma d'onda oscillante, cambiano rapidamente segno. Media, massimo,
differenza fra estremi e varianza condensano poi ciascuna finestra in poche
misure interpretabili.

Il ramo MRCP conserva invece gli andamenti lenti dell'EEG: un passa-basso a
5 Hz precede il ricampionamento a 16 Hz. Ridurre la frequenza limita la
dimensione dei vettori di campioni senza pretendere di conservare oscillazioni
più rapide. Il ramo bandpower riassume quanto segnale cade in cinque bande:
0,5–4, 4–8, 8–13, 13–30 e 30–70 Hz. Il logaritmo comprime differenze di scala
fra potenze; non è una normalizzazione alla potenza totale.

La LDA cerca separazioni lineari fra le classi. La regolarizzazione QIS cerca
di rendere più stabile la matrice usata dal classificatore quando le feature
sono numerose, correlate o poco supportate dai trial. Questa motivazione è
particolarmente pertinente alle finestre MRCP e alla fusione, ma la chiamata
concreta a QIS ha un problema di centratura discusso in M07–M08.

Le spiegazioni precedenti sono interpretazioni tecniche coerenti con le
operazioni; non dimostrano che le soglie o le finestre scelte siano ottimali.
Per attribuire superiorità a una scelta servirebbe un confronto sperimentale.

### 1.5 Censimento: ruolo generale e ragione di ogni file

Tutti i percorsi seguenti sono sotto `data/Recordings/Processing/`. La colonna
«perché» indica il contributo logico del file, non la prova che sia stato
effettivamente usato per generare ogni MAT o figura disponibile.

| File e scheda | Ruolo generale | Perché serve |
| --- | --- | --- |
| [gtec_pipeline_eeg.m — M01](#m01) | Prepara segnali ed estrae epoche da un blocco. | Trasformare registrazioni continue in osservazioni riferite agli eventi. |
| [combine_data2.m — M02](#m02) | Riunisce soggetti, applica selezioni, classifica e disegna figure. | Condurre analisi comparabili sulle rappresentazioni già estratte. |
| [classifydata.m — M03](#m03) | Classifica vettori di campioni con finestra scorrevole. | Valutare informazione temporale, soprattutto MRCP, senza riassumerla in bandpower. |
| [classifydata_emg.m — M04](#m04) | Estrae quattro feature per canale EMG e applica LDA. | Ridurre la dimensionalità conservando proprietà dell'envelope. |
| [classifydata_bp2.m — M05](#m05) | Classifica le log-potenze EEG a un istante fissato. | Confrontare classi tramite contenuto spettrale compatto. |
| [classifydata_emg_eeg.m — M06](#m06) | Concatena feature EMG e EEG. | Verificare se informazioni periferiche e cerebrali siano complementari. |
| [lda_train.m — M07](#m07) | Stima i discriminanti lineari. | Apprendere un modello multiclass semplice e regolarizzabile. |
| [QIS.m — M08](#m08) | Regolarizza lo spettro della matrice di secondo momento/covarianza ricevuta. | Stabilizzarne l'uso quando il rapporto feature/osservazioni è elevato. |
| [lda_predict.m — M09](#m09) | Applica il modello ai trial di test. | Separare stima dei parametri e predizione. |
| [statsOfMeasure.m — M10](#m10) | Ricava accuracy e kappa dalla confusione. | Riassumere gli errori del classificatore. |
| [cohensKappa.m — M11](#m11) | Calcola l'accordo corretto per i marginali. | Affiancare all'accuracy una misura con riferimento all'accordo atteso. |
| [remove50.m — M12](#m12) | Applica notch successivi ai multipli di 50 Hz. | Attenuare interferenza di rete e armoniche. |
| [load_xdf-1.11/load_xdf.m — M13](#m13) | Importa stream, metadati e timestamp XDF. | Rendere leggibili e temporalmente confrontabili sorgenti multistream. |

I file M14–M37 sono relativi all'analisi ERDS; M15–M37 si trovano nella
sottocartella `ERDS_maps/ERDS_maps/`.

| File e scheda | Ruolo generale | Perché serve |
| --- | --- | --- |
| [ERDS.m — M14](#m14) | Frammento di costruzione e visualizzazione delle mappe. | Adattare epoche già disponibili all'interfaccia del toolbox. |
| [calcErdsMap.m — M15](#m15) | Configura e smista il calcolo ERDS. | Usare un'interfaccia comune per metodi diversi e conservare i parametri. |
| [calcErdsMapBP.m — M16](#m16) | Stima mappe mediante filtri, quadrato e smoothing. | Seguire nel tempo la potenza in bande strette. |
| [calcErdsMapBPcustom.m — M17](#m17) | Aggiunge periodi di riferimento separati. | Normalizzare rispetto a eventi di baseline diversi dai trial di attività. |
| [calcErdsMapFFT.m — M18](#m18) | Stima la potenza con finestre FFT. | Offrire un'alternativa al banco di filtri. |
| [getErds.m — M19](#m19) | Calcola ERDS in una sola banda. | Ottenere una curva temporale con meno configurazione. |
| [bootts.m — M20](#m20) | Costruisce intervalli bootstrap nel tempo. | Stimare l'incertezza fra trial senza assumere direttamente normalità dei valori. |
| [calcAveVar.m — M21](#m21) | Calcola media e deviazione standard fra trial. | Descrivere risposta media e variabilità temporale. |
| [calcCombiMap.m — M22](#m22) | Unisce ERDS e statistiche temporali. | Affiancare attività oscillatoria e risposta media nello stesso risultato. |
| [plotErdsMap.m — M23](#m23) | Disegna mappe e maschere basate sugli intervalli. | Rendere leggibili cambiamenti di potenza e relativo riferimento. |
| [plotErdsMap2.m — M24](#m24) | Variante del disegno con montage e colormap. | Conservare un diverso impaginato grafico. |
| [plotErdsDiff.m — M25](#m25) | Confronta due strutture ERDS. | Localizzare differenze fra condizioni compatibili. |
| [plotAveVar.m — M26](#m26) | Disegna media e varianza temporali. | Mostrare quanto la risposta sia ripetibile fra trial. |
| [plotCombiMap.m — M27](#m27) | Affianca mappa, media e varianza. | Integrare tre prospettive dello stesso canale. |
| [band_selection.m — M28](#m28) | Propone bande da regioni di differenza. | Ridurre una mappa a intervalli di frequenza candidati. |
| [band_merge.m — M29](#m29) | Unisce bande vicine o sovrapposte. | Evitare candidati ridondanti o troppo stretti. |
| [showErdsBands.m — M30](#m30) | Sovrappone rettangoli alle mappe. | Identificare visivamente bande già selezionate. |
| [getMontage.m — M31](#m31) | Definisce layout e filtro laplaciano spaziale. | Organizzare canali e costruire derivazioni rispetto ai vicini. |
| [trigg.m — M32](#m32) | Segmenta il continuo in trial. | Centralizzare l'estrazione e il trattamento dei bordi mancanti. |
| [sort_events.m — M33](#m33) | Ordina eventi GDF e ricostruisce durate. | Uniformare rappresentazioni diverse degli eventi. |
| [select_artifacts.m — M34](#m34) | Traduce annotazioni GDF in maschere di artefatti. | Propagare esclusioni per trial e canale. |
| [prepareData.m — M35](#m35) | Mostra chiamate esemplificative al toolbox. | Offrire un modello da adattare ad altri dati. |
| [scriptERDS.m — M36](#m36) | Esempio GDF per mano/piede, con separazione training/test. | Illustrare analisi ERDS per condizioni motorie. |
| [scriptERDS_new.m — M37](#m37) | Variante dell'esempio con tre classi motorie. | Estendere l'esplorazione a mano destra, sinistra e piede. |

| File e scheda | Ruolo generale | Perché serve |
| --- | --- | --- |
| [pop_viewprops.m — M38](#m38) | Panoramica interattiva di canali/componenti EEGLAB. | Scegliere quali segnali ispezionare. |
| [pop_prop_extended.m — M39](#m39) | Pannello di proprietà di un canale/componente. | Supportare il giudizio su qualità e possibili artefatti. |
| [scrollplot.m — M40](#m40) | Visualizzatore temporale con scorrimento ed eventi. | Ispezionare tratti lunghi senza comprimere l'intero segnale. |
| [subtightplot.m — M41](#m41) | Gestisce spazi e margini fra sottografici. | Disporre molte mappe nella stessa figura. |

### 1.6 Come vengono valutati i classificatori

Le funzioni ricevono una partizione `cvpartition`, ricostruiscono per ciascun
trial il fold di test e addestrano una LDA sui trial rimanenti. Non dividono
i campioni di una stessa epoca fra training e test. Nelle versioni scorrevoli
ripetono l'operazione per ogni posizione della finestra: la curva risultante
descrive modelli addestrati separatamente nei vari istanti, non un singolo
modello che funziona in continuo.

Le partizioni a cinque fold sono previste nelle chiamate commentate dello
script principale; le chiamate attive caricano partizioni salvate, che non
sono distribuite. Non è quindi verificabile il loro contenuto effettivo.
La chiamata commentata `cvpartition(length(labels),'KFold',5)` usa il numero
di osservazioni e non esplicita una stratificazione per classe.

La «chance accuracy» è ottenuta permutando le righe delle feature di test e
lasciando ferme le etichette, poi riapplicando lo stesso modello. Distrugge
l'associazione trial-etichetta, ma una sola permutazione per finestra/fold non
costituisce un test di significatività o una distribuzione nulla affidabile.
Con cinque classi bilanciate il riferimento teorico uniforme è 20%; il valore
ottenuto da questa procedura può differire per marginali e casualità.

Si calcolano accuracy e kappa; **weighted F1, precision e recall non sono
implementati** in queste funzioni. Molte matrici di confusione restituite
restano vuote o a zero perché l'accumulo è commentato. Nessun seme `rng`
viene impostato per permutazioni, t-SNE o bootstrap. Fonti: M03–M06 e M20.

### 1.7 Cosa impedisce una riproduzione immediata

| Aspetto | Evidenza locale | Conseguenza |
| --- | --- | --- |
| Origine dell'EEG elaborato | `DATAicaclean*.mat` assenti; nello script non è implementata la loro generazione. | La presenza di helper EEGLAB non ricostruisce la pulizia ICA. |
| Configurazione iniziale | `gtec_pipeline_eeg` parte da Sub2/block1, il cui XDF manca. | L'avvio predefinito non trova il primo ingresso. |
| Allineamento al movimento | `onset` è usato, ma il suo calcolo è commentato. | Non si completano neppure le estrazioni EEG attive. |
| Persistenza | I blocchi `save` della pipeline sono commentati. | Eseguire il file non rigenera automaticamente i MAT distribuiti. |
| Coorte | L'aggregatore richiede MAT per Sub1–Sub10; Sub10 non li ha. | La lettura si interrompe prima di completare il ciclo. |
| Partizioni e funzioni | Mancano `cvemg*.mat`, `cvmrcp*.mat` e `classifydata2`. | La baseline non è richiamabile integralmente come scritta. |
| Pairing | Tagli specifici per Sub2–Sub4 e rifiuti EEG/EMG separati. | Stesso indice e stessa classe non garantiscono lo stesso trial nella fusione. |
| Stima delle prestazioni | Normalizzazione e rifiuti precedono i fold; si cerca il massimo sulla curva di CV. | Occorre distinguere esplorazione e stima finale della generalizzazione. |
| Convenzioni | Nomi di funzione non coerenti con alcuni nomi file; indici e parametri spesso manuali. | Serve verificare risoluzione delle funzioni, tempi e dimensioni in MATLAB. |

Il materiale è leggibile come documentazione di un processo di ricerca e come
base da adattare. Non contiene, nello stato distribuito, un unico comando
capace di rifare l'intero esperimento. Le schede successive spiegano anche
difetti locali che non vanno scambiati per scelte metodologiche motivate.

## Parte 2 — Analisi dettagliata dei singoli file

Le righe citate si riferiscono allo snapshot censito il 17 novembre 2026.
«Limite» indica una conseguenza della lettura statica; quando è necessario
un test MATLAB viene detto esplicitamente. Le proposte di revisione spiegano
cosa andrebbe verificato: i sorgenti originali non sono stati corretti.

<a id="m01"></a>

### M01. gtec_pipeline_eeg.m — estrazione e preprocessing di un blocco

**Sorgente:** [gtec_pipeline_eeg.m](../data/Recordings/Processing/gtec_pipeline_eeg.m).
È uno script, con effetti sul workspace e sulle figure. L'ingresso è un file
`SubN/blockB.xdf` più un intermedio `DATAicacleanB.mat`; l'uscita operativa è
un insieme di matrici di epoche in memoria. I salvataggi sono predisposti ma
commentati, righe 237–289.

**Caricamento e sincronizzazione, righe 4–51 e 99–115.** Soggetto e blocco
sono fissati a 2 e 1. Gli stream vengono identificati per nome, scelta
preferibile a un indice fisso perché l'ordine nel contenitore può cambiare.
Ogni marker è associato al timestamp EMG più vicino. Per EEG e MRCP si trova
prima l'indice nel raw EEG e lo si moltiplica per 256/512 o 16/512.
L'intento è riportare lo stesso evento su griglie con frequenze diverse.
L'implementazione assume però raw EEG a 512 Hz, intermedio ICA a 256 Hz e
assenza di campioni eliminati o sfasamenti nell'intermedio. Non controlla
errore temporale massimo, stream mancanti, cue troppo vicini ai bordi o
coerenza fra durata raw e durata del dato ripulito. `resample(eegtime,...)`
non sostituisce una verifica della griglia temporale e non è poi usato per
estrarre le epoche.

**fEMG, righe 56–64 e 116–122.** Per i soggetti ordinari progetta
`butter(4,[20 400]/(Fs/2),'bandpass')`; per Sub1 usa un passa-alto a 20 Hz.
La differenza è necessaria perché a 512 Hz Nyquist è 256 Hz e non si può
impostare un limite superiore digitale a 400 Hz. Applica `filtfilt`, poi
`remove50`, sottrae la media continua di ciascun canale e costruisce
l'envelope RMS con `floor(0.1*Fs)` campioni. Il RMS conserva un indicatore
dell'intensità muscolare senza il rapido cambio di segno della forma d'onda.
`no_breaks` costruisce intervalli legati a gruppi di 30 cue, ma la
normalizzazione che li avrebbe usati è commentata.

L'ordine va descritto con precisione: il parametro 4 di `butter` produce un
passa-banda di ordine 8; `filtfilt` applica il filtro avanti e indietro,
annulla la distorsione di fase e ne quadratica il modulo della risposta.
Sono quindi operazioni offline che utilizzano anche campioni futuri, non un
preprocessing causale pronto per uso in tempo reale. Fonti di semantica:
[MathWorks, butter](https://www.mathworks.com/help/signal/ref/butter.html) e
[MathWorks, filtfilt](https://www.mathworks.com/help/signal/ref/filtfilt.html).

**EEG e MRCP, righe 67–105.** L'EEG operativo non è `eegnf`, letto dagli
XDF, ma `eeg.data` caricato dall'intermedio ICA. Il file non esegue qui il
passa-banda EEG, il notch EEG o l'ICA. Calcola un riferimento medio comune,
CAR, escludendo il canale 32 dalla media, e applica un passa-basso Butterworth
con parametro 4 e taglio a 5 Hz sia all'EEG originale sia al CAR. Ricampiona
entrambe le versioni a 16 Hz. L'intento del CAR è attenuare componenti comuni
ai canali; il passa-basso e il ricampionamento isolano e comprimono gli
andamenti lenti. Il codice conserva così MRCP con e senza CAR.

**Epoche, righe 124–153.** Estrae fEMG e relativo envelope fra −2 e +2 s,
EEG e MRCP fra −3 e +4 s. Gli estremi inclusi spiegano i conteggi
`4*Fs+1` e `7*Fs+1`. La preallocazione EMG assume 150 trial e otto canali.
Le varianti `_mo` vorrebbero correggere l'allineamento con l'inizio del
movimento. Tuttavia `onset` è indefinito dopo `clear all`: il blocco che lo
calcola è commentato, mentre le righe 144–150 che lo usano sono attive.
Anche riattivando quel blocco, l'espressione commentata `0.2*peak_i` usa
l'indice del picco dove una soglia al 20% dell'ampiezza farebbe pensare a
`0.2*peak`: l'intenzione richiede conferma, non una riattivazione meccanica.

**Outlier e scala, righe 155–217.** Per ogni fonema e muscolo calcola i
picchi per trial; scarta un trial se almeno un canale supera
`mediana(picchi) + 9*IQR(picchi)`. La regola è unilaterale e relativamente
tollerante; non è il boxplot standard a 1,5 IQR. `p95` contiene l'IQR, non
il 95° percentile. La soglia per classe cerca di non confondere differenze
fisiologiche fra fonemi con anomalie, ma usa le etichette di tutto l'insieme
prima della CV. Conserva versioni complete e ripulite, con `markers` e
`mark` distinti.

Normalizza ogni canale con il massimo su tempi e trial di tutto l'array;
le versioni ripulite hanno un denominatore proprio. Sottrae poi il minimo
nel tempo **di ogni epoca**, con `min(...,[],2)`: questa operazione sposta
il livello di base del singolo trial. Nessun controllo evita la divisione
per zero. I parametri globali coinvolgono potenziali trial di test; il
livello minimo del trial usa anche campioni esterni a un'eventuale finestra
precoce. Queste scelte limitano interpretazioni di generalizzazione e
latenza. Sono distinti i due problemi: conoscere la scala dell'intero
insieme e usare il futuro della stessa epoca.

**Figure e stato finale, righe 319–622.** Sono presenti esempi, in gran
parte commentati, di envelope medi, bande, curve di accuracy e mappe ERDS.
È attiva una topografia MRCP media per fonema; i limiti temporali del grafico
non coincidono automaticamente con quelli dell'epoca. Il file conserva
tracce di un lavoro interattivo: variabili nel workspace, parametri manuali
e blocchi da attivare selettivamente. Non è attualmente un estrattore batch.

La funzione locale `CalcSpectrum`, righe 608–622, offre un controllo
spettrale tramite Welch (`pwelch`): imposta una finestra di circa 12 s
e un overlap di circa 4 s, arrotondati con `nextprime`, e una FFT
di `12*Fs` punti. Le chiamate di esempio sono commentate, quindi non
fa parte del preprocessing attivo. Il grafico mostra la radice della
PSD su asse verticale logaritmico; se il segnale è in µV, la radice
ha unità µV/√Hz, mentre l'etichetta nel file indica µV/Hz. Disponibilità
di `nextprime` e coerenza fra lunghezza della finestra e FFT devono
essere verificate prima di usare questo helper diagnostico.

<a id="m02"></a>

### M02. combine_data2.m — aggregazione, analisi per soggetto e figure

**Sorgente:** [combine_data2.m](../data/Recordings/Processing/combine_data2.m).
Le [note Processing](../data/Recordings/Processing/Anleitung.md) lo indicano
come file principale. Usa epoche MAT già preparate, non registra nuovi dati.
Produce strutture in memoria, messaggi di accuracy e figure; non c'è un
salvataggio strutturato generale dei risultati attivi.

**Ingresso e selezioni, righe 3–68.** Fissa 2.400 Hz EMG, 256 Hz EEG e
16 Hz MRCP. Carica nomi MAT diversi per Sub1, Sub2 e gli altri soggetti.
Usa i marker EEG anche per attribuire le classi EMG, poi applica correzioni
specifiche: Sub4 conserva le prime 150 epoche e i primi 150 marker; Sub3
elimina 151–225; Sub2 usa i marker EEG da 151 in poi. Questi tagli intendono
gestire acquisizioni incomplete, ma non contengono una tabella di provenienza
che li giustifichi. Le note originali e l'audit segnalano contrasti, in
particolare per Sub2 e Sub4: non possono essere adottati come pairing certo.

Il MRCP viene tagliato con `17:80`, ossia 64 campioni. Se l'epoca originale
parte da −3 s, la porzione va da −2 a +1,9375 s: l'estremo +2 s non è
incluso. `CARMRCP` viene aggregato separatamente ma non è la rappresentazione
usata dalla classificazione MRCP attiva. Il ciclo richiede anche i MAT di
Sub10, assenti, e quindi non completa il caricamento nella distribuzione.

**Qualità, righe 70–137.** Skewness e kurtosis sono calcolate concatenando
tempi e trial di `EMGout`; il successivo confronto `skew < 1` stampa i
canali sospetti, mentre la loro eliminazione è commentata. Non è corretto
descrivere questa sezione come rimozione effettiva dei canali rumorosi.

Sull'EEG applica il CAR usando i 63 canali diversi da GND, elimina le
epoche che superano ±100 nelle unità memorizzate su almeno uno di quei
canali e propaga gli stessi indici a MRCP e marker EEG. Non elimina il
canale 32 dagli array passati ai classificatori. Sul ramo EMG ricostruisce
una maschera indipendente con la regola mediana + 9 IQR per classe.
L'intento è evitare che artefatti dominino le feature, ma rifiuti separati
fanno divergere le liste di trial fra modalità. La maschera EMG preallocata
a 300 è inoltre legata a una numerosità attesa anziché alle epoche effettive.

**Classificazione, righe 151–272 e 344–445.** Per EMG carica `cvemgN.mat`
e chiede finestre di mezzo secondo, gestendo Sub1 a 512 Hz. Moltiplica
l'envelope per 1.000: è una riscalatura di feature già normalizzate, non
una conversione fisica. Per MRCP carica `cvmrcpN.mat` e usa finestre con
`win=8`, pari a mezzo secondo fra gli estremi. Nel ramo EEG richiama
`classifydata2`, assente, prima per Sub7–Sub10 con mezzo secondo e poi per
tutti con un secondo. La funzione inclusa `classifydata_bp2` non è
automaticamente un suo sostituto: ha un tempo fissato e un'interfaccia
di output da valutare separatamente. La fusione M06 non è chiamata qui.

Seleziona il massimo della media delle accuracy fra fold e ne stampa il
tempo. Questo individua un picco esplorativo; usare quel massimo come
prestazione finale seleziona il tempo sugli stessi dati di valutazione.
Occorre una selezione della finestra interna al training o una verifica
indipendente per stimare la generalizzazione al tempo scelto. I tempi
stampati usano `n/Fs` invece di `(n-1)/Fs`, con uno scarto di un campione
rispetto alla convenzione delle epoche. La media fra fold non pesa
esplicitamente fold di diversa numerosità.

**Figure, righe 274–340, 449–637 e 806–830.** Le topografie MRCP uniscono
trial di tutti i soggetti: il contributo è pesato implicitamente dalla
numerosità dei trial superstiti, non uguale per soggetto. Le topografie
spettrali usano invece **potenze relative**, mediate fra trial, mentre le
feature dei classificatori inclusi sono log-potenze assolute. Le scale
colore sono ricalcolate per singola mappa e rendono insicuro un confronto
visivo diretto di intensità fra righe. `maxacc=3.97*256` vale 1016,32:
la successiva indicizzazione non applica un arrotondamento e genera
indici frazionari, da correggere prima dell'esecuzione.

Le mappe ERDS concatenano le epoche, creano un trigger all'inizio di
ciascuna, calcolano 5–30 Hz con baseline 1–3 s dall'inizio dell'epoca
(circa −2…0 s rispetto al cue) e mediano le mappe dividendo per 10.
È una media teoricamente a peso uguale per soggetto, distinta dalla
media dei trial usata nelle topografie; il denominatore fisso richiede
dieci contributi effettivi. Il vettore spaziale `x` ripete i canali 19 e
48 e omette 13 e 25, oltre al GND 32: alcuni titoli non rappresentano
una copertura completa e unica degli elettrodi. `bluewhitered` non è
fornita. Filtrare un continuo ottenuto concatenando epoche introduce
discontinuità artificiali ai confini, da considerare nelle mappe.

Il grafico finale di «Band significance» usa numeri inseriti manualmente;
non calcola un test statistico. L'errorbar contiene `v.\sqrt(10)`, cioè
`sqrt(10)./v`, mentre un errore standard a partire da deviazioni standard
richiederebbe `v./sqrt(10)`. Non si può quindi interpretarne le barre
come SEM ottenuti dal calcolo attivo. Questi dettagli mostrano perché
conviene leggere le istruzioni e non soltanto i titoli delle sezioni.

<a id="m03"></a>

### M03. classifydata.m — LDA su campioni temporali

**Sorgente:** [classifydata.m](../data/Recordings/Processing/classifydata.m).
Riceve `data`, etichette, una partizione CV, `win` in campioni,
`original_data` e `Fs`; restituisce accuracy, accuracy con permutazione
e una matrice `c_mat` che, nella versione attiva, rimane vuota.

Alle righe 11–17 converte i fold di test della partizione in un vettore
di appartenenza. Per ogni fold scorre `n=win+1:N`, con
`N=size(data,2)-1`; la finestra inclusiva `n-win:n` contiene `win+1`
campioni. `permute(...,[3 1 2])` porta i trial sulla prima dimensione;
`X(:,:)` concatena canali e campioni nelle feature. Non media la finestra:
mantiene la forma temporale multicanale, utile a descrivere MRCP.

La dimensione è `C*(win+1)`. Con 64 canali, 16 Hz e `win=8`, sono
576 feature per trial; togliendo GND sarebbero 567, ma questa funzione
non lo toglie. La ridondanza spiega l'interesse per la regolarizzazione.
Ogni finestra/fold addestra `lda_train`, predice con `lda_predict` e
ricava le metriche. Il ciclo sulle finestre usa `parfor`, organizzazione
che può ridurre il tempo di calcolo perché le finestre sono indipendenti.
All'alta frequenza dell'EMG usare direttamente i campioni sarebbe molto
più costoso della sintesi di M04.

Il confronto casuale mescola le righe di `Xtest` senza riaddestrare il
modello. L'inizio delle matrici di accuracy resta `NaN`, perché non è
possibile valutare una finestra completa prima di `win+1`; anche l'ultimo
campione dell'epoca è escluso dal ciclo. I kappa vengono calcolati ma
non restituiti. Non ci sono controlli su coerenza fra trial, etichette
e partizione, né un ordine fisso delle classi in `confusionmat`.

Alle righe 160–206 esistono helper locali per zero crossing, media,
massimo, differenza degli estremi, RMS, varianza e MFCC. Le relative
chiamate sono commentate: non descrivono feature effettive di questa
versione. `FeatureSlope` non divide per il tempo; `FeatureMel` usa
il secondo output `delta` di `mfcc`, non i coefficienti statici `coeffs`.
L'eventuale riattivazione richiede anche verificare l'ordine dei reshape.
`original_data` e `Fs` non influenzano il percorso attivo sui campioni.

<a id="m04"></a>

### M04. classifydata_emg.m — quattro feature dell'envelope

**Sorgente:** [classifydata_emg.m](../data/Recordings/Processing/classifydata_emg.m),
righe 1–106 per la classificazione, 108–154 per gli helper. La funzione
principale è dichiarata `classifydata`, diversamente dal nome del file:
questa incongruenza va verificata e resa coerente nell'ambiente MATLAB.

Usa lo stesso meccanismo di CV e finestra scorrevole di M03, ma per ogni
canale estrae quattro valori. Per un envelope `e` con `L` campioni:

| Feature | Formula attiva | Cosa vuole rappresentare |
| --- | --- | --- |
| Media | `mean(e)` | Intensità media dell'attivazione. |
| Massimo | `max(e)` | Picco nella finestra. |
| «Slope» | `e(end)-e(1)` | Cambiamento netto fra estremi. |
| Varianza | `sum((e-mean(e)).^2)/(L-1)` | Variabilità dell'envelope. |

Con otto canali si ottengono 32 feature, indipendentemente dal numero
di campioni. L'ordine è tutte le medie, tutti i massimi, tutte le
differenze, tutte le varianze. Ridurre migliaia di campioni a poche
misure limita costo e dimensionalità e rende più comprensibile il
significato delle feature. Si perdono però ordine interno dei picchi,
oscillazioni e dettagli di forma non riassunti da queste statistiche.

La «slope» non è né una derivata in unità/secondo né la pendenza di
una regressione; per finestre della stessa durata mantiene un significato
comparabile, ma cambia interpretazione al variare di `win`. Le feature
ereditano le unità dell'input; la varianza ha unità al quadrato. La
funzione non normalizza ulteriormente e non seleziona canali.

La LDA è addestrata soltanto sulle feature dei trial di training, ma
riceve dati già trasformati prima dello split. Le alternative zero
crossing, RMS, MFCC e SVM sono commentate. Sul solo envelope i zero
crossing non avrebbero comunque il significato dei zero crossing della
forma d'onda EMG originale. L'helper MFCC conserva la stessa scelta
di usare `delta` descritta in M03.

Gli output `tSNE` e `mark` sono inizializzati vuoti e non vengono
popolati, perché le righe 76–77 sono commentate. `c_mat` resta una
matrice 5×5 di zeri perché l'accumulo è commentato. Non rappresentano
quindi una visualizzazione e una confusione effettivamente calcolate.

<a id="m05"></a>

### M05. classifydata_bp2.m — bandpower EEG a tempo fissato

**Sorgente:** [classifydata_bp2.m](../data/Recordings/Processing/classifydata_bp2.m),
righe 30–75. Riceve epoche EEG, etichette, partizione, `win` in campioni
e frequenza. Fissa `n=round(3.74*Fs)` ed estrae una sola finestra
`n-win:n`: **non scorre tutta l'epoca**.

Per ciascun trial e canale stima potenza nelle bande delta 0,5–4 Hz,
theta 4–8 Hz, alpha 8–13 Hz, beta 13–30 Hz e gamma 30–70 Hz.
Concatena le cinque famiglie e applica `log10`: con 64 canali sono
320 feature. La chiamata `bandpower` riceve il dato trasposto come
campioni × canali. Nella semantica documentata da MathWorks, questa
forma d'uso calcola la potenza tramite periodogramma con finestra di
Hamming, non mediante il `pwelch` che compare altrove solo nei commenti.
Fonte: [MathWorks, bandpower](https://www.mathworks.com/help/signal/ref/bandpower.html).

Il razionale è descrivere differenze spettrali, comprimendone la
dinamica con il logaritmo. Non si divide per la potenza totale: le
feature sono log-potenze assolute, non percentuali e non decibel
esplicitamente moltiplicati per 10. Il file non giustifica il valore
3,74 o la scelta dei confini di banda. Se l'epoca parte da −3 s,
l'estremo della finestra è circa +0,74 s dal cue, con la correzione
di un campione dovuta all'indicizzazione MATLAB.

Costruisce `Xdata` una volta e poi separa le righe per fold. Calcolare
una trasformazione deterministica per singolo trial prima dello split
non stima, di per sé, un parametro sui trial di test. `tsne(Xdata)` è
usato solo per visualizzazione e non alimenta il classificatore;
non è una dimostrazione di separabilità su nuovi dati.

Solo la riga `n` di accuracy e chance viene compilata, le altre sono
`NaN`. `c_mat` resta a zero. Potenze nulle generano `-Inf` nel
logaritmo: non esiste una soglia minima o una gestione del caso.
Una finestra breve, soprattutto mezzo secondo, offre poca informazione
per descrivere frequenze molto basse: la presenza della banda delta
fra gli argomenti non garantisce una stima precisa al suo estremo
inferiore. Gli helper finali e `RejectOutliers` sono presenti ma non
usati dalle chiamate attive.

<a id="m06"></a>

### M06. classifydata_emg_eeg.m — fusione precoce delle feature

**Sorgente:** [classifydata_emg_eeg.m](../data/Recordings/Processing/classifydata_emg_eeg.m).
Anche questo file dichiara la funzione principale con nome `classifydata`.
Riceve due array di epoche, una sola lista di etichette e una sola
partizione: presuppone quindi che i trial siano già accoppiati e nello
stesso ordine. Non ricostruisce questa corrispondenza.

Qui `win` è espresso **in secondi**, a differenza di M03–M05:
`win_eeg=win*Fseeg` e `win_emg=win*Fsemg`. Il ciclo attivo usa
`for n=round(t*Fseeg)`, cioè un solo tempo se `t` è scalare. Il parametro
`t` è convertito in indice come tempo trascorso dall'origine dell'array,
non automaticamente come secondi rispetto al cue. L'EMG usa
`n_emg=round(n*Fsemg/Fseeg)`.

Sul ramo EEG estrae le cinque log-potenze di M05; sull'EMG le quattro
statistiche di M04. Con otto canali EMG e 64 EEG, concatena 32+320=352
feature. Una sola LDA cerca poi combinazioni informative fra modalità:
questa è **early fusion**, distinta dal combinare voti o probabilità
di due classificatori. L'idea è sfruttare informazioni complementari;
il vantaggio deve essere misurato sugli stessi trial e split delle
analisi separate.

La semplice conversione fra frequenze presuppone un'origine temporale
comune. I MAT EEG cue-aligned iniziano però a −3 s e gli EMG a −2 s:
passarli integralmente a questa funzione crea uno scarto di circa un
secondo, oltre alle approssimazioni da arrotondamento. Servono un taglio
comune o indici calcolati dai tempi fisici. Per una conversione esatta
fra griglie con indice iniziale 1 andrebbe inoltre gestito `(n-1)`.
Questa è una criticità indipendente dal pairing dei trial.

La funzione accumula attivamente la matrice di confusione sui fold,
a differenza delle altre varianti. Senza un ordine fisso in
`confusionmat`, classi mancanti in un fold possono produrre dimensioni
incompatibili con 5×5. Ricalcola t-SNE su training e test insieme per
ogni fold, ma non usa le coordinate nella LDA; restituisce solo
l'ultima visualizzazione e le relative etichette riordinate.
Non restituisce una curva completa se `t` è scalare e non protegge
indici fuori epoca, larghezze non intere o potenze nulle. In presenza
di `t` vettoriale, la confusione sommerebbe anche tempi diversi,
cambiando il significato del risultato aggregato.

<a id="m07"></a>

### M07. lda_train.m — stima dei discriminanti lineari

**Sorgente:** [lda_train.m](../data/Recordings/Processing/lda_train.m),
righe 25–108. Riceve osservazioni × feature ed etichette. Le opzioni
predefinite sono `CovEstMethod='shrinkage'` e priori `equally`.
Restituisce pesi e ordine delle etichette nel modello.

Calcola le medie di classe `mu_k` e costruisce una matrice condivisa
come somma delle stime per classe pesate da `(n_k-1)/(n-K)`. Il ramo
`standard` usa `cov`; quello chiamato shrinkage usa `QIS(X_k,0)`.
I priori uguali assegnano a ogni fonema lo stesso peso a priori,
anche se i rifiuti hanno reso sbilanciati i conteggi. Le alternative
`calc` e `given` consentono priori empirici o forniti dall'esterno.

I coefficienti implementano il discriminante:

`g_k(x) = x*Sigma^(-1)*mu_k' - 0.5*mu_k*Sigma^(-1)*mu_k' + log(pi_k)`.

Usa divisione matriciale `mu_k/PooledCov` anziché costruire
esplicitamente `inv(PooledCov)`. Il razionale della LDA è descrivere
classi con medie diverse e una dispersione comune; il confine fra
due punteggi risulta lineare nelle feature. Il costo e la semplicità
la rendono una baseline interpretabile per insiemi di trial limitati.

**Punto sostanziale di questa implementazione:** `QIS(...,0)` non
sottrae la media. `X_k` non è centrato prima della chiamata; pertanto
si regolarizza `X_k'*X_k/n_k`, che contiene anche il contributo della
media di classe, invece della sola covarianza entro classe. Il ramo
shrinkage e il ramo standard differiscono quindi anche per centratura
e normalizzazione, non soltanto per regolarizzazione degli autovalori.
L'effetto sulle prestazioni non è stato misurato, ma la differenza
algebrica è direttamente verificabile nel codice di M08.

Non è corretto assimilare automaticamente questo classificatore a
una qualunque «LDA shrinkage» di libreria. Una replica deve decidere
se riprodurre esattamente questa chiamata oppure correggerla e
dichiarare la differenza. Il file non controlla classi con troppo
pochi trial, priori negativi/non normalizzati, dati non finiti o
condizionamento della matrice. Il commento di dipendenza da
`cov_shrink.m` è storico: il richiamo attivo è a `QIS`.

<a id="m08"></a>

### M08. QIS.m — quadratic-inverse shrinkage

**Sorgente:** [QIS.m](../data/Recordings/Processing/QIS.m),
righe 50–78; autore e licenza sono riportati nel file originale.
Riceve una matrice `Y` con osservazioni sulle righe e variabili sulle
colonne. Restituisce una matrice quadrata regolarizzata.

Se `k` è omesso, vuoto o `NaN`, sottrae la media delle colonne e usa
`n=N-1`. Con `k=0` non centra e usa `n=N`; con `k=1` presume che
la centratura sia stata già effettuata. Questa convenzione spiega
il rilievo su M07: specificare zero non è equivalente al default.

Costruisce `Y'*Y/n`, ne calcola autovettori e autovalori ordinati,
usa il rapporto `c=p/n` e un parametro di smoothing dipendente da
`c` e `p` per correggere gli autovalori attraverso le formule QIS.
Gestisce separatamente `p<=n` e `p>n`, assegnando valori regolarizzati
anche alla parte nulla nel secondo caso. Riscala gli autovalori
corretti per conservare la traccia, poi ricompone la matrice usando
gli autovettori originali.

Il perché è statistico: gli autovalori empirici possono essere
instabili quando le feature sono molte rispetto ai trial; una
trasformazione non lineare dello spettro cerca una stima più utile
per operazioni come la discriminazione. Non è il semplice miscuglio
lineare `a*S+(1-a)*I`, e non esiste un unico parametro di shrinkage
scelto manualmente nel codice chiamante.

L'header presuppone osservazioni iid. Finestre e feature EEG/EMG
possono essere molto correlate; questo va distinto dall'applicazione
meccanica dell'algoritmo. Il file non valida ingressi costanti,
autovalori problematici per arrotondamento, valori non finiti o
numerosità nulle: la descrizione «invertibile» dell'header non è
una garanzia per qualsiasi input degenerato. La regolarizzazione
non risolve errori di etichetta, leakage o allineamento temporale.

<a id="m09"></a>

### M09. lda_predict.m — punteggi, classi e probabilità

**Sorgente:** [lda_predict.m](../data/Recordings/Processing/lda_predict.m),
righe 14–34. Aggiunge una colonna di uno alle feature e moltiplica
per i coefficienti del modello, ottenendo un punteggio per classe.
Sceglie il massimo e riconverte l'indice nell'etichetta originale:
non presume che le etichette siano necessariamente 1, 2, 3, ecc.

Calcola anche una softmax `exp(g_k)/sum(exp(g))`. Il razionale è
ricondurre i discriminanti LDA a quantità normalizzate per classe,
mentre il massimo dei punteggi basta per la decisione. La funzione
separa correttamente training e predizione: qui non vengono
ricalcolate medie o matrici usando il test.

La softmax non sottrae prima il massimo della riga: con punteggi
grandi può produrre overflow o rapporti non finiti. Queste
«probabilità» non sono sottoposte a una verifica di calibrazione;
la loro attendibilità dipende anche dalle assunzioni del modello
e dalla matrice effettivamente stimata in M07. Non ci sono controlli
espliciti sul numero e sull'ordine delle feature ricevute.

<a id="m10"></a>

### M10. statsOfMeasure.m — accuracy e quantità one-vs-rest

**Sorgente:** [statsOfMeasure.m](../data/Recordings/Processing/statsOfMeasure.m).
Per ogni classe ricava TP dalla diagonale, FN dalla riga, FP dalla
colonna e TN dagli altri elementi. Righe e colonne sono interpretate
coerentemente con `confusionmat(Ytest,Ypred)`: vero e predetto.

La formula di accuracy è scritta come `sum(TP./(P+N))`, con
`P=TP+FN` e `N=FP+TN`. Poiché `P+N` coincide con il numero totale
di esempi per ogni classe, si riduce a
`trace(C)/sum(C(:))`. È quindi l'accuracy globale, non la media
dei recall e non la somma di accuratezze indipendenti per classe.
Questa derivazione evita di interpretare male una formula insolita.

Il secondo output richiama `cohensKappa`. TP, FN, FP e TN sono
calcolati ma non esportati; precision, recall e F1 non vengono
calcolati. Non è presente un controllo per una matrice vuota o
con conteggio totale zero. La funzione è un supporto al reporting,
non una procedura di validazione o di scelta del modello.

<a id="m11"></a>

### M11. cohensKappa.m — accordo corretto per i marginali

**Sorgente:** [cohensKappa.m](../data/Recordings/Processing/cohensKappa.m).
Normalizza la matrice di confusione per il totale, ne ricava le
proporzioni marginali vere `r` e predette `s` e costruisce
l'accordo atteso dall'indipendenza come prodotto esterno `r*s`.
Calcola `po` dalla diagonale osservata, `pe` dalla diagonale
attesa e restituisce `(po-pe)/(1-pe)`.

Il perché è distinguere un accordo elevato da quello ottenibile
con le sole frequenze marginali delle classi. È una correzione
diversa dalla permutazione del test usata nei classificatori e
non è weighted F1. I casi `n=0` e `pe=1` non sono protetti e
possono produrre divisioni indefinite. Un kappa isolato non dice
quali fonemi vengano confusi: serve la matrice di confusione.

<a id="m12"></a>

### M12. remove50.m — notch di rete e armoniche

**Sorgente:** [remove50.m](../data/Recordings/Processing/remove50.m).
Riceve il segnale e `Fs`; per ogni intero di
`1:((Fs/2)/50)-1` progetta un bandstop IIR Butterworth con
`FilterOrder=2` e frequenze di metà potenza `50*i-1` e `50*i+1`
Hz, poi lo applica con `filtfilt`.

La scelta cerca di attenuare bande strette attorno ai multipli di
50 Hz, conservando il resto dello spettro. Il passaggio bidirezionale
evita sfasamenti del segnale a costo di una procedura offline e
di una risposta equivalente diversa da quella del solo filtro
progettato. L'input di M01 è campioni × canali: il filtraggio
avviene lungo il tempo per ogni colonna.

Con 2.400 Hz il ciclo arriva a 1.150 Hz; con 512 Hz arriva a
200 Hz, non a 250 Hz, perché il limite superiore non intero del
colon viene raggiunto solo dagli interi precedenti. È quindi
inesatto affermare che il ciclo copra sempre ogni armonica sotto
Nyquist. Nel ramo EMG già limitato a 400 Hz molti notch superiori
sono ridondanti; il file non seleziona armoniche in base al
disturbo effettivamente misurato. Non gestisce ingressi troppo
corti per `filtfilt` o frequenze di campionamento incompatibili.

<a id="m13"></a>

### M13. load_xdf-1.11/load_xdf.m — lettura e tempo degli stream

**Sorgente:** [load_xdf.m](../data/Recordings/Processing/load_xdf-1.11/load_xdf.m).
È un importatore generale, distinto dalle scelte scientifiche
sui fonemi. Restituisce un cell array di stream con metadati,
serie canali × campioni e timestamp, più l'header del file.

**Lettura, righe 151–339.** Interpreta opzioni nome/valore, apre
il contenitore little-endian, verifica la firma `XDF:` e legge
chunk di campioni, header, footer e offset degli orologi. Se
trova `load_xdf_innerloop` usa il percorso accelerato compilato;
altrimenti esiste un fallback MATLAB più lento. Nel progetto
sono presenti il sorgente C e quattro MEX per piattaforme
diverse: la presenza non ne prova compatibilità o esecuzione.
I file compressi `.xdfz` sono temporaneamente decompressi;
`onCleanup` chiude il file e rimuove il temporaneo previsto.
Un callback `OnChunk` può trasformare i dati durante la lettura,
ma M01 non lo imposta.

**Sincronizzazione, righe 346–443.** Per default corregge il
tempo mediante misure `ClockOffset`, stima robustamente una
relazione affine e cerca eventuali reset di clock. Questo
permette di confrontare dispositivi che registrano con orologi
diversi; non associa ancora cue ed epoche, operazione di M01.

**Dejitter, righe 450–509.** È attivo per default sugli stream
a frequenza nominale positiva. Identifica interruzioni oltre
`max(1 s,500/Fs)` e adatta una griglia lineare in ciascun
segmento. La motivazione è ridurre oscillazioni dei timestamp
dovute alla marcatura temporale dei campioni. Gli eventi
irregolari non vengono ricondotti a una frequenza costante.
Il loader cambia quindi potenzialmente i timestamp restituiti:
non è soltanto un lettore di byte.

**Helper interni, righe 519–799.** Gestiscono interi a lunghezza
variabile, XML, regressione robusta e fusione ricorsiva dei
metadati. La regressione robusta evita che singole misure di
offset dominino l'allineamento. Header e footer possono integrare
campi diversi; conflitti non identici possono lasciare avvisi.

L'audit Python esistente ha usato una propria configurazione di
importazione con dejitter disabilitato: i tempi non sono quindi
automaticamente identici a quelli di M01 con questo loader.
Inoltre la stima `num_samples/duration` usata per il rate
effettivo differisce dalla convenzione `(N-1)/duration` per
campioni equispaziati. Il loader può restituire dati parziali
dopo alcuni errori di lettura o concatenazione: la presenza di
uno stream in uscita non sostituisce il controllo di completezza,
dimensioni e copertura temporale.

<a id="m14"></a>

### M14. ERDS.m — frammento applicativo delle mappe

**Sorgente:** [ERDS.m](../data/Recordings/Processing/ERDS.m).
Dipende da `dat`, `Fs` e `labels` già esistenti nel workspace.
Concatena le epoche in un continuo campioni × canali e crea
un trigger all'inizio di ciascuna epoca. Tutti i trial ricevono
la stessa classe convenzionale: non confronta i cinque fonemi.
Richiama `calcErdsMap` fra 5 e 30 Hz con bootstrap e riferimento
0–2 s rispetto all'inizio dell'epoca.

Applica una maschera che conserva i punti i cui intervalli sono
interamente sopra o sotto zero. Quindi disegna 33 mappe in una
griglia adattata manualmente, converte i rapporti in percentuali
con `100*erds` e trasla il tempo di −3 s. Il perché della
traslazione è compatibile con epoche che iniziano tre secondi
prima del cue; il file non verifica questa assunzione. Le linee
a 8 e 13 Hz aiutano a riconoscere una regione alpha/mu.

È un frammento da adattare: contiene istruzioni `for` spezzate
su righe separate e un'espressione logica con continuazioni
irregolari, da verificare con il parser MATLAB. Non è stato
certificato sintatticamente. Usa una selezione di posizioni
grafica e un numero di canali propri, non la configurazione
EEG completa di 64 canali. Il bootstrap e la maschera ereditano
le particolarità di M16; filtrare epoche concatenate richiede
attenzione alle discontinuità fra trial.

<a id="m15"></a>

### M15. calcErdsMap.m — interfaccia e configurazione ERDS

**Sorgente:** [calcErdsMap.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMap.m),
righe 116–305. Riceve segnale campioni × canali, header con
`TRIG`, `SampleRate` e `Classlabel`, tempi `[inizio,passo,fine]`
in secondi e intervalli di frequenza. Il passo zero richiede
la risoluzione temporale piena del segnale.

La funzione è un coordinatore. Verifica alcuni limiti di
tempo/frequenza, legge opzioni e sceglie `bp`, `fft` oppure
`custom_ref`. Di default usa bandpower, bande di 2 Hz con
centri distanti 1 Hz, tutte le classi, sottrazione della
risposta media e nessun test di significatività. Il risultato
contiene sia le mappe sia parametri, frequenze, tempi, numero
di trial e metadati di calcolo. Questo permette al plotting
di sapere che cosa sta mostrando senza ricostruirlo dai dati.

L'ERDS relativo implementato dai metodi sottostanti è
`P(t,f)/P_riferimento(f)-1`. Un valore −0,3 indica una
riduzione del 30%, +0,5 un aumento del 50%. «Desincronizzazione»
e «sincronizzazione» sono i nomi della variazione di potenza
rispetto alla baseline; non sono qui una misura diretta di
connettività fra due canali.

**Scelte da leggere attentamente.** `submean=true` sottrae la
risposta media dei trial per attenuare componenti evocate e
concentrarsi su attività indotta; di conseguenza non si sta
visualizzando tutta la potenza del segnale originale.
Il default attivo della baseline è `ref=[t(1),t(2)]`, riga 138,
mentre il commento promette l'intero trial: quando il passo è
zero può ridursi a un singolo istante. La baseline va dunque
specificata esplicitamente. I confini vengono verificati sui
centri, mentre i filtri BP si estendono di mezza larghezza ai
lati: frequenze estreme ammesse dal wrapper possono diventare
non valide per il filtro effettivo.

Il parametro `refmethod` è effettivamente supportato dal ramo
BP e non dal ramo FFT; un avviso lo ricorda anche quando non
è strettamente pertinente. Opzioni sconosciute vengono ignorate,
scelta comoda per passare opzioni comuni a più funzioni ma
capace di nascondere errori di battitura. I trigger devono
avere ordine e contenuto coerenti: alcuni controlli guardano
solo il primo e l'ultimo.

<a id="m16"></a>

### M16. calcErdsMapBP.m — potenza mediante banco di filtri

**Sorgente:** [calcErdsMapBP.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMapBP.m),
righe 83–287. Per ciascun centro di frequenza crea bordi
`centro ± larghezza/2`. Con `[5,30]`, larghezza 2 Hz e passo
1 Hz produce 26 centri, i cui filtri coprono complessivamente
4–31 Hz: i centri e i bordi non sono la stessa cosa.

Se richiesto, estrae i trial del segnale e sottrae la loro
forma media. Poi, per ogni canale e banda, applica un
Butterworth con parametro d'ordine 4 mediante `filtfilt`,
eleva al quadrato e smussa con una media mobile applicata
anch'essa avanti e indietro. La lunghezza della media è
`ceil(2*Fs/f_low)`: circa due periodi alla frequenza inferiore
della banda. Il perché è ricavare un andamento di potenza
meno oscillante; alle frequenze basse questo richiede una
finestra temporale più lunga, riducendo la precisione temporale.
Il calcolo per canale è organizzato in `parfor`.

L'epocatura avviene dopo il filtraggio del continuo. Con
`classic` divide la potenza media dei trial per una baseline
media comune; con `trial` normalizza ciascun trial rispetto
alla propria baseline e poi media. In generale, **media dei
rapporti e rapporto delle medie non coincidono**: la scelta
cambia il peso dei trial con potenza di base diversa. Con
`absolute` non normalizza ed esporta potenza assoluta. Il
parametro di passo temporale seleziona punti della mappa
già smussata e non modifica la frequenza dell'input.

**Incertezza, righe 188–276.** Sono previste modalità bootstrap,
Box-Cox con approssimazione normale e `boxcox2` con quantili t.
Nel ramo bootstrap attivo vengono però usati **200 ricampionamenti
e alpha 0,05 fissi**, ignorando l'`alpha` passato al wrapper.
Una figura può quindi annotare un alpha diverso da quello
effettivamente usato. Inoltre la lunghezza di smoothing è
calcolata nel primo ciclo sulle bande e riutilizzata nel
secondo: tutte le bande ricevono quella rimasta dall'ultima.

Gli intervalli sono puntuali; non c'è una correzione generale
per tutti i confronti fra tempi, bande e canali. Mascherare
punti con intervalli che non attraversano zero non produce
automaticamente un controllo dell'errore sull'intera mappa.
Baseline nulle, pochi trial, logaritmi non definiti e NaN
da bordi non sono gestiti sistematicamente. La risoluzione
grafica di un campione non equivale alla risoluzione temporale
effettiva imposta dai filtri e dallo smoothing.

<a id="m17"></a>

### M17. calcErdsMapBPcustom.m — baseline da trigger separati

**Sorgente:** [calcErdsMapBPcustom.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMapBPcustom.m).
Riprende il metodo BP, ma estrae periodi di riferimento da
`h.ref_trig` e dall'intervallo `ref`, righe 151–176. Con
`refmethod='custom'` media la potenza di quei segmenti e la
usa come denominatore dell'attività dei trial selezionati.
Il perché è consentire un riposo o un evento di baseline
separato dall'epoca da analizzare.

La stima delle frequenze, sottrazione della media evocata,
filtraggio, quadrato e smoothing seguono M16. Qui il ramo
bootstrap usa 300 ricampionamenti e l'`alpha` ricevuto, e
smussa gli intervalli all'interno del ciclo della singola
banda: non ha le due specifiche anomalie bootstrap di M16.
Restano le limitazioni di intervalli puntuali, riferimenti
nulli e gestione dei bordi.

Il file dichiara però la funzione principale come
`calcErdsMapBP`, non `calcErdsMapBPcustom`; include anche un
argomento finale `r_t` che non viene usato. Il wrapper non
lo passa: l'argomento non è operativo, ma documenta una
variante incompleta o non ripulita. `h.ref_trig` è letto
anche prima della selezione del ramo custom e non è un
campo richiesto dall'interfaccia generale M15. Inoltre il
wrapper limita `ref` alla finestra del trial, restrizione
da riconsiderare quando la baseline appartiene a eventi
separati. Prima dell'uso serve verificare il contratto
completo fra wrapper, nome funzione e header.

<a id="m18"></a>

### M18. calcErdsMapFFT.m — mappe con finestre spettrali

**Sorgente:** [calcErdsMapFFT.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcErdsMapFFT.m),
righe 82–270. Estrae epoche, eventualmente allargate, sottrae
la risposta media se richiesto e fa scorrere una finestra
di Hann. La durata della finestra dipende dalla frequenza
più bassa del segmento: anche qui circa due periodi. Usa
una lunghezza FFT potenza di due, scelta tramite risoluzione
fra centri e larghezza delle bande, poi somma i moduli
quadrati dei coefficienti nelle bande richieste.

Il perché dell'alternativa FFT è riutilizzare uno spettro
locale per più bande invece di filtrare separatamente il
continuo. Il compromesso tempo/frequenza è determinato dalla
durata della finestra: aumentare `nfft` non crea informazione
spettrale assente nella finestra osservata. `wide_trials=true`
usa campioni reali prima e dopo l'epoca per ridurre effetti
di bordo; se è falso viene aggiunto zero padding.

Normalizza rispetto alla potenza media di riferimento;
non implementa l'alternativa `refmethod='trial'` del metodo
BP. Gli intervalli bootstrap usano 300 resampling e l'alpha
fornito; il ramo Box-Cox usa quantili t. La scala spettrale
interna non è una replica della chiamata `bandpower` dei
classificatori, e non va interpretata automaticamente come
PSD fisicamente calibrata.

Con risoluzione temporale ridotta, lo smoothing degli
intervalli bootstrap usa ancora una lunghezza basata sulla
Fs originale: la scala temporale del vettore ridotto va
verificata prima di interpretare tali intervalli. Il vettore
di frequenze è costruito con `linspace` fino a Nyquist su
`nfft/2` punti, non con la consueta griglia di tutti i bin
FFT non negativi: i bordi di banda meritano un confronto
numerico. Il wrapper non controlla tutta la porzione extra
richiesta da `wide_trials`; M32 può aggiungere NaN ai bordi.

<a id="m19"></a>

### M19. getErds.m — una curva ERDS per banda

**Sorgente:** [getErds.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/getErds.m),
righe 49–137. È un'interfaccia più vecchia e diretta: riceve
durata del trial in secondi, banda, eventuali trial/classi,
selezione degli artefatti, baseline e alpha. Applica un
Butterworth con parametro 5, estrae epoche dal trigger per
`triallen*Fs` campioni e può escludere trial secondo
`h.ArtifactSelection`.

Dopo l'eventuale sottrazione della risposta media, eleva al
quadrato, media fra trial e normalizza con la baseline.
Smussa la curva mediante una media di circa 200 ms e, se
alpha è fornito, usa 500 ricampionamenti bootstrap per gli
intervalli. Restituisce direttamente `erds`, `refp`, `cl`
e `cu`, con canali sulle righe, senza la struttura ricca
di metadati di M15.

Il perché è ottenere rapidamente un andamento in una banda
di interesse, senza calcolare una griglia tempo-frequenza.
Le convenzioni non sono identiche a M16: ordine del filtro,
smoothing e definizione della durata vanno dichiarati.
Il default `ref=[]` è poi indicizzato comunque, per cui
una baseline valida è necessaria per il percorso operativo.
Con alpha vuoto gli array `cl` e `cu` restano a zero:
non sono intervalli di certezza nulla. Non esiste una
gestione robusta dei casi con nessun trial, baseline zero
o segmenti contaminati da NaN.

<a id="m20"></a>

### M20. bootts.m — bootstrap t-percentile nel tempo

**Sorgente:** [bootts.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/bootts.m).
Riceve una matrice trial × istanti. Per ogni istante estrae
con reinserimento `B` insiemi di trial, calcola la media
o, se richiesto, la mediana dei resample, ne standardizza
gli scarti e usa quantili ordinati per costruire limiti
inferiori e superiori. Il default è 300 resampling e tre
alpha: 0,1, 0,05 e 0,01. Può aumentare `B` quando l'alpha
richiesto è troppo piccolo per i quantili disponibili.

Il perché è usare la variabilità osservata fra trial per
stimare l'incertezza della serie media. Sono ricampionati
i trial a ciascun istante, non blocchi temporali. Inoltre
gli indici casuali vengono estratti nuovamente per ogni
istante: gli intervalli risultanti sono puntuali e non
preservano una traiettoria bootstrap comune nel tempo.
Lo smoothing applicato dai chiamanti non trasforma questi
limiti in una banda simultanea con copertura garantita.

Non imposta un seme, non rimuove NaN e non protegge deviazioni
standard nulle, situazione possibile con dati costanti o
pochissimi trial. Se `B` viene aumentato dopo il calcolo
di `midx`, quest'ultimo non viene aggiornato; ciò riguarda
l'output della serie bootstrap centrale. L'opzione mediana
continua a riferire gli scarti a media e deviazione standard
originali, per cui non va descritta senza verifica come un
intervallo standard per la mediana. Le formule specifiche
vanno validate prima di usare il file per inferenza finale.

<a id="m21"></a>

### M21. calcAveVar.m — risposta media e dispersione fra trial

**Sorgente:** [calcAveVar.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcAveVar.m),
righe 66–187. Seleziona le classi, può applicare un FIR
passa-banda progettato con ordine pari a `Fs`, estrae le
epoche con M32 e ricompone una matrice trial × campioni
per canale. Calcola media e deviazione standard campionaria
lungo i trial e, se richiesto, seleziona una griglia
temporale meno densa.

Conserva `average` e `stdev`, più tempi, frequenza,
numerosità e opzioni grafiche. Il perché è distinguere
una risposta media ripetibile dalla variabilità delle
singole prove; non stima il potere discriminante fra classi.
Il nome «AveVar» non significa che l'array salvato sia
già una varianza: è il plot M26 a elevare `stdev` al quadrato.

Non calcola SEM o intervalli di confidenza. La selezione
dei punti non è una nuova procedura di ricampionamento del
segnale continuo. Se `trigg` inserisce NaN ai bordi, le
normali `mean` e `std` possono propagarli. La funzione
non verifica sistematicamente presenza di trial, integrità
del riferimento temporale e coerenza delle unità; queste
condizioni restano responsabilità del chiamante.

<a id="m22"></a>

### M22. calcCombiMap.m — risultato comune per ERDS e media

**Sorgente:** [calcCombiMap.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/calcCombiMap.m),
in particolare righe 178–183. Dopo i controlli sugli
argomenti chiama `calcErdsMap` e `calcAveVar` sugli stessi
segnali e tempi, passa a entrambe le opzioni e aggiunge
il campo `AveVar` alla struttura delle mappe.

Il perché è ottenere un oggetto unico che M27 possa
disegnare senza dover accoppiare due strutture esterne.
Non esegue fusione EEG–EMG e non combina classificatori:
«Combi» indica una combinazione di rappresentazioni
grafiche dello stesso segnale.

Il parametro `submean` riguarda il ramo ERDS, mentre
la media temporale resta quella dei dati ricevuti da
`calcAveVar`. Opzioni ignorate da uno dei due destinatari
possono quindi avere effetti differenti nei due rami.
Il file eredita limiti e presupposti di M15 e M21 e non
aggiunge una verifica statistica congiunta delle misure.

<a id="m23"></a>

### M23. plotErdsMap.m — disegno e mascheramento delle mappe

**Sorgente:** [plotErdsMap.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotErdsMap.m).
Riceve una struttura già calcolata, può limitarne il tempo
visibile e, quando sono presenti intervalli, conserva
soltanto punti con entrambi i limiti sopra o sotto zero.
L'opzione `area_threshold` rimuove regioni connesse troppo
piccole tramite `bwareaopen`. Il perché è ridurre il
rumore visivo e mostrare cambiamenti estesi.

La variante presente usa come griglia `size(r.ERDS)`:
il codice che avrebbe letto `r.montage` è commentato.
Un cell array 1×64 rischia quindi di produrre 64 mappe
su una sola riga. Disegna linee della baseline e del
cue e scrive parametri e numerosità; sui rapporti usa
limiti colore fissi −1,5…+1,5. Questi valori equivalgono
a −150…+150% se interpretati come variazioni relative,
anche se il dato passato a `imagesc` non è moltiplicato
per 100. Per `absolute` la scala è lasciata automatica.

Le variabili del massimo globale vengono calcolate ma
non regolano la scala attiva. Il caricamento della
colormap dedicata è commentato. Il filtro per area
usa `r.t(2)*r.f_steps` per convertire secondi×Hz in
pixel: con passo temporale zero o passi di frequenza
vettoriali la formula richiede revisione. Rimuovere
regioni piccole è una scelta grafica, non una correzione
statistica dei confronti multipli. La funzione locale
`cleanup` conserva un vecchio algoritmo di visita
delle regioni, ma non è il percorso attivo.

<a id="m24"></a>

### M24. plotErdsMap2.m — variante con montage e colormap

**Sorgente:** [plotErdsMap2.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotErdsMap2.m).
Dichiara la funzione principale con nome `plotErdsMap`,
incongruente con il file. Svolge lo stesso ruolo grafico
di M23 ma usa `r.montage`, se presente, oppure una
griglia approssimativamente quadrata, e carica
`erdscolormap.mat`. Include adattamenti per Octave.

Il perché è avere un impaginato spaziale leggibile e
una scala cromatica dedicata alle variazioni relative.
Maschera gli intervalli che attraversano zero e disegna
riferimento e cue; non offre il filtro per area della
variante M23. I limiti relativi restano −1,5…+1,5.

L'esistenza di due versioni con lo stesso nome dichiarato
non rende intercambiabili le relative scelte. Occorre
sapere quale file MATLAB risolve nel path e quali
parametri usa. Come ogni funzione di plotting, non
ricalcola i trial o gli intervalli: eventuali errori
nello stimatore, incluso l'alpha fisso di M16,
si riflettono direttamente nella figura e nelle note.

<a id="m25"></a>

### M25. plotErdsDiff.m — differenze fra condizioni

**Sorgente:** [plotErdsDiff.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotErdsDiff.m).
Anche qui il nome dichiarato è `plotErdsMap`, mentre
il file viene richiamato come `plotErdsDiff`. Controlla
uguaglianza di griglie temporali, bande, riferimento e
alcune opzioni. Le funzioni locali `check_size`,
`check_value` e `check_string` emettono errori o avvisi
in base al parametro confrontato.

Calcola la differenza **seconda mappa meno prima mappa**.
La maschera conserva punti in cui gli intervalli delle
due mappe non si sovrappongono; con `nosig` o senza
intervalli conserva tutto. Il grafico visualizza il
valore assoluto della differenza con colormap grigia,
per cui il segno non è leggibile dal colore, benché
l'output numerico lo conservi. Il perché è localizzare
regioni di contrasto fra condizioni; la non
sovrapposizione di intervalli separati non equivale
però a un test diretto della differenza appaiata.

Con uno o due output ritorna prima di creare la figura;
con tre restituisce anche gli assi. Questa modalità
è sfruttata da `band_selection`. L'opzione per disegnare
bande richiama M30. Non è implementata una correzione
generale per confronti multipli.

Il ramo `t_range`, righe 120–133, usa una variabile
`r` che non è stata definita al posto di `r1`/`r2`.
Un altro riferimento a `r.f_steps` compare nella
costruzione dei metadati con passi multipli, riga 332.
Sono difetti locali da correggere prima di usare quei
rami; non sono scelte metodologiche. Il confronto
presume inoltre una reale comparabilità dei soggetti,
trial e baseline, che la sola uguaglianza delle griglie
non garantisce.

<a id="m26"></a>

### M26. plotAveVar.m — media e varianza nel tempo

**Sorgente:** [plotAveVar.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotAveVar.m).
Per ogni canale crea due pannelli, uno per `average`
e uno per `stdev.^2`. Usa il montage se disponibile,
può ritagliare l'intervallo temporale e rende comuni
i limiti verticali fra canali. Disegna il cue e
aggiunge parametri e numero di trial alla figura.

Il perché della scala comune è permettere confronti
di ampiezza senza autoscale diverse per ogni canale;
il pannello di varianza evidenzia quando le risposte
individuali sono più disperse. Le unità sono quelle
del segnale per la media e il loro quadrato per
la varianza. Non vengono mostrati SEM o intervalli
di confidenza sulla media.

I limiti globali sono inizializzati includendo zero;
con dati totalmente costanti alcuni limiti possono
coincidere. La funzione non ricontrolla qualità,
numero di trial e unità fisiche. Una media grande
accompagnata da grande varianza resta una descrizione
del campione, non una prova di classificabilità.

<a id="m27"></a>

### M27. plotCombiMap.m — mappa, media e varianza insieme

**Sorgente:** [plotCombiMap.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/plotCombiMap.m).
Richiede una struttura con entrambi i campi `ERDS`
e `AveVar`, tipicamente ottenuta da M22. Per ciascun
canale dedica circa due terzi dello spazio alla mappa
e un sesto ciascuno a media e varianza. Applica
eventuale ritaglio temporale e mascheramento degli
intervalli; usa il montage e la colormap ERDS.

Il perché è poter osservare, nello stesso riferimento
temporale, una variazione oscillatoria, una risposta
media e la sua dispersione fra trial. La scala dei
rapporti ERDS è fissata qui a −1…+1,5, diversa dalle
due funzioni di mappa precedenti; confrontare figure
diverse richiede quindi guardare i limiti colore.

Non si tratta di fusione multimodale o di una
validazione statistica congiunta. Il ramo `absolute`
richiede che il campo `refmethod` sia coerentemente
presente nella struttura. Come in M23–M26, i dati
grafici ereditano le scelte dello stimatore e le
eventuali esclusioni compiute prima del calcolo.

<a id="m28"></a>

### M28. band_selection.m — bande candidate dalle differenze ERDS

**Sorgente:** [band_selection.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/band_selection.m),
righe 47–91 per il percorso attivo. Riceve due mappe,
un'area minima in Hz·s ed eventuali intervalli di tempo
e frequenza. Chiede a M25 differenze e maschere senza
disegnare una figura, rimuove componenti connesse troppo
piccole con `bwareaopen`, ricava i pixel di ogni regione
con `regionprops` e trasforma l'estensione in frequenza
in righe `[canale,frequenza_bassa,frequenza_alta]`.
Infine unisce bande con M29, usando gap massimo 0,5 Hz
e larghezza minima 2 Hz.

Il perché è convertire regioni estese della mappa in
feature spettrali candidate, evitando di scegliere
centinaia di singoli pixel. La banda proposta conserva
l'estensione in frequenza e il canale, ma perde la
specifica localizzazione temporale della regione.

Ci sono due differenze importanti rispetto alla firma.
`t_range` e `f_range` vengono trasformati in indici,
ma il percorso attivo non li usa per ritagliare la
maschera; servivano al vecchio metodo ora commentato.
Anche `dweight` è inutilizzato. L'area del pixel è
calcolata come `r1.t(2)*r1.f_steps`: con passo temporale
zero o passi di frequenza non scalari questa conversione
non è valida come scritta. L'uso delle funzioni di
regioni richiede inoltre Image Processing Toolbox.

Scegliere bande in base a differenze di classe è
feature selection supervisionata. Se poi si classifica,
la selezione deve avvenire dentro il training del fold,
senza usare i trial di test. Questa funzione non impone
quel confine e non corregge i limiti statistici della
maschera prodotta da M25.

<a id="m29"></a>

### M29. band_merge.m — fusione e filtraggio delle bande

**Sorgente:** [band_merge.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/band_merge.m),
righe 38–109. Riceve righe `[canale,min_Hz,max_Hz]`,
una tolleranza fra bande e una larghezza minima.
Confronta solo bande dello stesso canale, unisce
sovrapposizioni, inclusioni e gap entro la tolleranza,
e ripete il ciclo finché non ci sono più cambiamenti.
Questo consente fusioni transitive fra più intervalli.

Il perché è evitare feature quasi identiche che
descrivono pezzi contigui della stessa regione
spettrale. Alla fine elimina bande più strette di
`bwmin` e ordina il risultato per frequenza inferiore,
non primariamente per canale.

Se l'input contiene meno di due bande, ritorna subito
prima del controllo di larghezza: una sola banda
troppo stretta può quindi rimanere. Non valida bordi
invertiti, valori non finiti o unità. La fusione è
una semplificazione geometrica e non aumenta da sola
l'evidenza statistica delle bande selezionate.

<a id="m30"></a>

### M30. showErdsBands.m — evidenziazione grafica delle bande

**Sorgente:** [showErdsBands.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/showErdsBands.m).
Per ogni banda seleziona l'asse corrispondente al
canale e disegna una patch trasparente, con alpha
0,25, compresa fra i due bordi in Hz e larga quanto
tutto l'intervallo temporale della mappa.

Il perché è mostrare quali intervalli spettrali
sono stati scelti mentre si osservano le mappe.
Il rettangolo copre tutto il tempo anche se la
regione che ha originato la banda era localizzata
in un intervallo più breve. Non significa quindi
che la differenza sia presente o significativa
in ogni istante evidenziato. La funzione non
seleziona bande e non esegue test; presume indici
canale e handle degli assi già validi.

<a id="m31"></a>

### M31. getMontage.m — layout e laplaciano spaziale

**Sorgente:** [getMontage.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/getMontage.m),
righe 66–236. Accetta un layout predefinito, per
esempio `16ch`, `22ch` o `60ch`, oppure una matrice
personalizzata. Le posizioni occupate rappresentano
elettrodi; ricava indici dei pannelli, righe e colonne.
Individua i vicini ortogonali di ciascun elettrodo e
costruisce un filtro con peso 1 sul canale e
`-1/numero_vicini` sui vicini.

La matrice finale viene trasposta per essere
moltiplicata a destra di un segnale campioni × canali.
Il perché del laplaciano è descrivere quanto un
elettrodo differisce dal suo intorno, attenuando
componenti spazialmente diffuse. È diverso dal CAR,
che usa una media globale dei canali, e non coincide
automaticamente con un laplaciano geometrico basato
sulle distanze reali del casco.

La geometria è quella della griglia fornita: usarla
su elettrodi ordinati diversamente cambierebbe il
significato del filtro. Il file tenta anche di
gestire layout numerati riordinando la matrice;
la corrispondenza degli indici grafici va verificata
per layout non binari. Non offre un preset specifico
per i 64 canali di questo studio. Un eventuale
`outfile` attiva l'esportazione MatrixMarket tramite
`save2mm`, funzione esterna non inclusa nei file `.m`
censiti. Il ramo di esportazione non è necessario
per il solo uso della matrice in memoria.

<a id="m32"></a>

### M32. trigg.m — segmentazione rispetto agli eventi

**Sorgente:** [trigg.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/trigg.m).
Riceve un continuo campioni × canali, indici trigger,
offset `pre` e `post` in **campioni**, più un eventuale
gap. Ogni epoca include entrambi gli estremi e ha
`post-pre+1` campioni. Se l'epoca esce dal continuo,
aggiunge NaN prima o dopo; può aggiungere anche gap
di NaN fra trial nell'output concatenato.

Restituisce una matrice canali × campioni concatenati
e `sz=[canali,campioni_per_trial,trial]`, che consente
di ricostruire l'array tridimensionale con `reshape`.
Il perché è centralizzare una convenzione di epocatura
riutilizzata da molti stimatori e mantenere esplicita
la mancanza di dati ai bordi, anziché sostituirli
silenziosamente con segnale valido.

Non converte secondi in campioni: lo fanno i chiamanti.
Arrotonda `post` ma non uniformemente tutti gli altri
argomenti, che devono essere indici utilizzabili.
L'inserimento di NaN è una scelta di rappresentazione,
non una correzione del segnale: filtri e medie dei
chiamanti possono propagarli. Questa funzione non
controlla che classi, trigger e trial provengano
dalla stessa acquisizione.

<a id="m33"></a>

### M33. sort_events.m — eventi GDF ordinati e con durata

**Sorgente:** [sort_events.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/sort_events.m).
Se gli eventi sono già in modalità 3, ordina insieme
posizione, codice, canale e durata. Se sono in
modalità 1, abbina eventi di inizio ai corrispondenti
codici con bit `0x8000` per gli offset, calcola le
durate, rimuove gli eventi di fine e restituisce
una struttura in modalità 3.

Il perché è uniformare due codifiche dell'evento:
un'unica riga con durata rende più semplici controlli
di sovrapposizione e selezione degli artefatti.
Campioni e unità restano quelli dell'header GDF.
Il file non tratta i marker XDF 1–5 come eventi di
questa convenzione e non è chiamato da M01.

Se mancano tutti gli offset di un codice, assegna
durata zero; se ne esiste un numero non coerente,
genera errore. L'abbinamento usa l'ordine degli
onset e offset dello stesso codice, senza risolvere
esplicitamente eventi annidati o durate negative.
Un evento ordinato non è quindi necessariamente
semanticamente corretto.

<a id="m34"></a>

### M34. select_artifacts.m — annotazioni di artefatto GDF

**Sorgente:** [select_artifacts.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/select_artifacts.m).
Usa codice 768 per ricostruire gli intervalli di
trial e codici 257–266 come annotazioni di artefatto.
Per ciascun canale crea una traccia di occupazione
degli intervalli mediante incrementi, decrementi e
somma cumulativa. Marca il trial se il suo intervallo
interseca un artefatto; il canale zero rappresenta
un'annotazione applicabile a tutti i canali.

Restituisce una maschera per trial e una matrice
finale trial × canali. Il perché è propagare
annotazioni manuali registrate nel GDF a una
procedura automatica di esclusione, senza rifare
ogni volta la selezione visiva.

Non rileva artefatti dall'ampiezza del segnale,
non esegue ICA e non implementa la soglia ±100
del ramo EEG di M02. Nel caso di annotazioni
solo globali replica esplicitamente a **18 canali**,
assunzione specifica non adatta automaticamente
al casco a 64 canali. La matrice temporale densa
può essere molto grande; durate nulle, annotazioni
sovrapposte e indici fuori registrazione richiedono
verifica. Il file è parte del supporto GDF, non
una prova di screening applicato ai MAT dei fonemi.

<a id="m35"></a>

### M35. prepareData.m — modello d'uso del toolbox

**Sorgente:** [prepareData.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/prepareData.m).
È dichiarato esplicitamente come template: legge
`*.gdf` tramite `sload`, seleziona canali e classi,
sostituisce NaN con zero e mostra tre percorsi:
ERDS, media/varianza e rappresentazione combinata.
I parametri sono esempi modificabili, con passo
temporale 50 ms, metodo BP, riferimento classic
e trasformazione Box-Cox con lambda 1.

Il perché è fornire una base di chiamate pronta
da adattare, non definire un esperimento completo.
Le baseline scelte, per esempio 0,25–0,75 s,
sono relative al trigger dell'esempio e non
costituiscono una prescrizione di baseline
prestimolo per i fonemi. Sostituire NaN con zero
permette ai filtri di proseguire ma introduce
una decisione sui dati mancanti, non un recupero
dei campioni originali.

Richiede BioSig o altra implementazione compatibile
di `sload` e dati GDF che non sono quelli XDF del
progetto. I parametri `channels=0` e `classes=[1]`
appartengono alla semantica di queste interfacce.
Le opzioni passate al ramo BP ereditano i limiti
descritti in M15–M16; cambiare template non prova
che i risultati già disponibili siano stati
calcolati con la nuova configurazione.

<a id="m36"></a>

### M36. scriptERDS.m — esempio mano/piede con split temporale

**Sorgente:** [scriptERDS.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/scriptERDS.m).
Legge GDF da `../raw_eeg/` tramite `gdf_multiread`,
seleziona 13 canali ed eventi 770 e 771. Conserva
circa i primi due terzi degli eventi di ciascuna
classe nel training e il resto nel test. È una
divisione in ordine di apparizione, senza shuffle;
non è la CV a cinque fold dei classificatori
dei fonemi.

Sostituisce NaN con numeri casuali piccolissimi,
progetta un filtro IIR con passband 4–40 Hz e
costruisce tre derivazioni spaziali: canale centrale
meno un quarto di ciascuno dei quattro vicini,
intese come C3, Cz e C4. Il perché è isolare
attività sensori-motoria locale e confrontare
le mappe fra condizioni motorie e porzioni
distinte dell'acquisizione.

Richiede mappe da −3 a +7 s, centri 4–30 Hz,
baseline −2,5…−0,5 s e bootstrap; disegna mappe
mano/piede e differenze per training e test.
Il valore `alpha=0.01` passato non è rispettato
dal ramo bootstrap BP locale M16, che usa 0,05:
il titolo non certifica il livello effettivo.

L'orientamento è campioni × canali; la chiamata
`filter(hF,s,2)` merita una verifica specifica
della firma del filtro usato, perché un'eventuale
dimensione 2 filtrerebbe i canali anziché il tempo.
La sostituzione casuale dei NaN non ha seme e
non conserva informazione sulle lacune. Reader,
cartella raw e ordine del montage appartengono
all'esempio e non sono forniti come pipeline
pronta per queste registrazioni dei fonemi.

<a id="m37"></a>

### M37. scriptERDS_new.m — variante a tre classi motorie

**Sorgente:** [scriptERDS_new.m](../data/Recordings/Processing/ERDS_maps/ERDS_maps/scriptERDS_new.m).
Estende M36 agli eventi 770, 771 e 769,
interpretati nei titoli come mano destra, piede
e mano sinistra. Prepara inizialmente uno split
ai due terzi, ma alle righe 35–36 **sovrascrive**
`TrainTrig` e `TrainCL` con tutti gli eventi.
Il test e i suoi grafici sono commentati:
l'analisi attiva non mantiene uno split
training/test, anche se i titoli usano «Train».

Restringe il filtro preliminare a 8–30 Hz e
la mappa ai centri 8–30 Hz, usa trial
−3…+5 s e baseline −2,5…−0,5 s. La matrice
spaziale è adattata a un diverso ordine dei
13 canali, sempre per tre derivazioni locali.
Il perché plausibile è concentrare l'esplorazione
sulle bande sensori-motorie mu/beta; non è
documentata una selezione quantitativa che
dimostri ottimalità di questi parametri.

Restano i limiti dell'importazione GDF, del
rimpiazzo casuale dei NaN e della firma
`filter(h,sig,2)`. Il valore alpha 0,05 coincide
con quello fisso effettivo di M16, ma questo
non elimina l'incoerenza generale dell'interfaccia.
Questa variante illustra un'analisi esplorativa
di tre condizioni, non un classificatore
verificato su dati indipendenti.

<a id="m38"></a>

### M38. pop_viewprops.m — panoramica di canali e componenti ICA

**Sorgente:** [pop_viewprops.m](../data/Recordings/Processing/pop_viewprops.m),
funzione principale righe 44–252. Riceve una struttura
EEGLAB `EEG`, il tipo di oggetto da vedere e indici
di canali o componenti. Se gli argomenti sono
incompleti apre un'interfaccia di scelta. Mostra
topografie dei componenti o posizioni dei canali
e pulsanti che aprono M39. Divide insiemi grandi
in figure da al massimo 35 oggetti.

Se trova classificazioni in `EEG.etc.ic_classification`,
mostra classe più probabile e percentuale, preferendo
ICLabel quando presente. Il perché è facilitare
il controllo visivo di componenti plausibilmente
cerebrali, oculari o muscolari. **Non esegue ICA
e non lancia il classificatore ICLabel**: legge
risultati che devono esistere già nella struttura.

Gli helper locali `inputdlg3`, `hlp_tostring` e
le funzioni di serializzazione costruiscono
dialoghi e la stringa di comando riproducibile
`com`. Trattano numeri, stringhe, celle, strutture
ed espressioni; non elaborano nuovi segnali.
Il numero elevato di righe riflette soprattutto
interfaccia e supporto della cronologia EEGLAB,
non un algoritmo scientifico più lungo.

Le dipendenze includono topografie, definizioni
e GUI EEGLAB. La presenza di questo file non
documenta quali componenti siano stati rimossi
prima di generare `DATAicaclean`. La funzione
non è chiamata dal flusso attivo di M01 o M02.

<a id="m39"></a>

### M39. pop_prop_extended.m — ispezione approfondita di un oggetto

**Sorgente:** [pop_prop_extended.m](../data/Recordings/Processing/pop_prop_extended.m).
Mostra per un canale o componente: posizione o
topografia, attività scorrevole con eventi,
ERP image, spettro tramite `spectopo` ed
eventuali probabilità di classificazione ICA.
Se nella struttura sono già presenti risultati
DIPFIT, può disegnare posizione dei dipoli e
varianza residua; non stima qui un nuovo modello
di dipolo.

Per i componenti usa `EEG.icaact` se disponibile,
altrimenti richiede l'attività tramite EEGLAB.
Stima anche la quota di varianza dei dati
spiegata dalla proiezione del componente, usando
al massimo 100.000 campioni scelti casualmente.
Il perché è integrare indizi spaziali, spettrali
e temporali nella valutazione di un artefatto:
una sola topografia può essere ambigua.

Con handle appropriati offre pulsanti ACCEPT/
REJECT che aggiornano `EEG.reject.gcompreject`.
Questa marcatura è distinta dalla sottrazione
effettiva del componente dai dati. Nella
modalità normalmente richiamata da M38,
`winhandle=NaN`, la funzione serve alla sola
ispezione. Gli helper `get_era_limits`,
`orderofmag` e `inputdlg3` curano limiti degli
assi e dialoghi, non selezione scientifica.

Richiede EEGLAB, Signal Processing Toolbox
per le funzioni spettrali e DIPFIT per i
pannelli opzionali dei dipoli. Non imposta
un seme per il sottocampionamento casuale.
Sono presenti assunzioni da verificare nei
casi limite: indice componente confrontato
con numero di canali, conversioni diverse
fra secondi e millisecondi nei pannelli,
scale arrotondate e gestione di dati piccoli.
Il file non basta a ricostruire la procedura
ICA che ha prodotto i MAT mancanti.

<a id="m40"></a>

### M40. scrollplot.m — serie temporale navigabile

**Sorgente:** [scrollplot.m](../data/Recordings/Processing/scrollplot.m).
Riceve tempi, dati, durata visibile e possibili
eventi, più handle di figura, asse e slider.
Organizza una serie continua o un insieme di
epoche, disegna solo la finestra corrente e
memorizza lo stato nel `UserData` dello slider.
Le callback locali aggiornano curva, eventi,
confini di epoca, limiti e visibilità.

Il perché è ispezionare registrazioni lunghe
senza comprimere tutto il segnale in una
sola immagine. Con le frecce si modifica la
scala verticale o l'ampiezza della finestra;
gli eventi hanno colori differenziati per
tipo. I dati vengono convertiti a `single`
per la visualizzazione: non si tratta di
un nuovo file filtrato o di un risultato
salvato dell'analisi.

La formula della frequenza usa un fattore
1.000 e assume quindi che `times` sia in
millisecondi, come usualmente `EEG.times`;
`t_window` è invece in secondi. Tempi in
secondi darebbero una scala errata. Nel
ramo senza `hparent`, riga 24, la figura
creata è assegnata a `haxis` invece di
inizializzare `hparent`: l'uso autonomo
senza handle merita correzione/verifica.
M39 passa gli handle esplicitamente e
non dipende da quel default. La funzione
non modifica criteri di esclusione o
etichette dei trial.

<a id="m41"></a>

### M41. subtightplot.m — controllo di margini e spazi

**Sorgente:** [subtightplot.m](../data/Recordings/Processing/subtightplot.m).
È un wrapper grafico: riceve righe, colonne,
posizioni, gap e margini, calcola un
rettangolo in coordinate normalizzate
e crea il subplot in quella posizione.
Se `p` contiene più posizioni può generare
un pannello che occupa più celle.

Il perché è sfruttare meglio lo spazio
quando si disegnano decine di canali,
come nelle mappe ERDS di M02. La conversione
con `ind2sub([n,m],p)` gestisce la differenza
fra ordine delle posizioni dei subplot
e indicizzazione per colonne di MATLAB.
La funzione restituisce un handle e non
trasforma segnali o risultati statistici.

Un gap molto piccolo può sovrapporre
titoli ed etichette. Il default di
`marg_w`, riga 26, controlla `nargin<5`
anziché `<6`: con cinque argomenti e
margine orizzontale omesso può leggere
un argomento non definito. Le chiamate
del progetto che forniscono tutti i
margini non usano quel ramo. È un
difetto di interfaccia separato dalla
validità scientifica delle mappe.

### 2.42 Scelte trasversali da tenere distinte

| Scelta o comportamento | Motivazione tecnica | Condizione per interpretarlo correttamente |
| --- | --- | --- |
| Envelope RMS EMG | Descrivere intensità delle contrazioni con poche feature. | Non attribuire all'envelope proprietà della forma d'onda oscillante originale. |
| MRCP a 16 Hz | Limitare la dimensionalità di segnali passa-basso a 5 Hz. | Conservare allineamento, unità e convenzione del tempo del campione. |
| Log-potenze EEG | Riassumere distribuzione spettrale e comprimere la dinamica. | Specificare bande, finestra, algoritmo e gestione delle potenze nulle. |
| QIS nella LDA | Stabilizzare la matrice usata dal discriminante. | Dichiarare la chiamata non centrata `QIS(X_k,0)`; non presumere equivalenza con altre LDA. |
| Massimo della curva CV | Trovare quando il segnale appare più informativo. | Separare scelta del tempo e valutazione finale su dati indipendenti. |
| Early fusion | Cercare complementarità EEG–EMG. | Stessi trial, stessa origine temporale e stessi split fra confronti. |
| Bootstrap ERDS | Descrivere incertezza fra trial. | Verificare alpha effettivo e distinguere intervalli puntuali da inferenza sull'intera mappa. |
| Maschere e soglie | Ridurre il peso di artefatti e regioni poco estese. | Conservare provenienza ed esclusioni; una scelta grafica non sostituisce un test. |

Queste sono spiegazioni e verifiche proposte, non nuove decisioni
scientifiche accettate per l'implementazione Python. Nessun risultato
di classificazione è stato ottenuto producendo questo documento.

### 2.43 Copertura, verifiche e limiti del report

Sono stati letti i 41 sorgenti MATLAB, confrontati con le note originali,
la wiki e la sezione di riproducibilità dell'[audit esistente](data_report.md).
Il censimento corrente coincide con i 41 file e i 363.035 byte già
indicati dall'audit. Sono stati ricontrollati conteggi, funzioni principali,
riferimenti locali, hash e semplici conseguenze algebriche o di indicizzazione;
non sono stati ricalcolati gli 11 GB di segnali.

È stato tentato l'avvio di MATLAB R2026a per un'analisi `checkcode`
senza eseguire gli script del progetto. Il primo avvio non poteva
scrivere la cartella delle preferenze; con preferenze locali, MATLAB
si è fermato sull'errore **MathWorks services 5202**. Pertanto il
controllo automatico MATLAB **non è stato eseguito** e non si dichiara
una certificazione del parser, dei toolbox o del comportamento runtime.
Le indicazioni su errori e incongruenze sono osservazioni statiche;
il loro impatto quantitativo sulle prestazioni richiede nuovi esperimenti.

Gli originali sono conservati. Il report e l'inventario sono artefatti
derivati; il codice MATLAB non è stato corretto né eseguito. I MEX
sono menzionati come dipendenze distribuite e non sono stati lanciati
o verificati internamente. Le pagine ufficiali MathWorks sono state
usate per verificare semantica di `butter`, `filtfilt` e `bandpower`;
non attestano che la configurazione originale sia scientificamente ottimale.

Per proseguire la lettura del progetto: [fonte MATLAB nella wiki](../wiki/sources/codice-matlab.md),
[preprocessing e feature](../wiki/concepts/preprocessing-e-feature.md),
[allineamento dei trial](../wiki/concepts/allineamento-trial.md) e
[questioni aperte](../wiki/project/questioni-aperte.md).
