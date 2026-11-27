---
type: project
updated: 2026-11-27
status: active
---

# Questioni aperte

Le questioni seguenti raccolgono le lacune delle fonti e i riscontri della
replica Python. I dettagli di pairing sono nella pagina
[allineamento dei trial](../concepts/allineamento-trial.md); lo stato del codice
è nella [roadmap](stato-e-roadmap.md).

## Q01 - Provenienza e pairing Sub2/Sub4

**Evidenza:** gli stream EMG vuoti, i confronti dei marker e le selezioni MATLAB
non coincidono. Per Sub2 manca anche lo XDF del primo blocco.
**Impatto:** fusione o attribuzione delle etichette potenzialmente errata.
**Chiusura:** mappa trial-epoca verificata con provenienza e timestamp, oppure
esclusione motivata e registrata dei dati non ricostruibili.
**Epoche `.npz` della baseline:** includono EEG di Sub2/block2 ed EEG di
entrambi i blocchi di Sub4. L'fEMG di Sub4 proviene dal secondo blocco. Il
pairing usa i cue XDF.
**Classificazione dai MAT:** esclude Sub2. Per Sub4 associa l'fEMG
alle righe cue 151–300, prima di intersecare i trial conservati.
[Caricatore MAT](../../code/mat_data.py).
Fonti: [audit](../sources/audit-dati.md), [note](../sources/note-dataset.md),
[codice](../sources/codice-matlab.md).

## Q02 - Etichette EMG e outlier

**Evidenza:** sette `markers` sovradimensionati; `mark` ed `envrm` hanno uguale
lunghezza ma mancano gli ID originali dei trial rimossi.
**Impatto:** tagliare i vettori non dimostra un pairing corretto con EEG.
**Chiusura:** derivazione verificabile di etichette e maschere; mantenere distinti
studio EMG separato e fusione quando gli ID non sono recuperabili.
**Caricamento storico dei MAT distribuiti:** usava `env` e abbinava le
righe di acquisizione, verificando le etichette fEMG rispetto all'EEG.
Il confronto fra
`envrm` ed `env` documenta anche le righe ridotte conservate nella versione
distribuita. [Evidenza](../concepts/allineamento-trial.md#coppie-nella-classificazione-dai-mat).
Ricalcolare la soglia IQR su `env` salvato coincide con la maschera distribuita
soltanto per Sub6 quando calcolata per blocco. La selezione ricalcolata è
diversa per tutti e quattro con soglie per soggetto.
**Replica dagli XDF:** calcolando la soglia per blocco sui picchi prima
della normalizzazione si riproducono le maschere distribuite per tutti
i blocchi con riferimento e raw fEMG disponibili.
[Verifica del preprocessing](../concepts/preprocessing-e-feature.md#replica-degli-inviluppi-femg-dagli-xdf).
**MAT del progetto:** `EMG_preproc.m` registra blocco e marker di ogni
epoca. Python ricostruisce gli indici originali e applica il filtro sui
picchi già normalizzati per la
[fusione con IQR](../concepts/allineamento-trial.md#epoche-femg-con-pulizia-iqr).
Fonte: [audit, Etichette e allineamento](../sources/audit-dati.md).

## Q03 - Esclusione temporale di Sub3

**Evidenza:** nota sui primi 15 minuti di block1, a fronte del taglio di indici
EMG MATLAB 151-225 nel codice.
**Impatto:** numerosità e corrispondenze cambiano secondo l'interpretazione.
**Chiusura:** collegare gli eventi al tempo raw e documentare una maschera di
esclusione; non applicare il taglio per analogia.
**Epoche `.npz` della baseline:** per generarle, sono stati esclusi i primi
900 s dal primo campione EEG del primo blocco prima di filtrare ed estrarre
le epoche. [Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python).
**Classificazione dai MAT:** legge i cue di block1 e li associa alle prime
150 epoche prima dello screening. Il taglio a 900 s esclude i trial 1–83.
L'intero trial è escluso se l'inizio dell'epoca EEG a cue −3 s precede
il limite. Il fEMG al cue inizia a −2 s.
[Taglio e limiti](../concepts/allineamento-trial.md#coppie-nella-classificazione-dai-mat).
Fonti: [note](../sources/note-dataset.md), [audit](../sources/audit-dati.md).

## Q04 - Coorte e condizioni loud/silent

**Evidenza:** Sub0 è una prova, Sub10 non ha MAT, Sub1 ha un file silent da 30
trial; i marker 1-5 non codificano la condizione.
**Impatto:** il protocollo nominale non definisce il campione effettivo.
**Chiusura:** esplicitare inclusioni e condizioni con evidenza disponibile;
lasciare sconosciuta una condizione non documentata.
Fonti: [consegna](../sources/consegna-esame.md), [audit](../sources/audit-dati.md),
[note](../sources/note-dataset.md).

## Q05 - Intermedi e baseline MATLAB

**Evidenza:** intermedi ICA, split originali e funzione chiamata `classifydata2`
assenti; il codice non è eseguibile integralmente nello stato distribuito.
La consegna §6.1 descrive il protocollo generale ICA senza esplicitare criteri
e soglie di rifiuto. Il §6.3 fornisce invece la regola principale dell'onset
(circa ±0,5 s dal cue, primo superamento del 20% del massimo EMG), nonostante
il relativo codice sia incompleto. Queste descrizioni permettono una
reimplementazione dichiarando i dettagli aggiuntivi; la loro ripetibilità
metodologica va distinta dall'identità numerica con gli artefatti originali.
**Verifica fEMG:** per i blocchi disponibili il calcolo commentato con
`0.2*peak_i` consente di ricostruire i centri dei MAT distribuiti.
[Confronto dagli XDF](../concepts/preprocessing-e-feature.md#replica-degli-inviluppi-femg-dagli-xdf).
**Impatto:** non si può promettere una replica esatta dei risultati pubblicati
nella consegna con i soli file locali.
**Chiusura:** ottenere gli elementi mancanti oppure definire una baseline nuova
con differenze dichiarate, verifiche e partizioni salvate.
Fonti: [codice](../sources/codice-matlab.md), [audit](../sources/audit-dati.md),
[consegna](../sources/consegna-esame.md),
[allineamento](../concepts/allineamento-trial.md).

## Q06 - Definizione delle bande e delle feature

**Evidenza:** theta/alpha differiscono tra tabella del PDF e codice; slope è
implementata come differenza tra estremi senza divisione per la durata.
**Impatto:** feature con lo stesso nome possono avere formule e dimensioni diverse.
**Chiusura:** configurazione esplicita con bande, trasformazioni, formule,
canali, Fs e finestre della baseline scelta.
**Classificazione dai MAT:** adotta le bande dei sorgenti MATLAB, la slope
come differenza fra gli estremi e la varianza con divisore N−1.
[Configurazione](../../README.md#scelte-della-classificazione-e-delle-figure).

**Estremi della bandpower:** Python aggancia ciascun limite al bin più
vicino. Il sorgente di MATLAB R2026a parte dall'ultimo bin con
`f ≤ fMin` e arriva al primo con `f ≥ fMax`.
Le log-potenze possono differire anche su una PSD identica. Il confronto
di equivalenza richiede la stessa regola sui bin.
[Verifica](../log.md#2026-11-27-query--estremi-delle-bande-nella-bandpower).

Fonti: [preprocessing e feature](../concepts/preprocessing-e-feature.md),
[consegna](../sources/consegna-esame.md), [codice](../sources/codice-matlab.md).

## Q07 - Normalizzazione EMG e generalizzazione

**Evidenza:** normalizzazione nei MAT già effettuata con massimi sull'insieme
dei trial prima degli split; waveform originali non conservate nei MAT.
**Impatto:** limiti alla valutazione con parametri appresi solo sul training e
alle feature della forma d'onda.
**Chiusura:** scegliere tra ricostruzione dagli XDF e studio degli envelope con
limite dichiarato; descrivere quali parametri vengono appresi nei fold.
Fonti: [audit](../sources/audit-dati.md),
[validazione](../concepts/validazione.md).

## Q08 - Domanda e disegno sperimentale

**Evidenza:** la consegna offre quattro percorsi e non è ancora stato selezionato
un percorso per questo progetto.
**Impatto:** feature, modelli, inclusioni, semi e selezione del tempo restano da fissare.
**Chiusura:** decisione esplicita su domanda, dati e valutazione prima del training.
Un confronto cross-subject richiede uno split coerente con quella domanda.
Fonti: [consegna](../sources/consegna-esame.md),
[decisioni](decisioni.md), [validazione](../concepts/validazione.md).

## Q09 - Centratura della matrice usata dalla LDA

**Evidenza:** `lda_train.m`, riga 64, chiama `QIS(X_classe,0)` senza centrare
i dati per classe. Con `k=0`, `QIS.m`, righe 52-58, usa `Y'*Y/N` e non
sottrae la media; il ramo `standard` impiega invece `cov`.
**Decisione adottata.** Il porting usa lo stesso secondo momento per fonema,
il pooling e i prior del ramo MATLAB. I test su ingressi controllati
verificano le stime e i discriminanti contro le formule dei sorgenti.
La verifica nativa su Sub5 ha confrontato MATLAB R2026a e l'adattatore
scikit-learn con QIS sulle stesse otto finestre e sugli stessi fold.
Coincidono tutte le 2.352 predizioni fuori campione e le otto accuracy.
Lo scarto assoluto massimo dei punteggi è 3,12 × 10⁻⁷.
[Registro del confronto](../log.md#2026-11-23-query--confronto-nativo-della-slda-su-sub5),
[Decisione D08](decisioni.md#d08---slda-come-nei-sorgenti-matlab),
[test](../../tests/test_mat_classification.py),
[report MATLAB, M07-M08](../../reports/report_codice_matlab.md),
[validazione](../concepts/validazione.md).

## Q10 - Baseline e inferenza delle mappe ERDS

**Evidenza:** `calcErdsMapBP.m`, riga 193, fissa 200 bootstrap e alpha 0,05;
il successivo smoothing riusa la lunghezza dell'ultima banda. Il wrapper
inizializza `ref` con `t(2)` invece di `t(3)`; `band_selection` calcola
ma non applica i range nel metodo attivo e usa il passo temporale come area.
**Impatto:** parametri dichiarati, intervalli e regioni selezionate possono
non avere il significato atteso. Non è stata misurata la variazione delle mappe.
**Chiusura:** verifiche numeriche su segnali controllati, baseline esplicita,
coerenza fra parametri effettivi e metadati e metodo inferenziale dichiarato.
Fonte: [report MATLAB, M15-M20 e M25-M29](../../reports/report_codice_matlab.md).

## Q11 - Origine temporale e interfaccia della fusione

**Evidenza:** EEG cue-aligned parte da -3 s ed EMG da -2 s; la fusione
converte gli indici con il rapporto Fs senza offset. `win` è in secondi
in quella funzione, in campioni nelle funzioni singole. La bandpower
inclusa valuta un tempo fisso e non sostituisce automaticamente la funzione
`classifydata2` assente.
**Impatto:** finestre di uguale durata possono contenere tempi fisici diversi
anche quando i trial sono correttamente accoppiati.
**Chiusura:** definizione di tempo rispetto al cue, origine comune e
controlli degli indici su tutte le rappresentazioni prima del confronto.
**Baseline Python:** la fusione usa le origini temporali registrate e la
stessa riga del marker per ogni coppia. [Allineamento](../concepts/allineamento-trial.md).
**Classificazione dai MAT:** usa epoche EEG e fEMG al cue. Ritaglia le
coppie all'intervallo condiviso da −2 a +2 s prima di convertire gli
indici delle finestre tra le due frequenze. Il confronto storico con
gli XDF documenta il riferimento nativo fEMG nei MAT distribuiti.
[Verifica](../concepts/allineamento-trial.md#coppie-nella-classificazione-dai-mat).
Fonte: [report MATLAB, M03-M06](../../reports/report_codice_matlab.md);
[allineamento](../concepts/allineamento-trial.md).

## Q12 - Unità dei campioni EEG negli XDF

**Evidenza:** l'header riporta `microvolts`. Nei trial confrontati di Sub5, la
scala dei campioni filtrati va moltiplicata di circa `10⁶` per corrispondere
alle epoche MAT nei canali con forme d'onda concordanti.
**Impatto:** cambia la scala delle ampiezze EEG e quindi l'applicazione della
soglia di ±100 µV.
**Decisione operativa:** volt in ingresso, µV in uscita dall'ICA.
**Chiusura:** riscontro della scala con documentazione o calibrazione della
specifica acquisizione. [Protocollo e confronto su Sub5](../concepts/protocollo-e-segnali.md).

## Fonti

- [Audit](../sources/audit-dati.md): anomalie misurate e limiti.
- [Note del dataset](../sources/note-dataset.md): vincoli originali.
- [Codice MATLAB](../sources/codice-matlab.md): selezioni, feature e intermedi.
- [Consegna](../sources/consegna-esame.md): protocollo nominale e obiettivi.
- [Decisioni](decisioni.md): scelte adottate e proposte ancora aperte.
