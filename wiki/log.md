---
type: log
updated: 2026-11-18
status: active
---

# Registro della wiki

Cronologia append-only delle operazioni persistenti. Le regole e il formato
sono nello [schema](AGENTS.md); la navigazione per argomento è nell'[indice](index.md).

## [2026-11-17] ingest | Prima compilazione dalle fonti locali

Integrati [modello della wiki](sources/modello-llm-wiki.md),
[consegna](sources/consegna-esame.md), [audit](sources/audit-dati.md),
[note](sources/note-dataset.md), [codice MATLAB](sources/codice-matlab.md) e
[stato Python](sources/progetto-python.md).
Creati sintesi, concetti, stato, questioni aperte e decisioni; registrati i file
effettivamente usati nel manifesto delle fonti. Aggiornati README e istruzioni
del progetto per i workflow della wiki.

L'inventario usato è lo snapshot del 12 novembre 2026. Non sono stati rieseguiti
l'audit degli 11 GB, MATLAB o training; gli originali sono stati conservati.
La lettura della consegna ha incluso testo completo e controllo visivo di
tabelle e contenuti alle pp. 8-9. Le criticità di pairing e il percorso d'esame
restano aperti.

## [2026-11-17] lint | Verifica della prima versione

Superati i controlli di `scripts/check_wiki.py`: metadati, link locali, indice,
collegamenti in ingresso, sezioni Fonti, formato del registro e SHA-256 dei
22 file associati alle sei schede fonte. Superati i 12 test mirati dello
strumento, inclusi rilevamento di fonti cambiate, link mancanti, pagine orfane,
metadati invalidi, errori del manifesto e codice di uscita della CLI.

Comandi eseguiti con cache locale:

```powershell
uv --cache-dir .uv-cache run --locked scripts/check_wiki.py
uv --cache-dir .uv-cache run --locked python -m unittest discover -s tests -v
uv --cache-dir .uv-cache run --locked main.py
```

Avvio del progetto riuscito. Percorsi, dimensioni e date di modifica dei 102
file preesistenti in `data/`, `docs/` e `reports/` coincidono prima e dopo il
lavoro. Per i raw questo è un confronto dei metadati, non un ricalcolo degli
hash o un nuovo audit numerico. Nessuna dipendenza aggiunta; nessun training.
Riviste le distinzioni fra protocollo nominale, snapshot dell'audit, comportamento
letto nel codice e proposte. Le questioni Q01-Q08 restano aperte.

## [2026-11-17] query | Report completo sul codice MATLAB

Prodotto il [report in due parti](../reports/report_codice_matlab.md): quadro
generale della pipeline e 41 schede, una per ogni sorgente `.m`. Letti tutti
i sorgenti di Processing, comprese funzioni locali, importatore XDF e toolbox
ERDS/EEGLAB. Lo [snapshot del codice](../reports/matlab_code_inventory.json)
registra 41 file, 9.338 righe e 363.035 byte con hash e dichiarazioni principali.

Aggiornati [fonte MATLAB](sources/codice-matlab.md),
[preprocessing](concepts/preprocessing-e-feature.md),
[validazione](concepts/validazione.md), [allineamento](concepts/allineamento-trial.md),
[questioni aperte](project/questioni-aperte.md), indice, README e relativa
[scheda Python](sources/progetto-python.md). Aggiunte Q09-Q11 su centratura
QIS, inferenza ERDS e origine temporale della fusione, senza accettare nuove
decisioni sperimentali. Il manifesto include i sorgenti effettivamente letti
e i due nuovi artefatti derivati.

Nessun raw o sorgente MATLAB modificato; nessun nuovo audit dei segnali,
preprocessing, training o dato di performance. Il tentativo di `checkcode`
con MATLAB R2026a è stato fermato all'avvio dai servizi MathWorks, errore
5202, dopo avere risolto il percorso non scrivibile delle preferenze usando
una cartella locale. L'analizzatore non è stato eseguito; i rilievi restano
statici e non certificano il comportamento runtime.

## [2026-11-17] lint | Verifica del report MATLAB e delle fonti estese

Superato `uv --cache-dir .uv-cache run --locked scripts/check_wiki.py`:
struttura, collegamenti, indice e hash delle fonti risultano coerenti. Il
manifesto conserva sei schede e 59 registrazioni di file, inclusi tutti i
41 sorgenti MATLAB e i due nuovi artefatti; aggiornato l'hash del README
dopo la documentazione del report.

Controlli mirati della documentazione: 41 schede M01-M41 per 41 sorgenti,
96 collegamenti locali del report, cinque incongruenze fra nomi di file e
funzioni principali, conteggi e SHA-256 dei sorgenti invariati. Distinta la
funzione locale `CalcSpectrum` dalla funzione principale di uno script.
Verificate su piccoli esempi la formula dell'accuracy, dimensioni delle
feature, tempi del taglio MRCP e duplicati del montage ERDS. Non sono test
del runtime MATLAB o dei segnali. Avvio `uv --cache-dir .uv-cache run --locked
main.py` riuscito. Nessuna dipendenza o logica applicativa modificata.

## [2026-11-17] query | Report completo sul codice MATLAB

Prodotto il [report in due parti](../reports/report_codice_matlab.md): quadro
generale della pipeline e 41 schede, una per ogni sorgente `.m`. La lettura
statica comprende nucleo sperimentale, classificatori, QIS, importatore XDF,
toolbox ERDS, template GDF e helper EEGLAB. L'[inventario del codice](../reports/matlab_code_inventory.json)
registra 41 file, 9.338 righe, 363.035 byte e i relativi hash.

Estesa la [scheda MATLAB](sources/codice-matlab.md) a tutti i sorgenti letti
e ai due artefatti derivati. Aggiornati [preprocessing](concepts/preprocessing-e-feature.md),
[allineamento](concepts/allineamento-trial.md), [validazione](concepts/validazione.md),
[questioni aperte](project/questioni-aperte.md), indice, README e
[scheda Python](sources/progetto-python.md). Aggiunte Q09 sulla centratura
di QIS, Q10 su baseline e inferenza ERDS e Q11 sull'origine temporale della
fusione; nessuna scelta scientifica è stata approvata o risolta per supposizione.

Le nuove evidenze distinguono istruzioni attive, blocchi commentati e motivazioni
dedotte. Non sono stati eseguiti preprocessing, training, ICA o un nuovo audit
dei segnali. Il tentativo di avviare `checkcode -id` con MATLAB R2026a si è
fermato prima dell'analizzatore: prima preferenze non scrivibili, poi errore
dei servizi MathWorks 5202 usando preferenze locali. Non si dichiara una
verifica runtime o del parser. I sorgenti originali sono stati conservati.

## [2026-11-17] query | Ripetibilità di ICA e movement onset dal testo

Riletti i §§6.1 e 6.3 della [consegna](sources/consegna-esame.md), con
estrazione del testo e verifica visiva delle pp. 4-6, inclusa la figura 7.1.
Confrontati il caricamento dell'intermedio ICA e il blocco onset di
`gtec_pipeline_eeg.m`, righe 67 e 131-150. Il testo permette di ripetere
il protocollo generale ICA, ma non elenca criteri/soglie di rifiuto,
algoritmo/parametri o componenti rimosse per registrazione. Per l'onset
fornisce invece una regola operativa: circa ±0,5 s dal cue e primo
superamento del 20% del massimo EMG nella finestra. Restano dettagli
implementativi da dichiarare, come aggregazione dei canali e trial non validi.

Aggiornati la scheda della consegna, [preprocessing](concepts/preprocessing-e-feature.md),
[allineamento](concepts/allineamento-trial.md), Q05 nelle
[questioni aperte](project/questioni-aperte.md) e [indice](index.md), distinguendo
reimplementazione del metodo e identità numerica con gli artefatti originali.
Corretta l'interpretazione troppo restrittiva della risposta sull'onset:
l'incompletezza dello script non implica assenza della regola nel PDF.
Nessun protocollo sperimentale adottato, preprocessing o training eseguito.

Eseguito `uv --cache-dir .uv-cache run --locked scripts/check_wiki.py`:
il controllo segnala soltanto `Fonte cambiata: data/Recordings/Processing/combine_data2.m`.
Il file corrente ha 25.908 byte e SHA-256
`8820f49dd831f5470ef8b0266d2ca92519742f95bbc6f82e955e0efc81402e94`,
contro 25.899 byte e SHA-256
`07ae5d47dfb514926d311fc4ba65682f2a580b27b26c5d93c099bb9b01a1cab4`
dello snapshot. Anche le varianti dei soli fine-riga LF/CRLF non recuperano
l'hash registrato. Riletto il sorgente corrente; senza una copia testuale
del vecchio file non viene dichiarata una differenza semantica puntuale.
Aggiunto un avviso nella [scheda MATLAB](sources/codice-matlab.md).

Gli hash della consegna e di `gtec_pipeline_eeg.m` coincidono con il manifesto;
le evidenze della query provengono da queste fonti invariate. Conservati
sorgenti, report MATLAB, inventario e manifesto degli hash; non aggiornati
per nascondere la segnalazione. Nessuna dipendenza aggiunta o modifica al
codice Python; nessun nuovo audit dei segnali.

## [2026-11-18] query | Variabili MAT dei soggetti

Inventariati i 18 MAT estratti di Sub1–Sub9 con `scipy.io.whosmat`. La
lettura dei soli vettori di etichette con `scipy.io.loadmat` conferma i
conteggi e le sequenze discusse nell'[audit](sources/audit-dati.md).
Tutti i vettori di classe risultano `double` in `whosmat`. SciPy restituisce
`uint8` con le opzioni predefinite e `float64` con `mat_dtype=True`.

Nel [MAT EEG di Sub4](../data/Recordings/Sub4/EEGextracted2.mat) è stato
cercato il campione a 0 s di ogni epoca `_mo` nella variante allineata al
cue, usando i canali MATLAB 1, 2, 6 e 23. La ricerca ha coperto tutta la
finestra per il MRCP e ±1 s dal cue per l'EEG a 256 Hz. Dopo la
traslazione è stata verificata l'uguaglianza esatta sull'intervallo
sovrapposto e sui 64 canali. Tutte le 150 epoche di ciascuna variante
`_mo` corrispondono in ordine alle epoche 151–300 della rispettiva
variante allineata al cue.

Aggiornati [protocollo e segnali](concepts/protocollo-e-segnali.md),
[allineamento](concepts/allineamento-trial.md) e [indice](index.md).
Prima e dopo l'aggiornamento, `uv run scripts/check_wiki.py` ha segnalato
solo la difformità di hash già registrata per `combine_data2.m`.

## [2026-11-18] decision | Riproduzione Python della baseline del problema

Implementati i §§6–7 dagli XDF con due punti d'ingresso e seme predefinito 42.
Il confronto di scala XDF/MAT su Sub5 ha indicato volt per i campioni EEG ANT.
Le epoche salvate e la soglia EEG usano µV. Il fit ICA usa Picard in modalità
extended Infomax. Il secondo blocco di Sub9 ha raggiunto la tolleranza in
204 iterazioni dopo l'aumento del limite. [Preprocessing](../preprocessing/main.py),
[classificazione](../classification/main.py), [scala EEG](concepts/protocollo-e-segnali.md),
[decisione D03](project/decisioni.md), [scelte e comandi](../README.md#riprodurre-la-baseline-del-problema).

Eseguiti i due script su Sub1–Sub10 con cue. Conservate 2.400 epoche EEG e
1.923 fEMG. Per la fusione su Sub5, Sub6, Sub8 e Sub9 sono stati usati 831
trial accoppiati. `results/classification/cue/all/` contiene 66 risultati
per soggetto, otto riepiloghi per metodo e durata e le sei figure 7.2–7.7.
L'accuracy media dei massimi a 0,5 s per i quattro soggetti della fusione è
69,26% in questa esecuzione. La variante onset su Sub5 conserva 297 epoche
EEG e 221 fEMG, di cui 219 accoppiate. Su 299 marker con almeno un'epoca,
228 riferimenti cadono entro 5 ms dal limite iniziale della ricerca.
[Identità dei trial](concepts/allineamento-trial.md), [valutazione](concepts/validazione.md).

Verificati `uv sync --locked`, `uv run main.py`, i 12 test esistenti e i
comandi completi di preprocessing e classificazione. I controlli mirati
coprono unità e soglia EEG, finestre fEMG, bande, calcolo sLDA, indici dei
marker, tabelle e figure. La riga di Sub5 a cue si riproduce nel lancio
rapido e in quello aggregato. `uv run scripts/check_wiki.py` continua a
segnalare la difformità di hash di `combine_data2.m` descritta in precedenza.
