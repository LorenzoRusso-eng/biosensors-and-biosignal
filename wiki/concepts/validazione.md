---
type: concept
updated: 2026-12-07
status: active
---

# Validazione e reporting

Il §7.6 descrive i cinque fold e l'accuracy media della baseline. Le
appendici A-B riportano weighted F1 e metriche complementari per i percorsi
d'esame. [Consegna](../sources/consegna-esame.md).

## Baseline Python

La classificazione dai MAT usa i trial EEG–fEMG accoppiati, finestre di
0,5 e 1 s e cinque fold stratificati per soggetto, con seme configurabile
e valore predefinito 42. La colonna `time_reference` riporta il cue come
riferimento temporale dei picchi.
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
matrici con almeno tanti trial quante feature. Se la stima sul prodotto
`Y.T @ Y` restituisce valori non finiti, l'adattatore ripete QIS nella
base dei vettori singolari di `Y` e riporta il risultato nella base
delle feature. L'adattatore applica i pesi di pooling MATLAB tenendo
conto dei prior uniformi di scikit-learn.
[Decisione D09](../project/decisioni.md#d09---slda-scikit-learn-con-matlabqis),
[`lda_train`](../../matlab%20code/lda_train.m),
[`lda_predict`](../../matlab%20code/lda_predict.m).

Su Sub5, MATLAB R2026a e la LDA scikit-learn con QIS riproducono le stesse
predizioni e accuracy con feature e fold comuni. Il confronto usa le
finestre a `tmax` selezionate dal porting Python della decisione D08 e
l'estremo fisso per EEG-BP.
[Protocollo e risultati della prova](../log.md#2026-11-23-query--confronto-nativo-della-slda-su-sub5).

## Mid fusion con latenti sLDA

Per ogni fit di mid fusion, `slda_latents` usa `MatlabQIS` per stimare la
sLDA sulle feature di una modalità del training. La SVD dei contrasti
fra `coef_` e la riga del primo fonema fornisce una base ortonormale.
Conserva gli assi con valore singolare superiore a
`s_max * max(contrasts.shape) * eps`, fino a quattro per modalità. Le
feature di train e test vengono proiettate dopo avere sottratto lo stesso
baricentro dei centroidi, pesato sui prior del training.
`predict_mid_fusion` concatena le coordinate fEMG ed EEG e usa una terza
sLDA per classificare il test dopo il fit sui latenti del training.
[Implementazione](../../code/slda.py),
[D11](../project/decisioni.md#d11---mid-fusion-con-latenti-slda).

Le scansioni complete di early e mid fusion su Sub9 usano 268
coppie. I tempi e la configurazione sono nel
[registro del primo confronto](../log.md#2026-11-28-query--tempi-di-mid-ed-early-fusion-su-sub9)
e nella [ripetizione con alimentatore](../log.md#2026-11-29-query--ripetizione-su-sub9-con-alimentatore).

Su un campione di 12 finestre di Sub9 con alimentatore, la scansione di
entrambi i metodi ha avuto il tempo mediano più breve con un thread per
pool numerico fra i limiti provati da 1 a 16. Finestre e fold vengono
elaborati in sequenza. [Confronto dei thread](../log.md#2026-11-29-query--effetto-dei-thread-numerici-su-sub9).

La [misura della RAM su Sub9](../log.md#2026-11-29-query--picco-di-ram-su-sub9)
registra circa 1,45 GiB di picco residente per ciascun metodo nella prova
campionata con un thread per pool.

Il [confronto fra uno e due processi](../log.md#2026-11-29-query--due-processi-in-parallelo-per-la-fusione)
misura il tempo complessivo di mid ed early fusion su Sub9 con un thread
per pool in ciascun processo. Due comandi sulla coorte completa salvano
gli aggregati in cartelle distinte per metodo.

## Late fusion con soft voting

`predict_late_fusion` addestra una sLDA con QIS
sulla bandpower EEG del training e una sulle statistiche dell'inviluppo
fEMG del training. I modelli usano le stesse etichette, quindi le colonne
di `predict_proba` hanno lo stesso ordine. Per il trial di test il punteggio
di ogni fonema è la media aritmetica delle due probabilità. Si predice il
fonema con il punteggio più alto.
[Implementazione](../../code/slda.py),
[D12](../project/decisioni.md#d12---late-fusion-con-soft-voting).

## Fusione con latenti EEG

`predict_eeg_latent_fusion` chiama
`slda_latents` con la sola bandpower EEG. La proiezione appresa sul
training restituisce fino a quattro coordinate per trial ed è la stessa
per training e test. Le coordinate EEG seguono le feature fEMG sulla
loro scala di estrazione. Una seconda sLDA con QIS si addestra sulla
matrice congiunta del training e predice le classi del test.
[Implementazione](../../code/slda.py),
[D13](../project/decisioni.md#d13---fusione-con-latenti-eeg).

La [scansione completa](../log.md#2026-12-02-query--scansione-completa-della-fusione-con-latenti-eeg)
usa 1.586 coppie al cue su Sub1 e Sub3–Sub9 per ciascuna durata.

## Classificazione su una sola modalità

Con `--modality eeg`, la sLDA con QIS riceve le log-potenze EEG. Con
`--modality emg` riceve media, massimo, differenza tra ultimo e primo
campione e varianza dell'inviluppo fEMG. In entrambi i casi, training e
test usano le coppie della fusione a parità di impostazione dello scarto.
Le finestre solo EEG coprono l'intera epoca da −3 a +4 s dal cue. Le
finestre solo fEMG seguono la scansione della fusione da −2 a +2 s.
Entrambi gli intervalli si applicano alla scansione a `tmax` e a `--all-windows`.
Con `--nested-tmax` anche il solo EEG usa l'intervallo comune al cue.
[Implementazione](../../code/main.py),
[allineamento](allineamento-trial.md#epoche-femg-con-pulizia-iqr),
[decisione D16](../project/decisioni.md#d16---solo-eeg-sullintera-epoca).

## Scansione delle finestre

A parità di seme e impostazione dello scarto, tutti i metodi usano le
stesse coppie al cue e partizioni. Per ogni metodo e durata,
`scan_windows` sceglie la finestra con la media delle accuracy dei cinque fold più alta,
prendendo la prima in caso di parità. `tmax_s` è il centro della finestra
rispetto al cue e la relativa accuracy è un massimo esplorativo sulla
scansione. Il t-SNE di Sub5 usa le feature in ingresso alla migliore
finestra di 1 s.
[Avvio](../../README.md#riprodurre-la-baseline-del-problema).

## Validazione annidata del tmax

Con `--nested-tmax`, tutti i metodi usano finestre da 0,5 e 1 s interamente
comprese fra −2 e +2 s dal cue, sulla griglia a 256 Hz. A parità di soggetto,
seme e impostazione dello scarto, partono dalle stesse coppie e partizioni
stratificate per fonema. Il seme predefinito è 42 per entrambi i livelli.

`evaluate_nested_tmax` valuta le finestre in sequenza. Per ognuno dei cinque
fold esterni cerca la finestra con accuracy media più alta sui quattro
fold interni ricavati dal suo training. In caso di parità conserva la prima
finestra. Con il centro così scelto riaddestra l'intera pipeline sui trial
di training esterno e predice i trial del test esterno.

`tmax_by_fold.csv` riporta il centro dal cue e le accuracy interna ed
esterna per fold e durata. `trial_predictions.csv` salva una predizione
esterna per trial. L'accuracy per soggetto è la media delle cinque accuracy
esterne e la matrice di confusione conta le predizioni dei trial. La coorte
e la normalizzazione fEMG dei MAT precedono la costruzione dei fold.
[Implementazione](../../code/slda.py), [comandi](../../README.md#valutare-il-tmax-con-validazione-annidata),
[test](../../tests/test_nested_tmax.py), [decisione D17](../project/decisioni.md#d17---validazione-annidata-del-tmax).

## Valutazione di tutte le finestre

`--all-windows` usa le finestre da 0,5 e 1 s sulla griglia EEG a 256 Hz
della scansione a `tmax` dello stesso metodo. Per ogni durata
`make_folds` stratifica prima i trial per fonema, con seme configurabile
(42 di default). `evaluate_all_windows` seleziona i trial di training e
test lungo il primo asse della matrice trial × finestra × feature.
Dispone poi le finestre di ciascun insieme in righe, ripetendo l'etichetta
del trial per ogni sua finestra. Il predittore scelto viene addestrato
una volta per fold. Tutte le finestre di ogni trial sono valutate fuori
campione nello stesso fold.

L'accuracy per soggetto è la frazione di finestre di test predette
correttamente. Le matrici di confusione sommano i conteggi delle finestre
e il riepilogo fa la media delle accuracy per soggetto. Le finestre
sovrapposte di un trial restano correlate. Il trial è l'unità dello split
e il CSV delle predizioni ne registra l'indice, il fold e il centro di ogni
finestra in secondi dal cue.
[Implementazione](../../code/slda.py),
[salvataggio](../../code/main.py),
[avvio](../../README.md#valutare-tutte-le-finestre-per-fold),
[D15](../project/decisioni.md#d15---valutazione-di-tutte-le-finestre-con-fold-per-trial).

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

Per rendere tracciabili le partizioni nelle analisi successive, si propone
di salvare gli split con ID dei trial, versione dei dati e seme configurabile.

La scelta di feature, iperparametri o finestra `tmax` richiede una fase di
selezione separata dalla stima finale. La [validazione annidata](#validazione-annidata-del-tmax)
applica questa separazione alla scelta del tempo dentro i fold esterni.
Il report segnala il rischio di ottimismo se si riporta semplicemente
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
- [sLDA Python](../../code/slda.py) per formule, partizioni, `scan_windows`, `evaluate_nested_tmax` e `evaluate_all_windows`.
