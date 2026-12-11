---
type: concept
updated: 2026-12-09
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

### Confronto delle dodici run con e senza scarto

Le run del 5 dicembre 2026 coprono i sei metodi in `--all-windows` su
Sub1 e Sub3–Sub9. Lo scarto conserva 1.586 coppie EEG–fEMG su 2.017
disponibili. Le accuracy sono medie tra soggetti delle proporzioni di
finestre fuori campione classificate correttamente nei cinque fold.
[Registro della verifica](../log.md#2026-12-06-query--dodici-run-con-e-senza-scarto-dei-trial).

| Metodo | 0,5 s con scarto | 0,5 s senza scarto | 1 s con scarto | 1 s senza scarto |
| --- | ---: | ---: | ---: | ---: |
| Early fusion | 32,30% | 32,62% | 35,08% | 36,29% |
| Mid fusion | 32,11% | 32,47% | 35,18% | 35,80% |
| Fusione con latenti EEG | 32,08% | 32,55% | 35,03% | 35,82% |
| Late fusion | 31,66% | 32,01% | 34,73% | 35,37% |
| Solo fEMG | 25,82% | 23,84% | 29,04% | 27,07% |
| Solo EEG | 25,14% | 25,12% | 26,71% | 26,56% |

La durata di 1 s dà una media più alta in tutte le combinazioni di metodo
e scarto. Le quattro fusioni distano meno di un punto percentuale in ogni
colonna. Il massimo tra le medie è 36,29% per la early fusion da 1 s senza
scarto (deviazione standard tra soggetti 7,95 punti, weighted F1 medio
36,50%). Per questa configurazione l'accuracy varia dal 24,97% di Sub3
al 47,68% di Sub9.

A 1 s, ricalcolando le accuracy sulle sole 1.586 coppie presenti in
entrambe le coorti, la disattivazione dello scarto si accompagna a un
aumento tra 0,75 e 1,30 punti nelle quattro fusioni e a un calo di
1,80 punti per il fEMG. Le due run per metodo mantengono i rispettivi
addestramenti e fold, costruiti su insiemi di trial diversi.

Limitando il calcolo alle finestre EEG da 1 s interamente comprese tra
−2 e +2 s dal cue, l'accuracy media sale a 31,07% con scarto e 31,67%
senza scarto. La migliore media di fusione rimane da 4,11 a 4,62 punti
sopra l'EEG nelle due impostazioni. Il ricalcolo usa le predizioni già
salvate, con il modello EEG addestrato sull'intera epoca da −3 a +4 s.
Per la early fusion da 1 s senza scarto, sulle sole finestre centrate tra
−0,5 e +0,5 s dal cue l'accuracy media è 47,07%.
[Confronti sulle coppie comuni e sull'intervallo comune](../log.md#2026-12-06-query--dodici-run-con-e-senza-scarto-dei-trial).

## Confronto tra all-windows e nested-tmax

Le dodici run annidate del 7 dicembre 2026 coprono gli stessi otto soggetti,
sei metodi e due impostazioni di scarto delle dodici run `--all-windows`.
Le accuracy annidate riportate qui sono medie tra soggetti e, per ogni
soggetto, medie dei cinque fold esterni. Le ultime run, solo EEG e solo
fEMG senza scarto, sono complete. [Registro della verifica](../log.md#2026-12-08-query--confronto-tra-all-windows-e-nested-tmax).

| Metodo | 0,5 s con scarto | 0,5 s senza scarto | 1 s con scarto | 1 s senza scarto |
| --- | ---: | ---: | ---: | ---: |
| Early fusion | 54,76% | 55,10% | 60,56% | 62,05% |
| Mid fusion | 56,16% | 57,60% | 62,40% | 63,16% |
| Fusione con latenti EEG | 55,98% | 56,43% | 60,25% | 61,91% |
| Late fusion | 56,29% | 56,17% | 62,63% | 61,71% |
| Solo fEMG | 39,38% | 35,61% | 39,37% | 37,30% |
| Solo EEG | 53,66% | 53,64% | 59,67% | 60,39% |

Il massimo annidato è 63,16% per la mid fusion da 1 s senza scarto,
con deviazione standard tra soggetti di 14,05 punti e un intervallo da
43,27% (Sub3) a 82,33% (Sub9). Nella stessa coorte e durata, il solo EEG
raggiunge 60,39%, a 2,77 punti dalla migliore fusione. Il massimo
all-windows è 36,29% per la early fusion da 1 s senza scarto. Queste medie
aggregano rispettivamente le predizioni di ciascun trial alla finestra scelta
e quelle delle singole finestre di test. [CSV e controlli dello snapshot](../log.md#2026-12-08-query--confronto-tra-all-windows-e-nested-tmax).

Per il confronto alla stessa finestra di test, per ogni combinazione si
estrae da `window_predictions.csv` la predizione di ciascun trial al centro
registrato in `tmax_by_fold.csv` per lo stesso fold e metodo. La media tra
fold e poi tra soggetti usa la stessa aggregazione di `--nested-tmax`.
In questo ricalcolo la mid fusion da 1 s senza scarto passa da 54,77% con
il modello addestrato su tutte le finestre a 63,16% con il modello
addestrato al centro scelto (+8,39 punti). La differenza fra le medie è
positiva in tutte le 24 combinazioni, da +2,18 a +14,98 punti. Il solo EEG
conserva l'addestramento da −3 a +4 s nel modello all-windows. Il modello
annidato sceglie la finestra nell'intervallo da −2 a +2 s. [Procedura e fonti](../log.md#2026-12-08-query--confronto-tra-all-windows-e-nested-tmax).

L'HTML locale `results/panoramica-all-windows-nested-tmax.html` raccoglie
lo snapshot delle 24 run, con dettaglio per soggetto, curva rispetto al cue,
centri dei fold e matrici di confusione. Il pannello **Confronto con e senza
scarto** affianca accuracy, balanced accuracy e F1 pesato per metodo e
soggetto. Si possono usare le coppie di test di ciascuna run oppure le 1.586
coppie comuni, ricalcolando le metriche sulle predizioni già salvate. Ogni
run mantiene il proprio addestramento, i propri fold e i centri scelti.
[Registro](../log.md#2026-12-08-query--confronto-interattivo-con-e-senza-scarto).

### F1 individuale e generale

L'F1 di un soggetto media l'F1 dei cinque fonemi con pesi pari alle
occorrenze reali di ciascun fonema. Il report mostra la media di questi
punteggi a pari peso tra soggetti e l'F1 generale pesato, che usa come
peso la numerosità di test di ciascun soggetto. La numerosità è espressa
in finestre per all-windows e in trial nelle viste a t-max e al cue.
Nella vista per fonema si può anche pesare l'F1 della classe tra soggetti
usando le sue occorrenze reali. L'F1 calcolato sui conteggi cumulati è
incluso nel dettaglio per fonema.

Le curve mostrano l'F1 all-windows per centro. I dettagli dei fold
mostrano l'F1 sulle predizioni esterne di ciascun fold alla finestra scelta.
La sezione delle confusioni calcola l'F1 dai conteggi di test originali
del sottoinsieme, indipendentemente dalla normalizzazione visiva delle
celle. Il punteggio accanto al t-SNE proviene dalle predizioni di test
nested-tmax del metodo e del sottoinsieme visualizzato.
[Registro](../log.md#2026-12-09-query--f1-per-soggetto-e-generale-pesato).

### F1 con e senza scarto dei trial

Con i soggetti pesati per numerosità di test, sulle coorti originali il F1
generale è più alto senza scarto in 6 confronti nested-tmax su 12 e in 8
all-windows su 12. Con la media a pari peso tra soggetti sono 8 su 12 in
entrambi i protocolli. Limitando il test alle 1.586 coppie comuni, il F1
generale favorisce la run senza scarto in 10 confronti nested su 12. Nelle
due eccezioni il solo fEMG ottiene il punteggio più alto con lo scarto.
Le run mantengono training, fold e selezione delle finestre propri.

Il bootstrap appaiato per soggetto sulle coorti originali dà un Δ medio
senza scarto meno con scarto di −0,22 punti percentuali sui 24 confronti
(IC 95% da −1,03 a +0,85) e di −0,45 nei 12 nested-tmax (da −1,84 a +1,35).
Sulle coppie comuni, il Δ medio nested-tmax è +0,75 punti (da −0,09 a
+1,78, p = 0,141 nel test appaiato). Con correzione di Holm sulle 24
configurazioni, in entrambe le basi di test 0 confronti raggiungono la
soglia del 5%. L'analisi esplorativa limitata alle quattro fusioni nested
sulle coppie comuni dà +1,57 punti (p nominale = 0,016).
[Analisi e limiti](../log.md#2026-12-09-query--incertezza-del-confronto-con-e-senza-scarto).

Sulle coppie comuni, mediando le due durate nested-tmax, il Δ è −3,13
punti per il solo fEMG (p Holm = 0,156) e +1,31 per il solo EEG
(p Holm = 0,211). [Verifica dei metodi unimodali](../log.md#2026-12-09-query--scarto-nei-metodi-unimodali).

A parità di trial e centro di test, il F1 generale di nested-tmax supera
quello del modello addestrato su tutte le finestre nelle 24 configurazioni,
con differenze da 2,44 a 15,74 punti percentuali. La mid fusion da 1 s senza
scarto passa dal 56,32% al 65,70%. Questo confronto usa una predizione per
trial per entrambi i modelli. L'all-windows standard usa tutte le finestre
di ogni trial esterno. [Ricalcolo](../log.md#2026-12-09-query--lettura-del-f1-per-scarto-e-protocollo).

### Metriche per fonema e modello

La sezione **Fonemi** del report confronta i sei metodi sui cinque fonemi
con recall, precisione, F1 e conteggi. Per il gruppo, somma le matrici di
confusione degli otto soggetti prima di calcolare le metriche. L'unità è
la finestra in all-windows e il trial nelle due viste a t-max.

Il confronto con e senza scarto sulle coppie conservate usa le 1.586
coppie di test comuni. La vista delle sole coppie scartate usa le
predizioni fuori campione delle run senza scarto per le altre 431 coppie.
I punteggi per fonema seguono le partizioni delle run e i centri scelti
per ciascun metodo. [Registro](../log.md#2026-12-09-query--confronto-per-fonema-e-modello).

### Matrici di confusione per metodo e soggetto

La sezione **Confusioni** mostra le matrici dei sei metodi e indica come
ciascuno usa le feature. Si possono vedere le matrici di un soggetto,
aprire tutte le matrici individuali o aggregare gli otto soggetti. La
media a pari peso normalizza la matrice di ogni soggetto prima di
mediare le celle, usando i denominatori disponibili. In modalità conteggi
calcola la media dei conteggi. La vista totale somma i conteggi prima
dell'eventuale normalizzazione per riga, colonna o totale.

Il filtro temporale distingue nested-tmax, all-windows a t-max e la griglia
all-windows originale. Per all-windows si possono anche selezionare le
finestre complete fra −2 e +2 s, oppure la sola finestra centrata al cue.
Le viste con scarto, senza scarto, conservate e scartate usano le
predizioni già salvate. Il Δ senza scarto meno con scarto si calcola
sulle stesse coppie conservate. [Registro](../log.md#2026-12-09-query--matrici-di-confusione-filtrabili-per-metodo-e-soggetto).

### Trial scartati per fonema e t-SNE

La scheda degli scarti parte dalle 2.017 coppie disponibili dopo l'abbinamento
e il taglio di Sub3. Distingue 174 coppie scartate solo per EEG, 236 solo per
fEMG e 21 per entrambi, con conteggi e quote per soggetto e fonema.
Il fonema con la maggiore quota complessiva è `/ee/`, con 107 coppie su
404 (26,49%). [Registro](../log.md#2026-12-09-query--scarti-per-fonema-e-rappresentazioni-t-sne).

Il t-SNE esplorativo mostra le feature in ingresso ai classificatori, con
una finestra per coppia. Per ciascun soggetto, metodo e durata il centro è
la mediana dei cinque t-max del nested-tmax senza scarto, sulla griglia
EEG a 256 Hz. Si standardizzano le feature e si calcola una proiezione
per tutte le coppie candidate con inizializzazione PCA, perplexity 30 e
seme 42. I filtri per fonema e per scarto cambiano i punti visibili nella
stessa proiezione. [Feature Python](../../code/features.py), [registro](../log.md#2026-12-09-query--scarti-per-fonema-e-rappresentazioni-t-sne).

La galleria include anche le cinque figure t-SNE originali di Sub5 dalla
scansione esplorativa con scarto. Ognuna usa il centro della migliore
finestra di 1 s del metodo. [Generazione delle figure originali](../../code/plots.py).

### Confronto della fusione per fonema

Il report locale `results/confronto-fonemi.html` confronta i sei metodi
per protocollo, durata e scarto. Le statistiche coprono Sub1 e Sub3–Sub9.
Nested-tmax usa i centri scelti sui fold interni di ogni metodo.
Per il confronto all-windows si usano le stesse finestre di test interamente
comprese fra −2 e +2 s dal cue. Il report permette anche di scegliere la
sola finestra centrata al cue. Il F1 pesato è calcolato per soggetto e mediato
tra soggetti. Le matrici, il recall e il F1 per fonema cumulano i conteggi.

I t-SNE mostrano i trial del primo fold di Sub5, 45 con scarto e 60 senza.
Le proiezioni usano i t-max del fold per nested-tmax e il centro a 0 s dal
cue per all-windows. Si standardizzano sul training le feature in ingresso
alla sLDA finale o, nella late fusion, i cinque punteggi probabilistici medi.
Si adatta un t-SNE per metodo ai soli punti mostrati, con inizializzazione
PCA, perplexity 10 e seme 42.

A 1 s senza scarto, la coppia /ee/–/ar/ massimizza la somma dei due scambi
nel solo fEMG annidato. I conteggi /ee/ → /ar/ e /ar/ → /ee/ passano da
107 e 89 con il solo fEMG a 46 e 45 con la mid fusion, su 808 trial reali
dei due fonemi. Il F1 pesato passa da 37,37% per il solo fEMG a 63,22%
per la mid fusion, con 60,40% per il solo EEG. Con all-windows sulla griglia
comune da 1 s senza scarto, la quota di scambi è del 21,70% con il solo
fEMG e del 16,70% con la late fusion.

Nelle otto combinazioni di protocollo, durata e scarto, ciascuna fusione
riduce entrambi gli scambi rispetto al solo fEMG e aumenta il recall di /oo/
rispetto a entrambe le modalità singole. Mid e late fusion migliorano anche
/ee/, /p/ e /ar/ in tutte le combinazioni. Il confronto si basa sulle
predizioni salvate ed è descrittivo.
[Registro e verifica](../log.md#2026-12-09-query--confronto-della-fusione-per-fonema).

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

Nella prova campionata su Sub5, i cinque gruppi di fold interni sono
stati eseguiti con uno, due e quattro worker per ciascuna finestra.
Con un thread per pool numerico, le predizioni esterne coincidono
e il tempo mediano passa da 1,293 s in sequenza a 1,219 s con due
worker. [Protocollo e tempi](../log.md#2026-12-07-query--prova-di-parallelismo-dei-fold-esterni).

Con due worker e 16 finestre da 1 s già estratte da Sub5, raggruppare
le 16 finestre in un lavoro per fold esterno ha ridotto gli invii al
pool da 80 a 5. Il tempo mediano è passato da 4,629 s a 4,464 s.
[Confronto fra dimensioni dei blocchi](../log.md#2026-12-07-query--raggruppamento-delle-finestre-nella-validazione-annidata).

Nella prova su 16 finestre da 1 s di Sub5 con feature già estratte,
due worker sui fold esterni riducono la mediana della nested di
early fusion da 4,812 s a 4,430 s. Per il solo fEMG la mediana
passa da 0,749 s a 0,780 s. [Confronto fra i livelli](../log.md#2026-12-07-query--confronto-tra-fold-interni-ed-esterni-in-parallelo).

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
