---
type: project
updated: 2026-11-18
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
Fonti: [audit](../sources/audit-dati.md), [note](../sources/note-dataset.md),
[codice](../sources/codice-matlab.md).

## Q02 - Etichette EMG e outlier

**Evidenza:** sette `markers` sovradimensionati; `mark` ed `envrm` hanno uguale
lunghezza ma mancano gli ID originali dei trial rimossi.
**Impatto:** tagliare i vettori non dimostra un pairing corretto con EEG.
**Chiusura:** derivazione verificabile di etichette e maschere; mantenere distinti
studio EMG separato e fusione quando gli ID non sono recuperabili.
**Caricamento MAT:** per Sub5, Sub6, Sub8 e Sub9 il confronto delle forme
d'onda `envrm`/`env` recupera le righe ridotte, e l'ordine di `env` e EEG è
stato verificato sui cue XDF. Gli altri soggetti restano fuori da questa
verifica di fusione. [Evidenza](../concepts/allineamento-trial.md#coppie-nella-classificazione-dai-mat).
Ricalcolare la soglia IQR su `env` salvato coincide con la maschera distribuita
soltanto per Sub6 quando calcolata per blocco. La selezione ricalcolata è
diversa per tutti e quattro con soglie per soggetto.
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
**Classificazione dai MAT:** usa le epoche distribuite di Sub3 nelle modalità
singole. Il taglio temporale resta da collegare ai trial dei MAT.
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
**Classificazione dai MAT:** adotta le bande e le formule dei sorgenti
MATLAB, incluse slope come differenza fra gli estremi e varianza con
divisore N−1. La discrepanza con la tabella del PDF resta documentata.
[Configurazione](../../README.md#scelte-della-classificazione-e-delle-figure).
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
**Impatto:** la differenza rispetto a una LDA shrinkage convenzionale non
si limita allo stimatore degli autovalori. L'effetto quantitativo è ignoto.
**Chiusura:** verificare con ingressi controllati in MATLAB, scegliere e
documentare replica esatta o correzione, poi confrontare a split identici.
Fonte: [report MATLAB, M07-M08](../../reports/report_codice_matlab.md);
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
**Classificazione dai MAT:** preparazione di un'origine comune per Sub5,
Sub6, Sub8 e Sub9 prima dell'aritmetica MATLAB. Il confronto con gli XDF
colloca il riferimento fEMG all'onset, coerente con le varianti EEG `_mo`.
Per la fusione sugli altri soggetti serve ancora verificare il riferimento
e la provenienza delle coppie. [Verifica](../concepts/allineamento-trial.md#coppie-nella-classificazione-dai-mat).
Fonte: [report MATLAB, M03-M06](../../reports/report_codice_matlab.md);
[allineamento](../concepts/allineamento-trial.md).

## Q12 - Unità dei campioni EEG negli XDF

**Evidenza:** l'header riporta `microvolts`. Nei trial confrontati di Sub5, la
scala dei campioni filtrati va moltiplicata di circa `10⁶` per corrispondere
alle epoche MAT nei canali con forme d'onda concordanti.
**Impatto:** cambia l'applicazione della soglia ±100 µV e la scala dei MRCP.
**Decisione operativa:** volt in ingresso, µV in uscita dall'ICA.
**Chiusura:** riscontro della scala con documentazione o calibrazione della
specifica acquisizione. [Protocollo e confronto su Sub5](../concepts/protocollo-e-segnali.md).

## Fonti

- [Audit](../sources/audit-dati.md): anomalie misurate e limiti.
- [Note del dataset](../sources/note-dataset.md): vincoli originali.
- [Codice MATLAB](../sources/codice-matlab.md): selezioni, feature e intermedi.
- [Consegna](../sources/consegna-esame.md): protocollo nominale e obiettivi.
- [Decisioni](decisioni.md): scelte adottate e proposte ancora aperte.
