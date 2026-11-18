# Biosensors and Biosignal

Progetto del corso Biosensors and Biosignal sulla classificazione di cinque
fonemi mediante EEG e EMG facciale (fEMG), singolarmente e in combinazione.
L'ambiente Python è gestito con `uv`; i dati e il codice MATLAB forniti sono
conservati in `data/Recordings/`.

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
- Documentazione d'esame, registrazioni XDF, epoche MATLAB e strumenti MATLAB
  di riferimento presenti.
- Audit Python dei file disponibile in `scripts/audit_data.py`, con risultati
  in `reports/data_inventory.json`.
- Wiki locale in `wiki/`, già popolata con fonti, sintesi, questioni aperte e
  istruzioni di manutenzione per l'agente.
- La pipeline Python riproduce il preprocessing e la baseline della descrizione
  del problema, con un punto d'ingresso per ciascuna fase.

## Struttura

```text
.
├── AGENTS.md                 # Istruzioni per gli agenti
├── README.md
├── llm-wiki.md               # Modello generale da cui deriva la wiki
├── pyproject.toml            # Metadati e dipendenze Python
├── uv.lock
├── .python-version          # Python 3.12
├── main.py                   # Punto di ingresso iniziale
├── preprocessing/
│   └── main.py               # Filtri, ICA, allineamento e screening delle epoche
├── classification/
│   ├── main.py               # Avvio della baseline e salvataggio dei risultati
│   ├── features.py           # fEMG, MRCP e bandpower
│   ├── slda.py               # sLDA a finestre scorrevoli e cinque fold
│   └── plots.py              # Figure 7.2–7.7 della baseline
├── docs/
│   └── Exam_B&B_2026.pdf      # Consegna e descrizione dello studio (21 pagine)
├── data/
│   └── Recordings/
│       ├── readme.md
│       ├── Sub0/             # Registrazioni di prova
│       ├── Sub1/ ... Sub10/   # Registrazioni e, quando presenti, epoche estratte
│       └── Processing/       # Script MATLAB, importatore XDF e toolbox ERDS
├── scripts/
│   ├── audit_data.py         # Inventario e controlli sui dati originali
│   └── check_wiki.py         # Link, metadati e snapshot delle fonti della wiki
├── reports/
│   ├── data_report.md        # Report interpretato, in italiano
│   ├── data_inventory.json   # Dimensioni, hash, variabili, stream e controlli
│   ├── report_codice_matlab.md  # Panoramica e analisi dettagliata dei 41 file
│   └── matlab_code_inventory.json  # Snapshot del codice MATLAB analizzato
├── results/                  # Epoche, tabelle e figure generate localmente
├── wiki/
│   ├── AGENTS.md             # Schema e workflow della base di conoscenza
│   ├── index.md              # Catalogo e punto di ingresso
│   ├── overview.md           # Sintesi del progetto
│   ├── log.md                # Registro cronologico append-only
│   ├── sources/              # Schede fonte e manifesto SHA-256
│   ├── concepts/             # Protocollo, preprocessing, allineamento, validazione
│   └── project/              # Stato, roadmap, decisioni e questioni aperte
└── tests/
    └── test_check_wiki.py     # Casi mirati sul controllo della wiki
```

## Dati disponibili

`data/` contiene 99 file, inclusi 21 XDF e 18 MAT di epoche EEG/EMG relativi
a Sub1-Sub9. Un ulteriore MAT è una colormap del toolbox, non una registrazione.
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
uv run main.py
```

`uv sync` crea o aggiorna `.venv` usando `uv.lock`; `uv run` usa l'ambiente
automaticamente, senza attivazione manuale. L'avvio di `main.py` stampa un
messaggio di conferma.

## Riprodurre la baseline del problema

I due script seguono i §§6–7 della consegna. Senza argomenti elaborano Sub5 con
allineamento al cue e producono tutte le tipologie di figura richieste.
[Descrizione del problema](docs/Exam_B&B_2026.pdf#page=4).

```powershell
uv run preprocessing/main.py
uv run classification/main.py
```

Per la coorte completa, passa gli stessi soggetti ai due script.

```powershell
uv run preprocessing/main.py 1 2 3 4 5 6 7 8 9 10
uv run classification/main.py 1 2 3 4 5 6 7 8 9 10
```

`--alignment onset` usa l'onset fEMG come riferimento in entrambe le fasi.
Con `--seed` si cambia il seme, che vale 42 per impostazione predefinita.
Il preprocessing salva un `.npz` per soggetto in
`results/preprocessing/cue/` o `results/preprocessing/onset/`. La classificazione
legge quelle epoche e scrive `accuracies.csv`, `summary.csv` e i PNG in
`results/classification/<allineamento>/<soggetti>/`. La cartella è `Sub5`
per l'avvio rapido e `all` per il comando con l'intera coorte.

### Scelte del preprocessing

- Si usano gli XDF `block*.xdf` di Sub1–Sub10. Per Sub3, block1, il taglio dei
  primi 900 s parte dal primo campione EEG e precede filtri e ICA. Sub2
  contribuisce solo EEG nella variante cue. In Sub4 l'fEMG proviene da block2.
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
- Nel controllo con `--alignment onset` su Sub5, 228 dei 299 marker con almeno
  un'epoca accettata superano la soglia entro i primi 5 ms della ricerca. Per
  questi marker il riferimento è vicino al limite di −0,5 s. Il cue è il
  riferimento predefinito della baseline.
- Lo screening EEG applica ±100 µV dopo ICA. Per fEMG si calcola per soggetto
  la skewness corretta per bias dei canali sulle epoche concatenate. I picchi
  si confrontano con mediana e IQR di ciascun canale rimasto. Dopo le esclusioni
  gli envelope sono divisi per il massimo di ciascun canale sulle epoche
  accettate e diventano adimensionali.

### Scelte della classificazione e delle figure

- Per fEMG la slope è la differenza fra ultimo e primo campione divisa per
  il tempo tra i due. La varianza è calcolata con divisore N. Per MRCP si
  applica il passa-basso a 5 Hz e si ricampiona a 16 Hz. La bandpower assoluta
  (µV²) è la media del quadrato del segnale CAR filtrato per banda sull'epoca.
  Le bande in Hz sono 0,5–4, 4–7, 8–12, 13–30 e 30–70. Il filtro per banda
  usa il contesto dell'epoca e la media usa i soli campioni della finestra.
- Le finestre di 0,5 e 1 s avanzano di un campione alla frequenza delle feature.
  Nella fusione, limitata a Sub5, Sub6, Sub8 e Sub9 come nella tabella 7.2, le
  finestre scorrono sulla griglia EEG a 256 Hz nell'intervallo comune `[-2, 2)` s.
  L'inizio fEMG è il campione nativo più vicino. Si concatenano fEMG e bandpower
  assoluta sullo stesso marker XDF.
- La sLDA usa covarianza pooled entro classe con shrinkage fisso di 0,1 verso
  l'identità scalata e prior empiriche. La standardizzazione è stimata nel
  training di ogni fold. I cinque fold stratificati per soggetto sono riusati
  in tutte le finestre dello stesso insieme di trial. `tmax` è il centro della
  prima finestra con accuracy media massima. I risultati ai massimi sono
  descrittivi della scansione, che usa gli stessi fold per scegliere il tempo.
  Il livello casuale nominale per cinque classi è 20%.
- I MRCP medi e i topoplot assegnano lo stesso peso a ogni soggetto. I topoplot
  MRCP vanno da −0,5 a +1 s a passi di 0,125 s. Nelle mappe EEG-BP ciascuna
  banda è divisa per la somma delle cinque potenze nella finestra di 1 s a
  `tmax` del soggetto. Le matrici sommano le predizioni dei fold dei soggetti
  disponibili fra Sub5, Sub6, Sub8 e Sub9 a `tmax` (MRCP 0,5 s, altre modalità
  1 s). Il t-SNE usa Sub5, le stesse durate a `tmax`, feature standardizzate,
  inizializzazione PCA e perplexity 30.

## Riprodurre l'audit dei dati

Il gruppo opzionale `audit` contiene NumPy, SciPy e pyxdf:

```powershell
uv sync --locked --group audit
uv run --group audit python scripts/audit_data.py
```

Lo script legge tutti i file di `data/`, calcola gli hash SHA-256, analizza tutte
le variabili dei MAT e tutti i campioni degli stream XDF. Controlla valori non
finiti, canali costanti, epoche nulle, numerosità delle etichette, timestamp e
conteggi dichiarati nei footer XDF. Genera `reports/data_inventory.json` e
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

Apri l'[indice](wiki/index.md) o la [sintesi](wiki/overview.md). La wiki integra
consegna, note del dataset, codice MATLAB, audit e stato del codice Python.
Le [questioni aperte](wiki/project/questioni-aperte.md) conservano contraddizioni
e lacune; le [decisioni](wiki/project/decisioni.md) distinguono scelte adottate
e proposte. La prima compilazione usa lo snapshot dell'audit del 12 novembre
2026: non costituisce un nuovo audit dei segnali o un'esecuzione della baseline.

I file in `docs/` e `data/Recordings/` restano gli originali. Le pagine della
wiki li collegano senza duplicarli; `reports/` conserva i risultati derivati.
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

`data/Recordings/Processing/combine_data2.m` è indicato dalle note come script
principale; `gtec_pipeline_eeg.m` contiene operazioni di estrazione e preprocessing.
Sono inclusi classificatori, stima della covarianza QIS, metriche, coordinate
degli elettrodi, l'importatore `load_xdf-1.11` e un toolbox ERDS.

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
