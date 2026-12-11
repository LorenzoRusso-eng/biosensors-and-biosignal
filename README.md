# Biosensors and Biosignal

Progetto del corso Biosensors and Biosignal sulla classificazione di cinque
fonemi mediante EEG e EMG facciale (fEMG), singolarmente e in combinazione.
L'ambiente Python è gestito con `uv`. Per orientarti tra protocollo, metodi
e risultati, apri la [guida alla wiki](wiki/readme.md).

La [consegna d'esame](docs/Exam_B&B_2026.pdf) descrive protocollo, preprocessing,
baseline e possibili sviluppi. Il [report sui dati](reports/data_report.md)
documenta il contenuto effettivamente disponibile e le criticità da gestire
prima di addestrare modelli.

Il [report sul codice MATLAB](reports/report_codice_matlab.md) spiega cosa fa,
come e perché: prima la pipeline generale, poi 41 schede, una per ogni file
`.m`, con scelte, formule e limiti. L'[inventario del codice](reports/matlab_code_inventory.json)
registra file, righe e hash dello snapshot analizzato il 17 novembre 2026.

## Stato del progetto

- Ambiente Python 3.12 inizializzato con `.venv`, `pyproject.toml` e `uv.lock`.
- Documentazione d'esame e strumenti MATLAB di riferimento versionati.
- Audit Python dei file disponibile in `scripts/audit_data.py`, con risultati
  in `reports/data_inventory.json`.
- Wiki locale in `wiki/`, già popolata con fonti, sintesi, questioni aperte e
  istruzioni di manutenzione per l'agente.
- La classificazione Python usa le epoche EEG e fEMG al cue di Sub1 e Sub3–Sub9.
  Il [registro della wiki](wiki/log.md) documenta l'esecuzione storica dagli `.npz`.

## Struttura

```text
.
├── AGENTS.md                 # Istruzioni per gli agenti
├── README.md
├── llm-wiki.md               # Modello generale da cui deriva la wiki
├── pyproject.toml            # Metadati e dipendenze Python
├── uv.lock
├── .python-version          # Python 3.12
├── code/
│   ├── EMG_preproc.m         # Estrazione delle epoche fEMG dagli XDF
│   ├── main.py               # Avvio della baseline e salvataggio dei risultati
│   ├── mat_data.py           # Epoche, etichette, controllo EEG e coppie di trial
│   ├── features.py           # Feature fEMG, bandpower EEG e fusione
│   ├── slda.py               # sLDA a finestre scorrevoli e cinque fold
│   └── plots.py              # Figure 7.2–7.7 della baseline
├── docs/
│   └── Exam_B&B_2026.pdf      # Consegna e descrizione dello studio (21 pagine)
├── data/                     # Note del dataset e posizione degli input locali
│   ├── readme.md
│   ├── Sub0/                 # Registrazioni di prova
│   └── Sub1/ ... Sub10/       # Registrazioni ed epoche estratte disponibili
├── matlab code/
│   ├── combine_data2.m       # Script principale del codice fornito
│   ├── ERDS_maps/            # Toolbox e manuale ERDS
│   └── load_xdf-1.11/        # Importatore XDF
├── scripts/
│   ├── audit_data.py         # Inventario e controlli sui dati originali
│   └── check_wiki.py         # Link, metadati e snapshot delle fonti della wiki
├── reports/
│   ├── data_report.md        # Report interpretato, in italiano
│   ├── data_inventory.json   # Dimensioni, hash, variabili, stream e controlli
│   ├── report_codice_matlab.md  # Panoramica e analisi dettagliata dei 41 file
│   └── matlab_code_inventory.json  # Snapshot del codice MATLAB analizzato
├── wiki/
│   ├── AGENTS.md             # Schema e workflow della base di conoscenza
│   ├── readme.md             # Guida alla consultazione
│   ├── index.md              # Catalogo e punto di ingresso
│   ├── overview.md           # Sintesi del progetto
│   ├── log.md                # Registro cronologico append-only
│   ├── sources/              # Schede fonte e manifesto SHA-256
│   ├── concepts/             # Protocollo, preprocessing, allineamento, validazione
│   └── project/              # Stato, roadmap, decisioni e questioni aperte
└── tests/
    ├── test_check_wiki.py     # Casi mirati sul controllo della wiki
    └── test_mat_classification.py  # Caricamento e formule delle feature MATLAB
```

## Dati disponibili

Il repository include le note del dataset. Per eseguire le analisi, colloca
le registrazioni XDF e le epoche MAT fornite per il corso in `data/SubN/`.
I comandi di classificazione generano i risultati nella cartella locale
`results/`. [Note del dataset](data/readme.md).

L'audit locale ha rilevato 21 registrazioni XDF e 18 file MAT di epoche
EEG/EMG. Il preprocessing salva `EMG_preproc.mat` nella cartella di ciascun
soggetto elaborato. La colormap del toolbox ERDS si trova in `matlab code/`.
Sub10 dispone dei due XDF ma non delle epoche estratte; Sub0 è indicato come
misura di prova.

Le etichette nel codice MATLAB corrispondono a:

| Codice | Fonema | Parola di esempio |
| --- | --- | --- |
| 1 | /sh/ | ship |
| 2 | /ee/ | tree |
| 3 | /oo/ | book |
| 4 | /p/ | pizza |
| 5 | /ar/ | car |

I dati non sono uniformi tra soggetti: alcuni blocchi hanno EMG mancante,
Sub3 ha una nota di esclusione temporale e alcuni vettori di etichette non
corrispondono al numero di epoche EMG. Per selezione dei dati, frequenze,
dimensioni e allineamento tra modalità consultare il
[report completo](reports/data_report.md).

## Ambiente e avvio

Requisiti: `uv` disponibile nel terminale e Python 3.12. Dalla cartella del
progetto:

```powershell
uv sync --locked
uv run code/main.py --help
```

`uv sync` crea o aggiorna `.venv` usando `uv.lock`; `uv run` usa l'ambiente
automaticamente. L'opzione `--help` mostra gli argomenti del comando di
classificazione.

## Estrarre le epoche fEMG in MATLAB

Esegui questo comando in MATLAB dalla radice del progetto.

```matlab
run('code/EMG_preproc.m')
```

Lo script elabora Sub1 e Sub3–Sub9. Cerca `block1.xdf` e `block2.xdf` in
`data/SubN/` e usa i blocchi che contengono campioni fEMG, in ordine di
acquisizione. Richiede Signal Processing Toolbox per i filtri e l'inviluppo
e Statistics and Machine Learning Toolbox per il lettore XDF incluso.

Per ogni soggetto elaborato scrive `data/SubN/EMG_preproc.mat`.
`MATclass` contiene il segnale filtrato e `MATclass_env` l'inviluppo RMS da 100 ms.
Gli array sono normalizzati per canale e blocco e hanno assi canali × campioni
× trial, con epoche da −2 a +2 s rispetto al cue. `markers` e `trial_blocks`
identificano il fonema e il blocco di ciascun trial. `Fs` è la frequenza di
campionamento in Hz, 512 per Sub1 e 2.400 per gli altri soggetti.

## Riprodurre la baseline del problema

`code/main.py` classifica i trial comuni a EEG e fEMG al cue di un soggetto per volta.
Dopo avere generato i MAT fEMG con `EMG_preproc.m`, avvia la classificazione
dalla radice del progetto. Senza argomenti usa Sub5.
[Descrizione del problema](docs/Exam_B&B_2026.pdf#page=4).

```powershell
uv run code/main.py
```

Per elaborare la coorte completa, passa i numeri dei soggetti.

```powershell
uv run code/main.py 1 3 4 5 6 7 8 9
```

Il [caricatore](code/mat_data.py) legge `MATclasseeg` e `markers` dai file
`EEGextracted*.mat` in `data/SubN/`. Per il fEMG usa
`MATclass_env` e i metadati da `data/SubN/EMG_preproc.mat`.
Le epoche mantengono gli assi MATLAB `canali × campioni × trial` fino
all'estrazione delle feature. La sLDA riceve una matrice `trial × feature`.
L'EEG inizia a −3 s dal cue e ha frequenza 256 Hz.
L'inviluppo fEMG inizia a −2 s dal cue, è adimensionale e ha frequenza
512 Hz in Sub1 e 2.400 Hz negli altri soggetti. Il CAR e il rifiuto a
±100 µV seguono `combine_data2.m` escludendo GND dalla media e dalla soglia.
Lo screening conserva le etichette dei trial EEG accettati. GND mantiene la sua
colonna nelle feature EEG, come nel percorso attivo del MATLAB.

Sub2 viene saltato per l'assenza di XDF con campioni fEMG. Per Sub4 il
fEMG proviene dal blocco 2 e corrisponde ai trial EEG 151–300.
Sub10 dispone dei soli XDF.
[Epoche e allineamento](wiki/concepts/allineamento-trial.md).

`--seed` imposta il seme dei fold e del t-SNE. Il valore predefinito è 42.
La baseline usa `--fusion early` per impostazione predefinita. Le tabelle
`accuracies.csv`, `summary.csv` e i PNG della early fusion sono scritti in
`results/classification/mat-iqr/cue/<soggetti>/`, con cartella `all`
per Sub1 e Sub3–Sub9. Il comando crea `results/` al primo salvataggio.

### Controllare lo scarto dei trial

`--exclude-trials` è attivo di default. Applica la soglia EEG di ±100 µV
sull'intera epoca e la soglia IQR fEMG prima di abbinare i trial.

```powershell
uv run code/main.py 5 --no-exclude-trials
```

Con `--no-exclude-trials` si applicano il CAR e il taglio temporale di Sub3
e si usano tutte le coppie disponibili. L'opzione vale per fusione e singole
modalità, anche con `--all-windows`. I risultati sono in
`results/classification/mat-no-exclusion/cue/`.

### Classificare solo EEG o solo fEMG

```powershell
uv run code/main.py 5 --modality eeg
uv run code/main.py 5 --modality emg
```

La sLDA con QIS usa la bandpower per EEG e le statistiche dell'inviluppo
per fEMG. Entrambe le modalità partono dalle stesse coppie della fusione
a parità di impostazione dello scarto e usano gli stessi cinque fold a
parità di `--seed`. Le finestre da 0,5 e 1 s scorrono sull'intera epoca EEG
da −3 a +4 s dal cue per `--modality eeg` e sull'intervallo comune da −2
a +2 s per `--modality emg`. L'intervallo vale anche con `--all-windows`.
[Metodo e validazione](wiki/concepts/validazione.md#classificazione-su-una-sola-modalità).

I CSV e le figure sono salvati in `results/classification/mat-iqr/cue/eeg/<soggetti>/`
e `results/classification/mat-iqr/cue/emg/<soggetti>/`.

### Eseguire la mid fusion

```powershell
uv run code/main.py 5 --fusion mid
```

Per ogni finestra e fold, la mid fusion proietta le feature EEG e fEMG
separatamente con due sLDA addestrate sul training. Le proiezioni ricavano
fino a quattro coordinate per modalità dai contrasti dei discriminanti.
Una terza sLDA classifica i latenti concatenati. A parità di seme, i due
metodi usano gli stessi trial, le stesse finestre e gli stessi cinque fold.
[Metodo e validazione](wiki/concepts/validazione.md#mid-fusion-con-latenti-slda).

I risultati della mid fusion vengono scritti in
`results/classification/mat-iqr/cue/mid/<soggetti>/`.

### Eseguire la late fusion

```powershell
uv run code/main.py 5 --fusion late
```

Per ogni finestra e fold, due sLDA con QIS sono addestrate sul training,
una sulla bandpower EEG e una sulle statistiche dell'inviluppo fEMG.
Per ogni trial di test si fa la media 50/50 delle probabilità dei cinque
fonemi e si sceglie il fonema con probabilità media più alta.
A parità di seme, la late fusion usa le stesse coppie, finestre di 0,5 e
1 s e partizioni di early e mid fusion.
[Metodo e validazione](wiki/concepts/validazione.md#late-fusion-con-soft-voting).

I CSV e le figure sono salvati in
`results/classification/mat-iqr/cue/late/<soggetti>/`.

### Eseguire la fusione con latenti EEG

```powershell
uv run code/main.py 5 --fusion eeg-latent
```

Per ogni finestra e fold, una sLDA con QIS ricava dalla bandpower EEG del
training fino a quattro coordinate discriminanti. La stessa proiezione
si applica al training e al test. Una seconda sLDA con QIS classifica le
coordinate EEG concatenate alle feature fEMG originali.
[Metodo e validazione](wiki/concepts/validazione.md#fusione-con-latenti-eeg).

I CSV e le figure sono salvati in
`results/classification/mat-iqr/cue/eeg-latent/<soggetti>/`.

### Valutare tutte le finestre per fold

```powershell
uv run code/main.py 5 --all-windows
uv run code/main.py 5 --modality emg --all-windows
```

`--all-windows` si combina con `--fusion` o `--modality`. Per ciascun soggetto
e durata (0,5 e 1 s), i cinque fold stratificati si costruiscono sui trial
accoppiati con `--seed` (42 di default). La pipeline si addestra una volta
per fold, usando tutte le finestre dei trial di training. Tutte le finestre
di un trial di test sono valutate insieme nello stesso fold.

`window_predictions.csv` conserva una riga per finestra fuori campione,
con soggetto, metodo, durata, indice del trial tra le coppie del soggetto
(a partire da 1), fold, centro in secondi dal cue e fonemi reale e predetto.
`accuracies.csv` riporta l'accuracy su tutte le finestre per soggetto e
`summary.csv` la media e la deviazione standard tra soggetti, con conteggi
di trial e predizioni. I due PNG `confusione_finestre_0p5s.png` e
`confusione_finestre_1s.png` contano le finestre fuori campione.

I risultati della early fusion sono in
`results/classification/mat-iqr/cue/all-windows/<soggetti>/`. Per gli altri
metodi, `all-windows/` è nella sottocartella del metodo.
[Validazione](wiki/concepts/validazione.md#valutazione-di-tutte-le-finestre).

### Valutare il tmax con validazione annidata

```powershell
uv run code/main.py 5 --modality eeg --nested-tmax
uv run code/main.py 5 --fusion early --nested-tmax
```

Per ogni soggetto, metodo e durata (0,5 e 1 s), `--nested-tmax` usa le
finestre complete tra −2 e +2 s dal cue sulla griglia a 256 Hz, anche per
il solo EEG. Stratifica i trial accoppiati in cinque fold esterni e,
dentro il training di ciascuno, in quattro fold interni. I due livelli
usano il seme `--seed` (42 di default). La scansione interna sceglie la
prima finestra con accuracy media massima. La pipeline si riaddestra
alla finestra selezionata e predice i trial del fold esterno.

`tmax_by_fold.csv` registra il centro dal cue e le accuracy interna ed
esterna. `trial_predictions.csv` conserva una predizione per trial con
indice tra le coppie, fold e centro della finestra. `accuracies.csv` riporta
la media delle cinque accuracy esterne per soggetto. Le matrici di
confusione contano le predizioni esterne di tutti i trial.

L'opzione è alternativa a `--all-windows`. I risultati sono nella
sottocartella `nested-tmax/<soggetti>/` del metodo, dopo la scelta dello
scarto dei trial. La normalizzazione fEMG dei MAT e la selezione delle
coppie precedono la costruzione dei fold.
[Validazione](wiki/concepts/validazione.md#validazione-annidata-del-tmax).

### Classificazione con fEMG ripulito via IQR

Con `--exclude-trials`, Python applica a `MATclass_env` la regola IQR
di `combine_data2.m`.
Dopo il taglio temporale di Sub3, calcola mediana +
9 × IQR sui picchi già normalizzati dei blocchi disponibili per ogni
soggetto, fonema e canale. Esclude un trial fEMG se almeno un canale
supera la soglia.

Il caricatore abbina i trial fEMG conservati alle epoche EEG che passano
lo screening, usando il blocco e l'ordine dei marker. La classificazione
usa queste coppie in tutte le modalità.

### Provenienza delle epoche Python

Lo script storico `preprocessing/main.py`, consultabile nella revisione Git
`32fa754`, ha generato gli `.npz` con le impostazioni qui documentate.

- L'esecuzione storica ha usato gli XDF `block*.xdf` di Sub1–Sub10. Per
  Sub3/block1, il taglio dei primi 900 s partiva dal primo campione EEG e
  precedeva filtri e ICA. Sub2 ha contribuito solo EEG nella variante cue.
  Per Sub4 l'fEMG proveniva da block2.
  [Note di acquisizione](wiki/sources/note-dataset.md).
- I filtri Butterworth usano ordine di progetto 4 e applicazione avanti e
  indietro. I notch hanno Q=30 e coprono le armoniche di 50 Hz nella banda
  utile. In Sub1 l'fEMG a 512 Hz usa il passa-alto a 20 Hz perché Nyquist è
  256 Hz. L'EEG passa da 512 a 256 Hz con ricampionamento polifase e Kaiser β=5.
- I campioni EEG ANT sono trattati come volt e le epoche EEG sono salvate in
  µV. Negli XDF l'intestazione riporta `microvolts`. Il confronto su Sub5
  mostra deviazioni standard quasi un milione di volte maggiori nei MAT per
  canali con forme d'onda concordanti. Il canale GND è escluso dal riferimento
  medio, dall'ICA, dallo screening e dalle feature. [Confronto delle unità](wiki/concepts/protocollo-e-segnali.md).
- L'ICA usa Picard con lo stesso obiettivo di extended Infomax. Per ogni blocco
  usa CAR, un campione ogni otto per il fit, soglia di varianza PCA del 99,999%,
  tolleranza `1e-5` e fino a 500 iterazioni. ICLabel esclude componenti
  oculari, muscolari o di rumore di canale con probabilità
  almeno 0,8. Per le componenti con picco su T7/T8, FT7/FT8 o TP7/TP8, la soglia
  muscolare è 0,5. Questa regola automatizza la selezione temporale. ICLabel
  segnala che la banda EEG della traccia (0,5–70 Hz) differisce dalla banda
  d'ingresso raccomandata (1–100 Hz). [Picard](https://github.com/mind-inria/picard),
  [ICLabel](https://mne.tools/mne-icalabel/stable/generated/api/mne_icalabel.iclabel.iclabel_label_components.html).
- L'RMS fEMG usa una finestra centrata di 100 ms alla frequenza nativa. Per
  l'onset si cerca il primo superamento del 20% del picco entro ±0,5 s sul
  massimo fra gli envelope dei canali. Sono usati i timestamp sincronizzati
  e regolarizzati da pyxdf. Ogni epoca completa viene interpolata sulla griglia
  a partire dal riferimento, con estremi destri esclusi. Le righe dei marker
  collegano EEG e fEMG al blocco e al cue originali.
- Nel controllo storico all'onset su Sub5, 228 dei 299 marker con almeno
  un'epoca accettata superano la soglia entro i primi 5 ms della ricerca. Per
  questi marker il riferimento è vicino al limite di −0,5 s.
- Lo screening EEG applica ±100 µV dopo ICA. Per fEMG si calcola per soggetto
  la skewness corretta per bias dei canali sulle epoche concatenate. I picchi
  si confrontano con mediana e IQR di ciascun canale rimasto. Dopo le esclusioni
  gli envelope sono divisi per il massimo di ciascun canale sulle epoche
  accettate e diventano adimensionali.

### Scelte della classificazione e delle figure

Le docstring di [features.py](code/features.py) indicano righe sorgente,
assi, unità e traduzione degli indici. La corrispondenza vale a parità di epoche
e finestra in ingresso.

| Funzione Python | Operazione del MATLAB fornito | Sorgente MATLAB |
| --- | --- | --- |
| `femg_windows` | Media, massimo, ultimo meno primo campione e varianza campionaria con divisore `N−1`. Le colonne sono raggruppate per statistica, con 32 feature per otto canali. | [classifydata_emg.m](matlab%20code/classifydata_emg.m), righe 50–74 e 116–142 |
| `bandpower_features` | `log10` delle potenze assolute per canale nelle bande 0,5–4, 4–8, 8–13, 13–30 e 30–70 Hz. Periodogramma monolatero di Hamming con DFT lunga quanto la finestra e somma dei bin più vicini ai limiti, estremi inclusi. | [classifydata_emg_eeg.m](matlab%20code/classifydata_emg_eeg.m) e [MathWorks, `bandpower`](https://www.mathworks.com/help/signal/ref/bandpower.html) |
| `fusion_ends`, `fuse_features` | Conversione degli estremi tra frequenze e concatenazione delle quattro statistiche fEMG con le cinque log-potenze EEG. Python arrotonda il tempo trascorso dall'origine comune usando indici da zero. | [classifydata_emg_eeg.m](matlab%20code/classifydata_emg_eeg.m), righe 28–84 |

La fusione ritaglia le epoche EEG e fEMG accoppiate all'intervallo comune
da −2 a +2 s rispetto al cue, alle rispettive frequenze di campionamento.
[Verifica delle coppie](wiki/concepts/allineamento-trial.md).

Per Sub3 il caricatore legge i cue di `block1.xdf` e calcola il taglio a
900 s dal primo campione EEG sincronizzato. Scarta l'intero trial se
l'epoca EEG inizia prima dei 900 s. L'EEG inizia a cue −3 s e l'fEMG a cue −2 s.
Il filtro seleziona solo trial interi. Nei dati distribuiti esclude i
trial 1–83 di block1.
[Taglio di Sub3](wiki/project/questioni-aperte.md#q03---esclusione-temporale-di-sub3).

La sLDA riproduce il ramo predefinito di `lda_train.m` con la LDA
`lsqr` di scikit-learn e l'adattatore `MatlabQIS`. Per ogni fonema applica
`QIS(Y, 0)` alle feature nella scala di estrazione. Quando le feature
superano i trial del fonema, usa la SVD ridotta di `Y` per ricavare gli
autovalori positivi di `Y.T @ Y / n_c`. Per gli spettri quasi singolari e
quando i trial sono almeno tanti quanto le feature usa `shrinkage`.
L'adattatore moltiplica la stima per
`k * (n_c - 1) / (n - k)`. Con i prior uniformi `1/k` della LDA, il
peso effettivo è quello MATLAB `(n_c - 1) / (n - k)`, dove `n_c` è il
numero di righe di training del fonema, `n` è il totale delle righe e `k`
è il numero di classi. Il lockfile fissa `shrinkage` alla revisione
`4211a408`, confrontata con MATLAB anche sulla prima finestra fEMG
quasi singolare di Sub5. Le partizioni sono cinque fold stratificati per
soggetto, riusati nelle finestre scorrevoli.
[sLDA](code/slda.py), [validazione](wiki/concepts/validazione.md).

Con OpenBLAS, impostare `$env:OPENBLAS_NUM_THREADS = '1'` nella shell prima
del comando può ridurre il tempo di addestramento per queste dimensioni.
[Misure sugli input reali](wiki/log.md#2026-11-24-ingest--accelerazione-della-qis-nella-fusione).

I CSV della scansione a `tmax` riportano i risultati a 0,5 e 1 s. Per ciascun
metodo e durata, `tmax_s` indica il centro, rispetto al cue, della finestra con
accuracy media più alta sui cinque fold. Per ciascuna durata, la matrice
di confusione somma i conteggi dei fold della migliore finestra di ogni
soggetto elaborato. I file sono `fig_7_6_confusione_0p5s.png` per 0,5 s
e `fig_7_6_confusione.png` per 1 s.
Quando si elabora Sub5, il t-SNE mostra le feature in ingresso della migliore
finestra di 1 s del metodo scelto, con standardizzazione, inizializzazione
PCA e perplexity 30.

Il [test delle feature](tests/test_mat_classification.py) verifica l'ordine
MATLAB delle colonne, gli estremi delle finestre, le statistiche fEMG e le
log-potenze con una DFT calcolata per definizione. Lo stesso test controlla
caricamento, soglia EEG e ricostruzione degli indici fEMG.

## Riprodurre l'audit dei dati

Il gruppo opzionale `audit` contiene NumPy, SciPy e pyxdf:

```powershell
uv sync --locked --group audit
uv run --group audit python scripts/audit_data.py
```

Lo script legge tutti i file di `data/` e `matlab code/`, calcola gli hash
SHA-256 e analizza tutte le variabili dei MAT e tutti i campioni degli stream
XDF. Controlla valori non finiti, canali costanti, epoche nulle, numerosità
delle etichette, timestamp e conteggi dichiarati nei footer XDF. Genera `reports/data_inventory.json` e
verifica che dimensioni e date di modifica dei sorgenti restino invariate.
Il report Markdown interpreta questa scansione e non viene rigenerato dallo script.

La scansione legge circa 11 GB e può richiedere alcuni minuti. I MAT vengono
caricati un file alla volta; per gli XDF le statistiche sono calcolate su tutti
i campioni e si conservano in memoria solo gli estremi dei chunk numerici.
Gli originali non vengono modificati. Per scrivere il JSON altrove:

```powershell
uv run --group audit python scripts/audit_data.py --output reports/nuovo_inventario.json
```

Se la cache globale non è scrivibile, aggiungere `--cache-dir .uv-cache`
subito dopo `uv`.

## Wiki del progetto

La wiki è versionata in `wiki/` insieme al codice. Integra consegna, note del
dataset, codice MATLAB, audit e stato del codice Python. Il README della wiki
propone percorsi per consultare i metodi, le fonti e il registro delle analisi.
[Guida alla wiki](wiki/readme.md) · [Indice](wiki/index.md) · [Sintesi](wiki/overview.md).

Le [questioni aperte](wiki/project/questioni-aperte.md) conservano contraddizioni
e lacune; le [decisioni](wiki/project/decisioni.md) distinguono scelte adottate
e proposte. La prima compilazione usa lo snapshot dell'audit del 12 novembre
2026: non costituisce un nuovo audit dei segnali o un'esecuzione della baseline.

Le pagine della wiki collegano gli originali in `docs/`, `data/` e
`matlab code/` e gli artefatti derivati in `reports/`.
Lo [schema operativo](wiki/AGENTS.md) spiega come l'agente integra nuove fonti,
risponde con citazioni e mantiene indice, collegamenti e
[registro](wiki/log.md). Le istruzioni principali in `AGENTS.md` rimandano a
questo schema per le sessioni successive.

Quando aggiungi o aggiorni una fonte, chiedi all'agente di integrarla. Esempi:

- «Integra `docs/nuovo-articolo.pdf` nella wiki e aggiorna i concetti pertinenti».
- «Quali problemi impediscono di fondere EEG ed EMG? Cita le fonti della wiki».
- «Controlla la wiki: cerca contraddizioni, fonti cambiate e pagine da aggiornare».

Per il controllo automatico, senza dipendenze aggiuntive:

```powershell
uv run scripts/check_wiki.py
uv run python -m unittest discover -s tests
```

Il controllo verifica link locali, catalogazione, pagine orfane, frontmatter,
sezioni Fonti, registro e SHA-256 dei file nel
[manifesto](wiki/sources/manifest.json). Una fonte cambiata richiede rilettura
e integrazione prima di aggiornarne l'hash. Il controllo non rilegge i grandi
file XDF/MAT, non verifica anchor o URL remoti e non sostituisce la revisione
scientifica. I test usano piccoli file temporanei e non toccano il dataset.

Per usare Obsidian, apri come vault la **radice del progetto**, poi `wiki/index.md`:
i collegamenti a documenti e report resteranno all'interno del vault. Puoi
anche usare un normale editor Markdown e cercare con `rg -n "argomento" wiki`.

## Codice MATLAB fornito

Le note indicano `matlab code/combine_data2.m` come script principale.
`gtec_pipeline_eeg.m` contiene operazioni di estrazione e preprocessing.
Sono inclusi classificatori, stima della covarianza QIS, metriche, coordinate
degli elettrodi, l'importatore `load_xdf-1.11` e un toolbox ERDS.
Per risolvere i percorsi relativi `SubN/...`, usa `data/` come cartella
corrente di MATLAB e aggiungi `matlab code/` con le sue sottocartelle al path.

Il [report dedicato](reports/report_codice_matlab.md) distingue istruzioni
attive, alternative commentate e motivazioni dedotte. Include anche gli helper
EEGLAB e gli esempi GDF. L'analisi è statica: non sono state ricalcolate
prestazioni o mappe, e il tentativo di controllo MATLAB è stato fermato
dall'errore dei servizi MathWorks 5202 prima di avviare l'analizzatore.

Il codice richiede MATLAB e componenti esterni, tra cui EEGLAB e toolbox per
segnali e statistica. La distribuzione contiene riferimenti a file intermedi,
partizioni di cross-validation e funzioni non presenti: serve adattarla prima
di poter riprodurre l'intera baseline. I dettagli sono nel report. L'ambiente
`uv` gestisce esclusivamente la parte Python.

## Obiettivi e valutazione d'esame

La consegna propone quattro percorsi: feature engineering e rilevanza delle
feature, fusione multimodale, confronto tra classificatori e modelli sequenziali.
La baseline usa sLDA, finestre di 0,5 o 1 s e cross-validation a cinque fold.
Le analisi devono riportare weighted F1, matrici di confusione, numerosità,
variabilità tra soggetti e configurazione di validazione. Selezione delle
feature e ottimizzazione dei modelli devono restare nei dati di training.

## Gestione delle dipendenze

```powershell
uv add nome-pacchetto
uv add --dev nome-strumento
uv add --group audit nome-strumento-audit
```

Mantieni coerenti `pyproject.toml` e `uv.lock`. Conserva separati dati originali,
risultati derivati e codice Python; documenta filtri, unità, frequenze di
campionamento, esclusioni e semi casuali. `.venv` e le cache locali sono escluse
tramite `.gitignore`.
