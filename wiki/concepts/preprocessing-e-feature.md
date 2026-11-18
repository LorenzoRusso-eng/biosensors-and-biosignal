---
type: concept
updated: 2026-11-18
status: active
---

# Preprocessing e feature

Questa pagina mette in relazione la pipeline descritta dalla consegna, le
rappresentazioni disponibili e la sua riproduzione Python dagli XDF.
[Stato della riproduzione](../project/stato-e-roadmap.md).

## Implementazione Python dei §§6–7

Il primo script produce epoche con riferimento al cue oppure all'onset fEMG.
Il preprocessing include Butterworth, notch, ricampionamento EEG a 256 Hz,
ICA Picard in modalità extended Infomax con ICLabel, envelope fEMG RMS di 100 ms, screening e
normalizzazione. L'EEG è trattato in volt alla lettura e in µV allo screening.
[Script](../../preprocessing/main.py), [evidenza sulle unità](protocollo-e-segnali.md).

Il secondo script usa MRCP a 16 Hz, media/massimo/slope/varianza fEMG e
bandpower assoluta a cinque bande secondo la tabella 7.1 (gamma fino a 70 Hz).
I parametri scelti per completare la descrizione sono documentati con i comandi
di avvio. [Feature Python](../../classification/features.py), [scelte](../../README.md#riprodurre-la-baseline-del-problema).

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

## Feature baseline

- **fEMG:** media, massimo, slope e varianza dell'envelope per canale e finestra.
  Nel codice `FeatureSlope` è ultimo campione meno primo campione, senza
  divisione per il tempo: documentare la formula se la si riproduce.
- **EEG MRCP:** campioni temporali nella finestra di analisi.
- **EEG bandpower:** potenze delle bande, con trasformazioni da dichiarare;
  nel classificatore combinato è usato `log10` della potenza assoluta.
- **Early fusion:** concatenazione delle feature fEMG e bandpower EEG, senza
  MRCP nella baseline della consegna.

La tabella 7.1 della consegna e la baseline Python usano theta 4-7 e alpha
8-12 Hz. Le funzioni MATLAB lette usano 4-8 e 8-13 Hz, con gamma 30-70 Hz.
[Q06](../project/questioni-aperte.md).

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
- [Audit](../sources/audit-dati.md): Struttura delle epoche MATLAB; Qualità numerica e temporale; Codice fornito e riproducibilità.
- [README](../../README.md): scelte di filtri, ICA, unità, feature e normalizzazione della baseline Python.
