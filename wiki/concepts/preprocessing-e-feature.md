---
type: concept
updated: 2026-12-08
status: active
---

# Preprocessing e feature

Questa pagina mette in relazione la pipeline descritta dalla consegna, le
rappresentazioni disponibili e le epoche della baseline Python storica.
[Stato della riproduzione](../project/stato-e-roadmap.md).

## Provenienza e uso delle epoche Python

Il preprocessing storico ha prodotto epoche con riferimento al cue o all'onset
fEMG. Ha applicato Butterworth, notch, ricampionamento EEG a 256 Hz, ICA Picard
in modalità extended Infomax con ICLabel, envelope fEMG RMS di 100 ms, screening
e normalizzazione. Ha trattato l'EEG in volt alla lettura e in µV allo screening.
[Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python),
[evidenza sulle unità](protocollo-e-segnali.md).

La classificazione storica sugli `.npz` usava la tabella 7.1 per le bande,
passa-banda sull'epoca, slope per secondo e varianza con divisore N.
La classificazione corrente usa epoche al cue e adotta le formule dei
sorgenti MATLAB. [Formule e scelte](../../README.md#scelte-della-classificazione-e-delle-figure),
[codice](../../code/features.py).

## Pipeline di riferimento

| Modalità | Descrizione della consegna, pp. 4-6 | Limiti della riproduzione locale |
| --- | --- | --- |
| EEG | Butterworth ordine 4, 0,5-70 Hz; notch 50 Hz e armoniche; antialias, ricampionamento a 256 Hz; ICA. | Lo script carica `DATAicaclean*.mat`, assenti: il testo non certifica quali componenti siano stati rimossi dai MAT. |
| MRCP | Passa-basso 5 Hz, poi ricampionamento. | Il codice usa 16 Hz; CAR e varianti `_mo` non hanno identica disponibilità. |
| fEMG | Butterworth ordine 4, 20-400 Hz; notch; envelope RMS di 100 ms; outlier e normalizzazione. | Per Sub1 a 512 Hz il codice usa passa-alto 20 Hz, non passa-banda fino a 400 Hz. |
| Qualità | EEG ±100 µV; screening EMG skewness <1 e picchi oltre 9 IQR dalla mediana. | Lo screening dei canali EMG è commentato nel codice aggregato; i criteri descritti non provano che ogni passo sia stato applicato ai file. |

Fonti: [consegna](../sources/consegna-esame.md),
[codice](../sources/codice-matlab.md) e [audit](../sources/audit-dati.md).

### Descrizione ripetibile e identità con la pulizia originale

La [consegna](../sources/consegna-esame.md), §6.1, p. 4, consente di
reimplementare il protocollo generale EEG, inclusa una nuova ICA dagli XDF.
Specifica rifiuto automatico di componenti oculari, muscolari e da canali
rumorosi con procedure EEGLAB, più ispezione delle componenti muscolari
nelle regioni temporali. Non elenca però i criteri e le soglie di rifiuto,
né algoritmo e parametri ICA o componenti escluse per registrazione.
Perciò l'identità numerica con l'EEG pulito originale non è certificabile
con le sole fonti presenti. Questo limite non rende impossibile ripetere
una pulizia coerente con il testo; le scelte aggiuntive vanno dichiarate.

Per il movement onset, il §6.3, p. 5, dà già finestra di ricerca e soglia
relativa: circa ±0,5 s dal cue e primo superamento del 20% del massimo EMG.
L'incompletezza dello script non implica assenza di un metodo nel testo;
vedi la distinzione fra regola descritta e dettagli da fissare
nell'[allineamento](allineamento-trial.md).

La [lettura completa MATLAB](../../reports/report_codice_matlab.md), schede
M01 e M12, precisa la semantica effettiva: `butter(4,[20 400],...)` con
frequenze normalizzate produce un passa-banda di ordine 8; `filtfilt` ne
applica la risposta in entrambe le direzioni. È un preprocessing offline,
non causale. Questo non riscrive l'ordine 4 riportato dalla consegna nella
tabella, ma distingue parametro del progetto del filtro e risposta applicata.

La riproduzione dello screening EEG dell'audit usa CAR sui canali diversi da
GND e la soglia ±100 nelle unità memorizzate, interpretate dal codice come µV.
È un controllo descrittivo: nessun trial è stato rimosso dai sorgenti.

Una verifica esplorativa su Sub1 e Sub3–Sub9 ha applicato lo stesso screening
all'intervallo comune della fusione da −2 a +2 s dal cue. In 124 dei 198 trial
EEG scartati, i superamenti cadono tutti fuori da quell'intervallo. Il numero
di coppie che soddisfano entrambi i criteri di qualità sale da 1.586 a 1.704.
[Conteggi e metodo](../log.md#2026-12-05-query--screening-eeg-nei-quattro-secondi-comuni-al-cue).

### Replica degli inviluppi fEMG dagli XDF

La verifica del 19 novembre 2026 ricostruisce gli inviluppi con Python 3.12,
pyxdf 1.18.0 e SciPy 1.18.1. Gli ingressi sono lo stream `UB-2009.07.07`
e i cue `Stringstream` di ogni XDF. I MAT servono come riferimento del
confronto. [Importatore MATLAB](../../matlab%20code/load_xdf-1.11/load_xdf.m),
[audit dei blocchi](../../reports/data_report.md#disponibilità-per-soggetto).

1. Sincronizzare gli orologi LSL, regolarizzare i timestamp e associare ogni
   cue al campione fEMG più vicino. Filtrare l'intero blocco a 2.400 Hz con
   `butter(4,[20 400],...)` e `filtfilt`; per Sub1 a 512 Hz usare il
   passa-alto a 20 Hz. Applicare i notch Butterworth di ordine 2 con bordi
   ±1 Hz alle armoniche di 50 Hz, fino a 1.150 Hz o a 200 Hz per Sub1.
   [Filtraggio e marker](../../matlab%20code/gtec_pipeline_eeg.m),
   [notch](../../matlab%20code/remove50.m).
2. Sottrarre la media continua di ciascun canale e calcolare l'RMS con
   `floor(0.1*Fs)` campioni. La convoluzione dei quadrati con pesi uniformi
   si ritaglia a partire dall'indice da zero `floor(wl/2)` della convoluzione
   completa, con `wl` pari alla lunghezza della finestra. A 2.400 Hz ogni
   finestra include 119 campioni prima del centro e 120 dopo; a 512 Hz ne
   include 25 per lato. [RMS](https://www.mathworks.com/help/signal/ref/envelope.html),
   [centratura della convoluzione](https://www.mathworks.com/help/matlab/ref/conv.html).
3. Nella finestra cue ±0,5 s normalizzare ciascun inviluppo per il suo
   massimo, fare la media degli otto canali e applicare `smooth` con
   span `Fs*0.0125`, ridotto alla lunghezza dispari inferiore. Riprendere
   letteralmente `0.2*peak_i` nel calcolo commentato di `onset`, usando
   gli indici da uno, ed estrarre ±2 s inclusivi dal centro
   `inds(j)+onset-Fs/2`. Le righe attive 140-141 centrano le epoche al cue.
   [Estrazione, righe 130-141](../../matlab%20code/gtec_pipeline_eeg.m),
   [estremi di `smooth`](https://www.mathworks.com/help/curvefit/smooth.html).
4. Con i picchi delle epoche ancora in µV, calcolare la soglia mediana +
   9 × IQR per fonema e canale nel singolo blocco. Rimuovere un trial se
   almeno un canale supera la soglia. Per ciascuna delle due versioni,
   dividere per il massimo di ciascun canale sui trial della versione e
   sottrarre a ogni epoca e canale il suo minimo temporale.
   [Selezione e normalizzazione, righe 155-217](../../matlab%20code/gtec_pipeline_eeg.m).

Il confronto copre i 14 blocchi con XDF fEMG e MAT di riferimento, per
Sub1 e Sub3–Sub9. Coincidono l'ordine dei trial, i centri e la maschera
degli outlier in tutti i blocchi. Le etichette raw concordano con la
coda corrispondente di `markers` e con `mark` dopo la selezione. Nei due
blocchi di Sub3 il confronto include tutti i trial salvati nel MAT.
[Allineamento ed etichette](allineamento-trial.md#coppie-nella-classificazione-dai-mat).

| Array | Epoche confrontate | Scarto assoluto massimo sugli inviluppi adimensionali |
| --- | ---: | ---: |
| `MATclass_env` | 2.100 | 1,09 × 10⁻⁹ |
| `MATclass_envrm` | 1.807 | 1,74 × 10⁻⁹ |

Il confronto dimostra una replica numerica dei MAT per quei blocchi.
L'avvio di MATLAB in questo ambiente restituisce l'errore 5202. Per Sub2
manca l'XDF del blocco 1, origine del MAT EMG, mentre lo stream EMG del
blocco 2 è vuoto. Per Sub10 entrambi gli XDF sono disponibili e i MAT di
riferimento sono assenti. [Disponibilità dei dati](../../reports/data_report.md#disponibilità-per-soggetto).

## Estrazione fEMG in MATLAB

Lo [script del progetto](../../code/EMG_preproc.m) legge `block1.xdf` e
`block2.xdf` da `data/SubN/` per Sub1 e Sub3–Sub9 e usa i blocchi con fEMG
disponibile. La frequenza di campionamento è 512 Hz per Sub1 e 2.400 Hz per gli
altri. Lo script associa ogni cue al campione fEMG più vicino, estrae ±2 s
inclusivi e normalizza segnale filtrato e inviluppo RMS per canale e blocco.
Conserva tutti i cue dei blocchi elaborati.

`preproc` concatena le epoche lungo l'asse dei trial e salva
`EMG_preproc.mat` in `data/SubN/`. `markers` e `trial_blocks`
seguono l'ordine delle epoche. `Fs` è espressa in Hz. Segnale e inviluppo
salvati sono adimensionali. [Comando di avvio](../../README.md#estrarre-le-epoche-femg-in-matlab).

L'esecuzione del 24 novembre con MATLAB R2026a ha generato otto MAT e
2.100 epoche al cue, prima del taglio di Sub3 e della pulizia IQR. Sono state
verificate le dimensioni, le frequenze di campionamento e la corrispondenza dei
marker con il MAT EEG di ogni soggetto. [Registro dell'esecuzione](../log.md#2026-11-24-ingest--preprocessing-femg-in-matlab).

### Pulizia IQR dopo il preprocessing

Con `--exclude-trials`, Python applica il passaggio di `combine_data2.m` ai
picchi di `MATclass_env` già normalizzati, dopo il taglio temporale di Sub3.
La soglia mediana + 9 × IQR usa insieme i blocchi disponibili del soggetto
e si calcola per fonema e canale. Il rifiuto è unilaterale. Basta che il
picco di un canale superi la soglia per scartare il trial fEMG.
[Regola MATLAB](../../matlab%20code/combine_data2.m),
[`_keep_emg_by_iqr`](../../code/mat_data.py).

La soglia usa le etichette prima dei fold. Le accuracy descrivono le epoche
selezionate con le classi note. [Abbinamento dopo il filtro](allineamento-trial.md#epoche-femg-con-pulizia-iqr).

### Scarto dei trial dopo normalizzazione e signed log

Su Sub1 e Sub3–Sub9, lo z-score temporale per canale e trial ha ridotto gli
scarti IQR fEMG da 257 a 0 su 2.017 epoche. Il signed log da solo li ha
portati a 220. Aggiunto dopo lo z-score, ha prodotto la stessa maschera dello
z-score da solo. Riportando i limiti fisici di ±100 µV nella scala
trasformata per ciascun trial EEG, si ritrovano gli stessi 198 scarti EEG
su 2.167 epoche. Le coppie scartate passano da 431 a 195, con 236 coppie
recuperate. Il picco fEMG dopo lo z-score è misurato in unità di deviazione
standard del proprio trial.
[Metodo e conteggi per soggetto](../log.md#2026-12-08-query--scarto-dei-trial-dopo-normalizzazione-e-signed-log).

## Feature baseline

- **fEMG:** media, massimo, slope e varianza dell'envelope per canale e finestra.
  Nel codice `FeatureSlope` è ultimo campione meno primo campione, senza
  divisione per il tempo: documentare la formula se la si riproduce.
- **EEG bandpower:** potenze delle bande, con trasformazioni da dichiarare;
  nel classificatore combinato è usato `log10` della potenza assoluta.
- **Early fusion:** concatenazione delle feature fEMG e della bandpower EEG.

La tabella 7.1 della consegna usa theta 4–7 e alpha 8–12 Hz. Il porting usa
le bande MATLAB 0,5–4, 4–8, 8–13, 13–30 e 30–70 Hz. In Python la potenza
per canale si ottiene dal periodogramma monolatero di Hamming, con DFT lunga
quanto la finestra. L'integrale somma la densità fra i bin più vicini ai
limiti e la moltiplica per `Fs/N` prima di applicare `log10`.
La varianza fEMG usa il divisore `N−1`, dove `N` include entrambi gli estremi
di `n-win:n`. Le finestre si ritagliano sul secondo asse delle epoche
`canali × campioni × trial`.
[Q06](../project/questioni-aperte.md), [feature](../../code/features.py),
[MathWorks, `bandpower`](https://www.mathworks.com/help/signal/ref/bandpower.html).

Il sorgente di `bandpower` in MATLAB R2026a parte dall'ultimo bin con
`f ≤ fMin` e arriva al primo con `f ≥ fMax`. Con gli stessi
campioni, la log-potenza può quindi variare in base alla griglia. A 256 Hz
con 129 campioni la banda 0,5–4 Hz arriva a 3,969 Hz in Python e a
5,953 Hz nella regola del sorgente MATLAB. `errstate(divide="ignore")`
gestisce l'avviso di NumPy su `log10(0)`. Entrambi i logaritmi danno
`−Inf` per potenza zero. [Registro del confronto](../log.md#2026-11-27-query--estremi-delle-bande-nella-bandpower).

Il caricatore usa `MATclass_env` e i marker corrispondenti dei MAT generati
da `EMG_preproc.m` per la fusione. Il codice distribuito
`combine_data2.m` effettua anche selezione
e riscalatura prima di invocare il classificatore. Il confronto fra le
estrazioni richiede le stesse epoche, ampiezze, frequenze e ordine in ingresso.
[Mappa delle funzioni](../../README.md#scelte-della-classificazione-e-delle-figure).

## Vincoli dei dati già elaborati

I MAT EMG contengono envelope normalizzati, non il segnale oscillatorio originale.
Feature come zero crossing della forma d'onda o potenza in banda dell'EMG
originale richiedono gli XDF; applicarle all'envelope cambierebbe il significato
della misura. Le ampiezze normalizzate non vanno riportate in µV.

La normalizzazione per canale letta nel codice usa trial dell'intero insieme
prima degli split. I MAT incorporano questa scelta e non consentono di ottenere
una normalizzazione stimata sul solo training senza risalire ai dati precedenti.
Il limite va dichiarato nella [validazione](validazione.md).

La pipeline sottrae inoltre il minimo temporale di ogni epoca dell'envelope
(`gtec_pipeline_eeg.m`, righe 216-217). Non è un minimo unico del canale:
modifica il livello di base di ogni trial e usa tutta la sua epoca, anche
campioni successivi a un'eventuale finestra precoce. I rifiuti EMG basati su
mediana + 9 IQR vengono stimati per classe prima dei fold. Queste osservazioni
statiche non misurano l'entità del loro effetto sulle prestazioni.

Le implementazioni non calcolano tutte una curva completa: la bandpower
`classifydata_bp2.m` fissa `n=round(3.74*Fs)`, mentre la fusione usa `t`
fornito dal chiamante. `win` è in campioni per i classificatori singoli e
in secondi nella fusione. Fonti: [report, M03-M06](../../reports/report_codice_matlab.md).

Prima della fusione fissare identità del trial, riferimento temporale, finestra
comune e gestione delle esclusioni; vedi [allineamento](allineamento-trial.md).
Non assumere che l'indice di un campione corrisponda allo stesso tempo in
rappresentazioni con Fs o inizio epoca diversi.

## Fonti

- [Consegna](../sources/consegna-esame.md): §§6-7, tabella 7.1 e §7.3.
- [Codice](../sources/codice-matlab.md): estrazione, filtri, `FeatureSlope`, bandpower e normalizzazione.
- [Script fEMG](../../code/EMG_preproc.m), funzioni `preproc` e `preproc_block`.
- [Audit](../sources/audit-dati.md): Struttura delle epoche MATLAB; Qualità numerica e temporale; Codice fornito e riproducibilità.
- [README](../../README.md): scelte di filtri, ICA, unità, feature e normalizzazione della baseline Python.
