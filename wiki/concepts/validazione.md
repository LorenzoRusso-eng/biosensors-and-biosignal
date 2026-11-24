---
type: concept
updated: 2026-11-24
status: active
---

# Validazione e reporting

Il §7.6 descrive i cinque fold e l'accuracy media della baseline. Le
appendici A-B riportano weighted F1 e metriche complementari per i percorsi
d'esame. [Consegna](../sources/consegna-esame.md).

## Baseline Python

La classificazione dai MAT usa cinque fold stratificati per soggetto, con
seme 42 configurabile e finestre di 0,5 e 1 s. Per EEG-BP valuta le finestre
con estremo fissato da `classifydata_bp2.m`. Per le modalità con scansione,
i punteggi a `tmax` riusano i fold con cui si seleziona la finestra e
descrivono i massimi della scansione. Le modalità singole usano i rispettivi
trial accettati e la fusione usa la loro intersezione. La colonna
`time_reference` descrive lo zero temporale dei picchi. Il riepilogo
aggrega i tempi solo su riferimenti omogenei.
[Implementazione](../../code/slda.py),
[configurazione delle figure](../../README.md#scelte-della-classificazione-e-delle-figure).

La sLDA replica il ramo predefinito MATLAB. Per ciascun fonema, QIS
regolarizza il secondo momento calcolato sulle feature del training
nella scala di estrazione. Il peso di ciascuna stima nel modello comune è
`(n_c - 1) / (n - k)`. I discriminanti usano prior uguali e le predizioni
scelgono la classe con punteggio massimo. Per matrici con più feature che
trial, `MatlabQIS` usa la SVD ridotta della matrice delle feature. Le
direzioni del nucleo condividono l'autovalore QIS per gli autovalori
campionari nulli. `shrinkage` gestisce gli spettri quasi singolari e le
matrici con almeno tanti trial quante feature. L'adattatore riscalda le
matrici per ottenere il pooling MATLAB con i prior uniformi di scikit-learn.
[Decisione D09](../project/decisioni.md#d09---slda-scikit-learn-con-matlabqis),
[`lda_train`](../../matlab%20code/lda_train.m),
[`lda_predict`](../../matlab%20code/lda_predict.m).

Su Sub5, MATLAB R2026a e la LDA scikit-learn con QIS riproducono le stesse
predizioni e accuracy con feature e fold comuni. Il confronto usa le
finestre a `tmax` selezionate dal porting Python della decisione D08 e
l'estremo fisso per EEG-BP.
[Protocollo e risultati della prova](../log.md#2026-11-23-query--confronto-nativo-della-slda-su-sub5).

## Requisiti documentati

- Separazione training/test: feature selection e ottimizzazione non devono
  usare informazione del test. Le trasformazioni apprese vanno stimate sul
  training e applicate ai dati di valutazione.
- Dichiarare numero dei fold, randomizzazione, stratificazione, ripetizioni,
  partecipanti, trial, durata delle finestre e dimensione delle feature.
- Riportare weighted F1, accuracy, precision e recall, matrici di confusione,
  media e deviazione standard. Specificare come sono aggregate le metriche
  per fold e per soggetto; la variabilità tra soggetti resta rilevante.
- Confrontare classificatori con preprocessing, feature e partizioni identici.
  I modelli sequenziali sono proposti in contesti specifici per soggetto (Track 4).
- Usare t-SNE per visualizzazione, senza trattarlo come prova di accuratezza
  o riduzione dimensionale validata per la classificazione.

## Proposte operative da fissare prima del training

Negli esperimenti successivi, gli stessi trial e split per EEG, EMG e fusione consentono un confronto
controllato; questo richiede prima l'[allineamento](allineamento-trial.md).
Salvare gli split con ID dei trial, versione dei dati e seme configurabile.

La scelta di feature, iperparametri o finestra `tmax` richiede una fase di
selezione separata dalla stima finale, per esempio dentro il training dei fold
esterni. Il report segnala il rischio di ottimismo se si riporta semplicemente
il massimo sulle stesse curve usate per valutare. Un esperimento tra soggetti
richiede una strategia di split diversa, da dichiarare esplicitamente; non è
implicito in cinque fold specifici per soggetto.

Le esclusioni devono restare tracciabili. I MAT EMG sono già normalizzati usando
trial prima degli split; per garantire parametri stimati solo sul training occorre
ripartire dai dati precedenti, oppure dichiarare il limite dello studio sui MAT.
Vedi [preprocessing e feature](preprocessing-e-feature.md).

## Interpretare la baseline

Con `QIS(..., 0)`, il secondo momento include il contributo della media
del fonema. Il codice MATLAB ha anche un ramo `standard` che stima
la covarianza dopo centratura con `cov`. La replica Python segue il ramo QIS
chiamato dai quattro classificatori.
[Report MATLAB, M07–M08](../../reports/report_codice_matlab.md),
[Q09](../project/questioni-aperte.md#q09---centratura-della-matrice-usata-dalla-lda).

Le partizioni originali non sono incluse. Un nuovo split con seme documentato
non recupera gli split originali.

Nei classificatori forniti sono implementate accuracy e kappa, non weighted F1;
la chance usa una permutazione delle righe del test per finestra/fold, senza
riaddestrare. Non è un test completo basato su una distribuzione di permutazioni.
`c_mat` resta vuota o a zero in `classifydata`, `classifydata_emg` e
`classifydata_bp2`; la fusione la accumula. Sono comportamenti letti nelle
schede M03-M06 del report, non risultati di un'esecuzione.

Anche le figure ERDS richiedono cautela: il ramo BP usa alpha 0,05 fisso
nel bootstrap anche quando il wrapper registra un valore diverso. Intervalli
puntuali, non sovrapposizione di intervalli e rimozione di regioni piccole
non sono automaticamente un test della differenza con controllo dei confronti
multipli. Fonte: [report, M15-M16 e M25-M28](../../reports/report_codice_matlab.md);
questione [Q10](../project/questioni-aperte.md).

La consegna riporta fino a 81,87% di **accuracy** e fusione per quattro soggetti.
Non è un weighted F1, un risultato del progetto Python o una media su dieci
partecipanti. Riportare sempre fonte, modalità, numerosità e finestra quando
si confrontano valori. La scelta del disegno sperimentale resta tra le
[questioni aperte](../project/questioni-aperte.md).

## Fonti

- [Consegna](../sources/consegna-esame.md): §§7.3-7.6, Tracks 2-4, appendici A-B.
- [Audit](../sources/audit-dati.md): Struttura delle epoche MATLAB e Indicazioni per le prossime analisi.
- [Codice MATLAB](../sources/codice-matlab.md): `lda_train`, normalizzazione e partizioni mancanti.
- [sLDA Python](../../code/slda.py): formule, partizioni, predizioni out-of-fold e scelta di `tmax`.
