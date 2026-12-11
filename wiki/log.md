---
type: log
updated: 2026-12-11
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

Nel [MAT EEG di Sub4](../data/Sub4/EEGextracted2.mat) è stato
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
204 iterazioni dopo l'aumento del limite. [Preprocessing](../README.md#provenienza-delle-epoche-python),
[classificazione](../code/main.py), [scala EEG](concepts/protocollo-e-segnali.md),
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

## [2026-11-18] decision | Rimozione del preprocessing Python

Rimosso lo script di estrazione dagli XDF con le dipendenze `mne-icalabel`,
`onnxruntime` e `python-picard`. Gli `.npz` già generati sono conservati come
input della classificazione Python esistente. Il README documenta i comandi
attuali e la revisione Git del preprocessing storico. Aggiornati la
[decisione D04](project/decisioni.md#d04---rimozione-del-preprocessing-python),
l'[indice](index.md), le pagine collegate e il manifesto della
[fonte Python](sources/progetto-python.md).

Verificati `uv sync --locked` in un ambiente isolato, `uv run main.py`,
`classification/main.py --help` e i 12 test. Nella `.venv` locale Windows ha
bloccato la rimozione di un residuo di `flatbuffers`. La sincronizzazione con
`--inexact` ha confermato i pacchetti richiesti. Il controllo della wiki
segnala solo la difformità di hash preesistente di `combine_data2.m`.

## [2026-11-18] decision | Classificazione dai MAT e formule MATLAB

Aggiunto il [caricatore MAT](../code/mat_data.py) e portate le
[feature MATLAB](../code/features.py) con finestre inclusive,
ordine delle colonne MRCP, varianza fEMG con divisore N−1 e log-potenze da
periodogramma di Hamming. Le docstring e la [tabella del README](../README.md#scelte-della-classificazione-e-delle-figure)
indicano le istruzioni sorgente, le scelte di ingresso e la finestra fissa
EEG-BP. La sLDA è quella Python. Aggiornati [D05](project/decisioni.md),
[preprocessing](concepts/preprocessing-e-feature.md), [validazione](concepts/validazione.md),
[allineamento](concepts/allineamento-trial.md), questioni aperte, indice e
manifesto della fonte Python.

Il confronto sugli otto XDF di Sub5, Sub6, Sub8 e Sub9 ha verificato
l'ordine delle 1.200 epoche per modalità. Il riferimento fEMG segue lo
spostamento dalle epoche EEG cue a `_mo` con scarto assoluto massimo di 15 ms
sulla griglia del confronto. Il caricatore ricostruisce dagli stessi MAT le
righe fEMG ridotte e gli spostamenti da usare per la fusione al cue.
[Metodo e limiti](concepts/allineamento-trial.md#coppie-nella-classificazione-dai-mat).

Completata la classificazione di Sub1–Sub9, con 2.337 epoche EEG, 1.942 fEMG
e 945 coppie per la fusione. Verificate 62 righe per soggetto, otto righe di
riepilogo e sei PNG in `results/classification/mat/cue/all/`. La prova onset
su Sub2, Sub4 e Sub5 ha segnalato la mancanza di `_mo` per Sub2 e prodotto
12 righe per Sub4 e Sub5. Passati `uv run main.py` e tutti i 20 test. Su
finestre campione di Sub5 il confronto indipendente ha dato ordine MRCP
identico e scarti assoluti massimi di 3,14 × 10⁻¹⁵ per fEMG e 2,53 × 10⁻¹⁴
per log-bandpower. [Test](../tests/test_mat_classification.py).

MATLAB ha restituito l'errore 5202 all'avvio durante il tentativo di
confronto numerico nativo. `uv run scripts/check_wiki.py` segnala la
difformità preesistente dell'hash di `combine_data2.m`.

## [2026-11-18] query | Ricalcolo della maschera degli outlier fEMG

Su Sub5, Sub6, Sub8 e Sub9 confrontate le righe effettive di `envrm`,
ricostruite dalle forme d'onda, con le maschere ottenute applicando ai
picchi di `env` salvato la regola `mediana + 9 × IQR`, per blocco e per
soggetto. Il ricalcolo per blocco coincide solo per Sub6. Il ricalcolo per
soggetto cambia la selezione di tutti e quattro. Il controllo è stato
eseguito con `uv`, su epoche ed etichette dei MAT, senza ricalcolare gli
inviluppi dagli XDF. Verificata anche l'uguaglianza EEG cue/onset sulle
sovrapposizioni dei trial 151–300 di Sub4. Aggiornati
[allineamento](concepts/allineamento-trial.md), [Q02](project/questioni-aperte.md)
e [indice](index.md). Il controllo della wiki segnala la difformità
preesistente dell'hash di `combine_data2.m`.

## [2026-11-18] query | Riferimento temporale dei MAT fEMG

Letto il percorso attivo di `combine_data2.m`. Per la classificazione fEMG
usa `MATclass_env` dopo il ricalcolo degli outlier. `MATclass_envrm` alimenta
skewness e kurtosis attraverso `EMGout`. La funzione di fusione riceve
l'array fEMG dal chiamante. [Sorgente MATLAB](../matlab%20code/combine_data2.m).

Esteso il confronto dei MAT con gli XDF a Sub1, Sub3, Sub4 e Sub7. Le
900 epoche aggiuntive confermano il riferimento fEMG all'onset EEG `_mo`.
Per Sub3/block1 il riscontro usa l'RMS dal segnale filtrato in continuo.
Il riferimento assoluto di Sub2 resta indeterminato. Verificata anche la
coincidenza delle finestre `envrm` con le rispettive finestre `env` per le
1.942 epoche ridotte. Aggiornati [allineamento](concepts/allineamento-trial.md),
[protocollo](concepts/protocollo-e-segnali.md) e [indice](index.md). Il
controllo della wiki segnala la difformità di hash preesistente per
`combine_data2.m`.

## [2026-11-18] ingest | Assi delle epoche nella classificazione Python

Il [caricatore](../code/mat_data.py) conserva l'ordine MATLAB
canali × campioni × trial anche durante lo screening EEG e l'allineamento.
Le [feature](../code/features.py) producono una matrice con un
trial per riga. Nei grafici le medie per fonema occupano l'ultimo asse.
Aggiornati [README](../README.md), [fonte Python](sources/progetto-python.md),
[preprocessing](concepts/preprocessing-e-feature.md), indice e manifesto.

Verificati l'avvio con `uv run main.py` e tutti i 20 test. Su Sub5 al cue,
le feature delle finestre selezionate, le predizioni, le tabelle e i sei PNG
coincidono prima e dopo il refactor. I campioni e le etichette caricati per
Sub1 e Sub2 al cue e per Sub4 all'onset coincidono. Il controllo della wiki
segnala la difformità di hash preesistente di `combine_data2.m`.

## [2026-11-18] query | Recupero del ritardo onset–cue dai MAT

Ispezionati con `scipy.io.whosmat` i 18 MAT EEG e fEMG di Sub1–Sub9.
Con `uv` e una lettura indipendente del caricatore, cercato lo zero delle
2.100 epoche EEG `_mo` nelle rispettive epoche EEG cue, usando quattro canali
per trovare il candidato e tutti i 64 per verificare la sovrapposizione
esatta. Per Sub4 sono state usate le righe cue 151–300 (indici MATLAB).
Sub1 raggiunge +129 campioni a 256 Hz. Per Sub5, Sub6, Sub8 e Sub9 gli
estremi sono −128 e +128 campioni. La copertura comune nominale in tempo
cue è [−1,5, +1,5] s per questi quattro soggetti. Il riscontro usa i MAT
e le verifiche XDF già documentate per la provenienza delle coppie.
La prova separata di `load_subject(5)` termina su `pair` non definita.
Aggiornati [allineamento](concepts/allineamento-trial.md) e [indice](index.md).
Il controllo della wiki segnala hash difformi già presenti per
`classification/mat_data.py` e `combine_data2.m`.

## [2026-11-19] decision | Fusione su otto soggetti e taglio temporale di Sub3

Il [caricatore](../code/mat_data.py) legge EEG cue e `_mo`, ricava
gli offset campione per campione e interseca le righe EEG screenate con
`MATclass_env`. Ritaglia entrambe le modalità alla copertura comune e
converte gli estremi delle finestre in tempo dall'origine comune. Sub2 è
escluso e Sub4 usa il blocco 2 per le coppie. Aggiornati [D06](project/decisioni.md)
e [allineamento](concepts/allineamento-trial.md).

Letto `Sub3/block1.xdf` con pyxdf, con timestamp sincronizzati. I 150 marker
coincidono per ordine ed etichette con le prime epoche EEG dei MAT. La
selezione a 900 s esclude 83 trial in tutte le modalità. Il trial 83
ha una coda EEG oltre il limite e l'fEMG termina prima del limite. La regola
del 50% fEMG o 70% EEG si applica all'eventuale taglio parziale e scarta il
trial quando si raggiunge una delle due soglie.
[Q03](project/questioni-aperte.md#q03---esclusione-temporale-di-sub3).

`uv run main.py` e i 21 test passano. Il controllo sui dati reali recupera
1.822 coppie al cue, di cui 181 per Sub3, e verifica il caricamento
all'onset per Sub3 e Sub4. Aggiornati [README](../README.md),
[fonte Python](sources/progetto-python.md), [indice](index.md) e manifesto.
La classificazione completa al cue salta Sub2 e produce 64 righe di
accuracy e sei PNG in una cartella temporanea. I conteggi di fusione
coincidono per le durate di 0,5 e 1 s.
Il controllo della wiki segnala la difformità preesistente di
`combine_data2.m`.

## [2026-11-19] query | Replica del preprocessing fEMG dagli XDF

Con `uv` e SciPy, ricostruiti i due array fEMG di Sub1 e Sub3–Sub9 da 14 XDF.
Il calcolo commentato di `onset` e l'epocatura attorno al relativo indice
riproducono i centri delle 2.100 epoche. La soglia IQR applicata ai picchi
prima della normalizzazione seleziona le stesse 1.807 epoche ridotte.
Lo scarto assoluto massimo sui campioni normalizzati è 1,74 × 10⁻⁹.
Il confronto usa i MAT distribuiti come riferimento. Il tentativo di avvio
nativo di MATLAB ha restituito l'errore 5202.
[Procedura](concepts/preprocessing-e-feature.md#replica-degli-inviluppi-femg-dagli-xdf),
[codice di riferimento](../matlab%20code/gtec_pipeline_eeg.m).

Aggiornati [indice](index.md), [allineamento](concepts/allineamento-trial.md)
e [questioni Q02 e Q05](project/questioni-aperte.md). L'avvio Python passa.
Il controllo della wiki segnala hash difformi per `combine_data2.m` e
`classification/mat_data.py`.

## [2026-11-19] decision | Esclusione conservativa di Sub3/block1

Il [caricatore MAT](../code/mat_data.py) esclude l'intero trial
quando l'EEG, il MRCP o l'fEMG iniziano prima di 900 s dal primo campione
EEG sincronizzato. Usa cue −3 s per EEG e MRCP e onset −2 s per l'fEMG.
La classificazione riceve epoche integre. Il [test di confine](../tests/test_mat_classification.py)
esclude anche il trial con cue a 902,5 s e conserva quello il cui EEG
inizia a 900 s. [D07](project/decisioni.md#d07---esclusione-dei-trial-interi-di-sub3)
sostituisce la selezione parziale.

L'avvio Python e il test di Sub3 passano. La suite passa 20 test su 21.
Il test di Sub4 all'onset riproduce lo stesso errore osservato prima
della modifica. Su Sub3, i trial 1–83 di block1 sono esclusi e restano
217 epoche fEMG complete e 181 coppie al cue dopo lo screening EEG.
La classificazione completa di Sub3 al cue produce otto righe di risultati
e cinque PNG in una cartella temporanea.
Aggiornati [README](../README.md), [indice](index.md),
[fonte Python](sources/progetto-python.md) e manifesto. Il controllo
della wiki segnala la difformità preesistente di `combine_data2.m`.

## [2026-11-19] decision | Dieci canali dello scalpo per la ricerca degli offset

`recover_onset_samples` estrae 10 dei 63 canali dello scalpo senza
ripetizione, una volta per soggetto. `--seed` controlla l'estrazione e i
fold, con valore predefinito 42. L'offset è confermato sui campioni
sovrapposti di tutti i 64 canali. [Allineamento](concepts/allineamento-trial.md).

Sui 2.100 trial dei MAT, gli offset con semi 42 e 17 coincidono con
quelli ottenuti usando i quattro canali fissi. Passano l'avvio Python,
la verifica dell'opzione `--seed` e il test mirato della selezione.
La suite conferma l'errore preesistente del test onset su Sub4, che passa
il parametro `alignment` rimosso dal caricatore. Aggiornati
[README](../README.md), [indice](index.md), [fonte Python](sources/progetto-python.md)
e manifesto. Il controllo della wiki segnala la difformità preesistente
di `combine_data2.m`.

## [2026-11-19] query | Verifica degli offset per tutti i trial disponibili

Eseguito `load_subject` con il seme predefinito 42 su Sub1 e Sub3–Sub9.
Confrontato il campione a zero di ciascuna epoca EEG `_mo` con tutte le
259 posizioni di ricerca nell'EEG al cue, su tutti i 63 canali dello scalpo.
In ognuno dei 2.100 trial il candidato accettato coincideva su tutti i
63 canali e ogni altro candidato su zero, perciò qualsiasi estrazione di
10 canali produce lo stesso offset sui dati verificati.

Controllati gli offset dopo la selezione dei trial e il ritaglio delle
1.822 coppie EEG–fEMG conservate. Per Sub2 confermate l'assenza della
variabile `MATclasseeg_mo` e l'esclusione dal caricatore.
Aggiornati [allineamento](concepts/allineamento-trial.md) e [indice](index.md).
Il controllo della wiki segnala la difformità preesistente di `combine_data2.m`.

## [2026-11-19] decision | Ritagli per coppia e scansione al cue

`align_fusion_epochs` produce due liste di ritagli EEG e fEMG. Le lunghezze
e gli inizi sul tempo del cue si calcolano separatamente per ogni coppia.
`analyze_fusion` converte l'inizio comune in indici locali dei ritagli.
Limita la scansione alle finestre presenti in tutte le coppie, così i trial
e i fold restano gli stessi durante il confronto.
[Caricatore](../code/mat_data.py), [classificazione](../code/main.py).

Verificati ritagli sintetici di lunghezze diverse e il confronto esatto
dei campioni per tutte le 1.822 coppie reali. La fusione di Sub4 completa
le scansioni da 0,5 e 1 s con 145 coppie e picchi sul tempo del cue.
L'avvio Python passa e la suite passa 20 test su 21. Il test Sub4 in
modalità onset riproduce l'errore preesistente sulla firma di `load_subject`.
Aggiornati [README](../README.md), [allineamento](concepts/allineamento-trial.md),
[indice](index.md), [fonte Python](sources/progetto-python.md) e manifesto.
Il controllo della wiki segnala l'hash preesistente di `combine_data2.m`.

## [2026-11-23] ingest | Gestione dei thread nella classificazione

La classificazione lascia i pool di thread alle impostazioni predefinite
delle librerie numeriche. `uv` rimuove `threadpoolctl` dalle dipendenze
dirette e lo conserva nel lockfile tramite scikit-learn. Il t-SNE usa
`n_jobs=1` per la ricerca dei vicini. Aggiornati la
[scheda Python](sources/progetto-python.md), l'[indice](index.md) e il
[manifesto](sources/manifest.json).

`uv sync --locked` riesce in un ambiente temporaneo pulito. Per la `.venv`
locale è servito `--inexact` dopo un errore di accesso nella rimozione di un
pacchetto extra. `uv pip check` segnala i metadati incompleti di `mne-icalabel`
e `flatbuffers` nella `.venv` locale.

Passano l'avvio con `uv run main.py`, il controllo di `--help` e l'esclusione
di Sub2. La classificazione di Sub1 al cue genera due CSV con otto righe di
dati ciascuno e cinque PNG in una cartella temporanea. La suite passa 20 test
su 21 e riproduce il `TypeError` preesistente su `alignment` nel test di Sub4.
Il controllo della wiki segnala la difformità preesistente di `combine_data2.m`.

## [2026-11-23] decision | Replica della sLDA MATLAB

Portato il ramo sLDA predefinito di `lda_train.m`, con QIS sul secondo
momento di ciascun fonema, pooling pesato e prior uguali. I discriminanti
usano le feature nella scala di estrazione. Aggiornati
[README](../README.md), [validazione](concepts/validazione.md),
[D08](project/decisioni.md#d08---slda-come-nei-sorgenti-matlab),
[Q09](project/questioni-aperte.md#q09---centratura-della-matrice-usata-dalla-lda),
[scheda Python](sources/progetto-python.md), indice e manifesto.

Passano `uv run main.py` e i due test mirati su stima, coefficienti,
punteggi e predizioni. A 0,5 s, su un fold di EEG-BP e fEMG di Sub1 e Sub4,
punteggi e predizioni coincidono con le formule MATLAB valutate con
autodecomposizione completa in Python. Sub5 al cue completa le due durate
per tutti i metodi e produce due CSV e sei PNG in una cartella temporanea.
L'avvio nativo di MATLAB si ferma con l'errore MathWorks 5202. La suite
passa 22 test su 23 e conferma l'errore preesistente del test di Sub4
su `load_subject(alignment=...)`. Il controllo della wiki segnala la
difformità preesistente di `combine_data2.m`.

## [2026-11-23] query | Confronto nativo della sLDA su Sub5

Eseguiti `lda_train.m`, `QIS.m` e `lda_predict.m` in MATLAB R2026a
(26.1.0.3203278) con la licenza locale. Il confronto usa le feature MAT
di Sub5, le finestre selezionate dal porting corrente per 0,5 e 1 s e
gli stessi cinque fold stratificati con seme 42. EEG-BP segue l'estremo
fisso. L'alternativa Python usa `LinearDiscriminantAnalysis` con
risolutore `lsqr`, QIS con `k=0`, prior uniformi e lo stesso pooling
di MATLAB. [Sorgenti MATLAB](sources/codice-matlab.md),
[QIS Python](https://github.com/Jebel-Quant/shrinkage/blob/main/src/shrinkage/nonlinear/qis.py),
[Q09](project/questioni-aperte.md#q09---centratura-della-matrice-usata-dalla-lda).

Accuracy media sui cinque fold, uguale nei due ambienti per ogni
combinazione di modalità e durata.

| Metodo | 0,5 s | 1 s |
| --- | ---: | ---: |
| EEG-MRCP | 39,74% | 36,31% |
| EEG-BP | 39,72% | 54,82% |
| fEMG | 45,33% | 47,33% |
| Fusione | 55,44% | 61,64% |

Coincidono 2.352 predizioni fuori campione. Il massimo scarto assoluto
fra i punteggi è 3,12 × 10⁻⁷ per fEMG a 1 s. Il riscontro riguarda
il classificatore su ingressi condivisi, con `tmax` selezionato una volta
tramite la scansione Python. Aggiornati indice, validazione e Q09.

## [2026-11-23] decision | Integrazione di MatlabQIS

La classificazione usa `LinearDiscriminantAnalysis` con il risolutore
`lsqr` e l'adattatore `MatlabQIS`. `uv` fissa la dipendenza Git
`shrinkage` alla revisione `4211a408`. Il pacchetto lavora sulla
covarianza completa nello spazio delle feature per ogni fonema.
[D09](project/decisioni.md#d09---slda-scikit-learn-con-matlabqis),
[implementazione](../code/slda.py), [lockfile](../uv.lock).

La revisione `014591ed` rifiutava la prima finestra fEMG da 0,5 s di Sub5
nel secondo fold. Per il fonema 2, MATLAB trova un autovalore minimo
positivo di circa 1,53 × 10⁻¹⁶ e completa il fold con accuracy del 15%.
La revisione fissata riproduce le classi di quel fold e tutte le 2.352
predizioni del confronto precedente con MATLAB R2026a, con accuracy
uguali in tutte le otto combinazioni. Un test di regressione copre
il caso di un autovalore positivo piccolo.
[Test sLDA](../tests/test_mat_classification.py),
[confronto nativo](#2026-11-23-query--confronto-nativo-della-slda-su-sub5).

`uv sync --locked` riesce in un ambiente isolato. L'installazione nella
`.venv` locale usa `--inexact` perché Windows blocca la rimozione di
metadati residui di `mne-icalabel`. Passano `uv run main.py` e i tre test
sLDA. La suite passa 23 test su 24 e conferma il `TypeError` preesistente
su `alignment` nel test di Sub4. Il controllo wiki segnala l'hash
preesistente di `combine_data2.m`.

La classificazione completa di Sub5 al cue genera due CSV e sei PNG.
Tutti gli otto `tmax` e le accuracy coincidono con quelli del confronto
nativo. La prova dura 1.064 s con un thread BLAS impostato nel solo
processo di verifica.

## [2026-11-23] decision | Riorganizzazione della repo

Il codice Python della classificazione è in `code/`. Le cartelle
`Sub0`–`Sub10` sono in `data/` e la distribuzione MATLAB è in `matlab code/`
con le sottocartelle originali. Rimossa la cartella locale `results/` con
57 file generati. `uv run code/main.py` la crea al salvataggio.
[Apertura e comandi](../README.md), [stato](project/stato-e-roadmap.md).

Aggiornati i percorsi nei report, negli inventari e nel manifesto. I conteggi,
le misure e gli hash degli inventari provengono dagli snapshot esistenti.
Verificati i 99 percorsi, i byte dei 58 originali tracciati e l'esclusione
da Git dei 39 XDF e MAT dei soggetti. L'avvio Python, l'aiuto della
classificazione e il caricamento dei MAT di Sub1 e di `locs.ced` riescono.
La suite passa 23 test su 24 e riproduce il `TypeError` preesistente di
Sub4 su `alignment`. Il controllo della wiki segnala la difformità
preesistente di `combine_data2.m`. [Audit](sources/audit-dati.md),
[scheda MATLAB](sources/codice-matlab.md).

## [2026-11-24] ingest | Salvataggio delle epoche fEMG in MATLAB

`EMG_preproc.m` legge gli XDF da `data/SubN/` e usa i blocchi con campioni
fEMG. Filtra e normalizza ogni blocco, poi concatena le epoche e salva un MAT
v7 per soggetto in `results/emg_preproc/`. Ogni trial conserva etichetta e
numero di blocco. [Script](../code/EMG_preproc.m),
[formato](concepts/preprocessing-e-feature.md#estrazione-femg-in-matlab)
e [avvio](../README.md#estrarre-le-epoche-femg-in-matlab).

La prova su XDF reali in MATLAB R2026a legge 150 epoche per Sub1 dal blocco 1,
150 per Sub4 dal blocco 2 e 300 per Sub5 dai due blocchi. Verificati ordine di
blocchi ed etichette, dimensioni e lettura del MAT v7 con SciPy. La prova ha
usato sostituzioni temporanee delle funzioni dei toolbox per controllare
lettura, concatenazione e salvataggio. La verifica numerica dei filtri
richiede Signal Processing Toolbox e il lettore XDF usa Statistics and
Machine Learning Toolbox. Passa l'avvio Python. Il controllo della wiki
segnala la difformità preesistente di `combine_data2.m`.

## [2026-11-24] decision | Classificazione delle epoche fEMG con IQR

`EMG_preproc.m` stima mediana + 9 × IQR dei picchi per blocco, fonema
e canale prima della normalizzazione. Salva l'inviluppo ripulito
`MATclass_envrm`, le sue etichette `mark` e la maschera sugli indici
originali di blocco e trial. `--emg-iqr` usa questi MAT per fEMG e
fusione al cue e scrive le tabelle sotto `results/classification/mat-iqr/`.
La fusione interseca le righe sopravvissute allo screening EEG e all'IQR
fEMG. Il taglio temporale di Sub3 si applica alle righe originali.
[Estrazione](concepts/preprocessing-e-feature.md#estrazione-femg-in-matlab),
[abbinamento](concepts/allineamento-trial.md#epoche-femg-con-pulizia-iqr)
e [comando](../README.md#classificazione-con-femg-ripulito-via-iqr).

Verificati in MATLAB la soglia, il rifiuto per canale e la normalizzazione
della selezione con ingressi sintetici. La prova su XDF di Sub4 e Sub5
ha usato sostituti temporanei per i filtri e le funzioni dei toolbox
assenti. Python carica i MAT di prova, verifica gli abbinamenti e riporta
il riferimento al cue anche per fEMG. I 2 test IQR passano e la suite
passa 25 test su 26. Il test onset di Sub4 riproduce l'errore preesistente
su `alignment`. Il controllo della wiki segnala la difformità preesistente
di `combine_data2.m`.

## [2026-11-24] decision | IQR dopo il preprocessing fEMG

La correzione sostituisce il filtro per blocco durante l'estrazione.
`EMG_preproc.m` salva `MATclass_env`, `markers`, `trial_blocks` e `Fs`
nel formato precedente. Con `--emg-iqr`, Python legge gli inviluppi
normalizzati, applica il taglio di Sub3 e calcola la soglia sui picchi
di tutti i blocchi disponibili del soggetto per fonema e canale. Le
quartili usano il metodo midpoint di MATLAB. La fusione al cue
interseca le righe fEMG selezionate con le righe EEG dopo lo screening.
[Riferimento MATLAB](../matlab%20code/combine_data2.m),
[caricatore](../code/mat_data.py) e [comando](../README.md#classificazione-con-femg-ripulito-via-iqr).

Passano l'avvio Python e i tre test IQR. I test coprono le quartili,
la disuguaglianza stretta, i blocchi riuniti dopo il taglio di Sub3 e
l'abbinamento del secondo blocco di Sub4. La suite passa 26 test su 27
e riproduce l'errore preesistente del test onset di Sub4. Il controllo
wiki segnala la difformità preesistente di `combine_data2.m`.

## [2026-11-24] decision | Nome del percorso dei MAT fEMG preprocessati

`emg_preproc_dir` indica la cartella dei MAT prodotti da `EMG_preproc.m`.
L'opzione `--emg-iqr` seleziona questi MAT e fa applicare l'IQR al
caricamento. Passano l'avvio, l'aiuto della CLI e 26 test su 27.
Il test onset di Sub4 riproduce l'errore preesistente. Il controllo
wiki segnala la difformità preesistente di `combine_data2.m`.
[Caricatore](../code/mat_data.py), [scheda Python](sources/progetto-python.md).

## [2026-11-24] decision | Percorso Python al cue

Adottata [D10](project/decisioni.md#d10---classificazione-al-cue). La
classificazione usa EEG e MRCP dei MAT distribuiti e le epoche fEMG al
cue generate da `EMG_preproc.m`. Applica l'IQR dopo il caricamento.
Rimosso il percorso basato sulle epoche all'onset e sul recupero degli
offset. La fusione ritaglia i trial accoppiati a un intervallo comune.
[Comando](../README.md#riprodurre-la-baseline-del-problema),
[caricatore](../code/mat_data.py) e [abbinamento](concepts/allineamento-trial.md#epoche-femg-con-pulizia-iqr).

Passano tutti i 24 test, l'avvio Python e la CLI. Una prova con MAT
sintetici su Sub1 e una finestra per scansione ha generato due CSV con
tempi al cue e cinque PNG. Il controllo wiki segnala la difformità
preesistente di `combine_data2.m`.

## [2026-11-24] decision | Avvio della sola fusione EEG–fEMG

`code/main.py` valuta le coppie di epoche al cue con finestre di 0,5 e 1 s.
Salva i CSV di fusione, la matrice di confusione a 1 s e, per Sub5, il
t-SNE a 1 s. I soggetti privi di coppie utilizzabili sono esclusi.
[Comando](../README.md#riprodurre-la-baseline-del-problema),
[classificazione](../code/main.py) e [figure](../code/plots.py).

Passano i 24 test e l'avvio Python. La prova con MAT sintetici per
Sub5 e una finestra per durata produce due CSV di fusione e i due
grafici attesi. Verificata l'uscita senza scritture quando mancano
coppie. Il controllo wiki segnala la difformità preesistente
di `combine_data2.m`.

## [2026-11-24] ingest | Primo run della fusione al cue

Il run della pipeline attuale ha usato 1.586 coppie di trial da Sub1 e
Sub3–Sub9 per ciascuna durata. I MAT EEG distribuiti sono stati elaborati
con CAR e soglia ±100 µV. La replica SciPy 1.18.1 e PyXDF 1.18.0 di
`EMG_preproc.m` ha generato i MAT fEMG al cue dagli XDF. Il caricatore ha
applicato il taglio per Sub3 e la pulizia IQR per fonema e canale.
[Caricamento](../code/mat_data.py), [preprocessing fEMG](../code/EMG_preproc.m).

La scansione ha valutato 897 finestre di 0,5 s e 769 finestre di 1 s per
soggetto con sLDA, QIS e pooling MATLAB. I cinque fold stratificati hanno
usato seed 42. L'accuracy media per soggetto è del 61,07% con DS di 9,98
punti percentuali a 0,5 s e del 66,10% con DS di 13,22 punti a 1 s. Le
predizioni out-of-fold corrette sono rispettivamente 988 e 1.078 su 1.586.
Le stime sono esplorative perché `tmax` è scelto sugli stessi fold valutati
e l'IQR usa le etichette prima della partizione.
[Classificazione](../code/main.py), [sLDA](../code/slda.py).

In `results/run-early-fusion/` sono salvati il file `prestazioni.xlsx`,
il CSV delle predizioni e tre PNG con le matrici per coorte e soggetto.
La QIS è stata calcolata sulla matrice di Gram dei trial e il sistema sLDA
risolto con Cholesky. Il confronto con il percorso standard conferma
tutte le 3.172 predizioni delle 16 finestre selezionate.

Il controllo sugli artefatti esportati riconcilia le 18 matrici Excel con
il CSV e verifica i totali, le frazioni per riga e le formule del riepilogo.
I tre PNG sono leggibili. Il controllo della wiki segnala la difformità
preesistente dell'hash di `matlab code/combine_data2.m`.

## [2026-11-24] ingest | Preprocessing fEMG in MATLAB

Installati Signal Processing Toolbox e Statistics and Machine Learning
Toolbox 26.1 nell'installazione MATLAB R2026a con MATLAB Package Manager.
Il comando `run('code/EMG_preproc.m')` dalla radice del progetto è terminato
con codice di uscita 0. Ha salvato un MAT in `results/emg_preproc/SubN/`
per ciascuno degli otto soggetti previsti. [Script](../code/EMG_preproc.m).

Le epoche al cue sono 2.100 prima del taglio temporale e dell'IQR. Sub1 ha
150 epoche dal blocco 1 a 512 Hz, Sub4 ne ha 150 dal blocco 2 a 2.400 Hz
e gli altri sei soggetti ne hanno 300 ciascuno da entrambi i blocchi a
2.400 Hz. Il caricatore Python conferma le coppie blocco-marker rispetto
alle righe EEG originali. Controllate anche le dimensioni degli array e
la presenza di valori finiti negli inviluppi.
[Caricatore](../code/mat_data.py), [formato](concepts/preprocessing-e-feature.md#estrazione-femg-in-matlab).

Il controllo della wiki segnala i riferimenti al `main.py` di radice,
assente nel checkout, e la difformità già registrata per
`matlab code/combine_data2.m`.

## [2026-11-24] ingest | MAT fEMG nelle cartelle dei soggetti

Spostati gli otto MAT del preprocessing MATLAB in
`data/SubN/EMG_preproc.mat`. Lo script MATLAB scrive nella cartella da
cui legge gli XDF. Il caricatore cerca il MAT fEMG accanto ai MAT EEG
e MRCP. [Script](../code/EMG_preproc.m), [caricatore](../code/mat_data.py),
[comandi](../README.md#estrarre-le-epoche-femg-in-matlab).

Il caricamento con i percorsi predefiniti è riuscito per tutti gli otto
soggetti e ha prodotto 1.586 coppie dopo le selezioni. Passano tutti i
24 test e l'help della CLI. Il controllo wiki segnala i riferimenti al
`main.py` di radice assente e l'hash preesistente di `combine_data2.m`.

## [2026-11-24] decision | Rimozione del ramo EEG a 16 Hz

La pipeline Python carica `MATclasseeg` e `markers` dai MAT EEG. Rimossi
la struttura dati, l'estrazione delle feature temporali e le figure del
ramo a 16 Hz. Le fixture EEG dei test contengono le due variabili lette
dal caricatore. [Caricatore](../code/mat_data.py), [feature](../code/features.py),
[figure](../code/plots.py), [test](../tests/test_mat_classification.py).

Il confronto prima e dopo la rimozione conferma campioni, etichette, frequenze
e indici delle 1.586 coppie allineate negli otto soggetti. Passano i 24 test
e l'help della CLI. Il controllo della wiki segnala i riferimenti al
`main.py` di radice assente e la difformità preesistente di `combine_data2.m`.

## [2026-11-24] decision | Matrici di confusione per entrambe le durate

Il comando di fusione esporta una matrice aggregata per durata. Ogni matrice
somma i conteggi delle predizioni out-of-fold della miglior finestra di
quella durata per ciascun soggetto. I PNG sono `fig_7_6_confusione_0p5s.png`
per 0,5 s e `fig_7_6_confusione.png` per 1 s.
[Comando](../code/main.py), [grafici](../code/plots.py).

Una prova dell'esportazione con predizioni sintetiche per due soggetti
verifica i conteggi e la presenza dei due PNG. Passano tutti i 24 test.
Il controllo wiki segnala i riferimenti al `main.py` di radice assente e
l'hash preesistente di `combine_data2.m`.

## [2026-11-24] ingest | Avvio Python e verifica completa su Sub5

I comandi d'avvio nel README, in `AGENTS.md` e nella wiki usano
`code/main.py`. Rimossa dal manifesto la voce del precedente script di
controllo dell'ambiente. [README](../README.md#ambiente-e-avvio),
[istruzioni di progetto](../AGENTS.md), [comando Python](../code/main.py).

Il comando standard di fusione è stato eseguito su Sub5 con i MAT reali
e i pool BLAS limitati a un thread. Ha classificato 224 coppie per durata
e ha terminato con codice 0 dopo circa 34 minuti. Verificati i due CSV,
le due matrici di confusione e il t-SNE in
`results/classification/mat-iqr/cue/Sub5/`. L'accuracy media dei fold è
del 57,55% a 0,5 s e del 63,40% a 1 s.

Passano i 24 test, il controllo delle dipendenze richieste e l'help della
CLI. Verificato anche l'export delle topografie con dati di prova e una
configurazione MNE temporanea. Il controllo wiki segnala soltanto la
difformità preesistente dell'hash di `combine_data2.m`.

## [2026-11-24] ingest | Accelerazione della QIS nella fusione

Lo stimatore `MatlabQIS` ottiene lo spettro positivo dalla SVD ridotta
quando la matrice contiene più feature che trial. Applica il contributo
QIS delle direzioni nulle tramite un termine diagonale. La routine
`shrinkage` gestisce le matrici con almeno tanti trial quante feature e
gli spettri quasi singolari. [sLDA](../code/slda.py),
[validazione](concepts/validazione.md), [README](../README.md#scelte-della-classificazione-e-delle-figure).

Confrontate 48 finestre reali, tre per durata su ciascuno degli otto
soggetti, con i cinque fold a seme 42. Coincidono le 9.516 predizioni
out-of-fold e i massimi fra le finestre campionate. Con un thread BLAS,
il tempo della sLDA è passato da 47,45 a 12,58 s. Le scansioni campionate,
inclusa l'estrazione delle feature, sono passate da 77,88 a 43,71 s.
Su una finestra reale di Sub5 il tempo mediano della sLDA aggiornata è
0,289 s con un thread OpenBLAS e 0,475 s con i 16 predefiniti, su tre prove.

Passano i 24 test e l'help della CLI. Il controllo wiki segnala soltanto
la difformità preesistente dell'hash di `combine_data2.m`.

## [2026-11-27] query | Controlli e verifiche nei sorgenti

Il [report dei controlli](../reports/report_controlli.md), collegato
dall'[indice](index.md), censisce validazioni strutturali, selezioni sui
segnali, controlli numerici e diagnostica nei 52 sorgenti Python, MATLAB e C.
L'analisi parte dal [caricamento delle epoche](../code/mat_data.py), comprende
gli script di [audit](../scripts/audit_data.py) e [lint](../scripts/check_wiki.py)
e verifica i sorgenti MATLAB nelle loro posizioni attuali.

Passano l'help della CLI, i 24 test e le prove sintetiche su struttura del MAT,
intervallo comune, finestre e finitezza delle feature. Il lint della wiki
riproduce la sola difformità preesistente dello SHA-256 di
[combine_data2.m](../matlab%20code/combine_data2.m). I controlli MATLAB
sono descritti sulla base dei sorgenti. Le evidenze sui dati reali restano
quelle dei run sopra documentati.

## [2026-11-27] query | Estremi delle bande nella bandpower

In [Python](../code/features.py) `argmin` associa ciascun estremo al bin
più vicino. Nel sorgente locale di MATLAB R2026a, a partire dalla cartella
di installazione `toolbox/signal/signal/bandpower.m`, righe 136–190,
il bin inferiore è l'ultimo con `f ≤ fMin` e il bin superiore è il primo
con `f ≥ fMax`. La [documentazione web MathWorks](https://www.mathworks.com/help/signal/ref/bandpower.html)
descrive l'approssimazione per rettangoli e gli estremi come bin più vicini.
La differenza osservata nel sorgente locale è registrata in
[Q06](project/questioni-aperte.md#q06---definizione-delle-bande-e-delle-feature).

Su un coseno sintetico di 129 campioni a 256 Hz, con frequenza al terzo bin
(5,953 Hz), la log-potenza delta vale −1,17073 in Python e −0,36404
ricalcolando sulla stessa PSD con la regola del sorgente MATLAB. Il
[test Python della bandpower](../tests/test_mat_classification.py) passa.
Il confronto nativo si è fermato all'avvio di MATLAB con errore 5202.
Il lint della wiki riproduce i cinque scostamenti SHA-256 rilevati prima
di questo aggiornamento.

## [2026-11-28] ingest | Mid fusion con latenti sLDA

Aggiunta l'opzione `--fusion mid` al [comando di classificazione](../code/main.py).
Per ciascun fold e finestra, i contrasti della sLDA producono una base per
modalità. La sLDA finale classifica la concatenazione dei latenti fEMG ed
EEG. Documentati [D11](project/decisioni.md#d11---mid-fusion-con-latenti-slda),
[validazione](concepts/validazione.md#mid-fusion-con-latenti-slda),
[snapshot Python](sources/progetto-python.md) e
[avvio](../README.md#eseguire-la-mid-fusion). La rilettura delle fonti Python
include le rimozioni dei controlli nel commit `5d20d5c`.

Passano 26 test e l'help della CLI. Verificati entrambi i metodi sui MAT
di Sub5 con 224 coppie, cinque fold comuni a seme 42 e tre finestre per
ciascuna durata. La prova ha controllato la selezione di `tmax` come massimo
fra le finestre campionate e la scrittura dei due CSV e dei tre PNG in
cartelle temporanee.

Il lint della wiki rileva la sola difformità SHA-256 preesistente di
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-11-28] query | Tempi di mid ed early fusion su Sub9

Il conteggio di `load_subject` dopo le selezioni ha dato 129 coppie per
Sub1, 178 per Sub3, 125 per Sub4, 224 per Sub5, 230 per Sub6, 225 per Sub7,
207 per Sub8 e 268 per Sub9. Il massimo è Sub9, con 288 epoche EEG dopo
lo screening e 280 fEMG dopo la pulizia IQR. [Caricatore](../code/mat_data.py).

Su Intel Core i5-1240P, la mid fusion è partita alle 22:59:38 e la early
fusion alle 23:17:11, dopo la chiusura della mid fusion. I due comandi
hanno usato le stesse 268 coppie al cue, EEG a 256 Hz, fEMG a 2.400 Hz,
finestre di 0,5 e 1 s e cinque fold stratificati con seme 42. OpenBLAS e
OpenMP sono stati limitati a un thread. I tempi comprendono l'avvio del
comando, il caricamento dei MAT, la classificazione e il salvataggio.
[Validazione](concepts/validazione.md#mid-fusion-con-latenti-slda).

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
uv --cache-dir .uv-cache run --locked --offline code/main.py 9 --fusion mid --seed 42
uv --cache-dir .uv-cache run --locked --offline code/main.py 9 --fusion early --seed 42
```

| Metodo | Tempo totale | Accuracy a 0,5 s | Accuracy a 1 s | Cartella dei risultati |
| --- | ---: | ---: | ---: | --- |
| Mid fusion | 1.053,021 s | 79,11% | 86,93% | `results/classification/mat-iqr/cue/mid/Sub9/` |
| Early fusion | 1.088,375 s | 69,41% | 79,49% | `results/classification/mat-iqr/cue/Sub9/` |

Entrambi i comandi sono terminati con codice 0. Per ciascun metodo sono
stati verificati i conteggi e la coerenza di `accuracies.csv` e
`summary.csv` e l'integrità dei due PNG delle matrici di confusione.
Il controllo della wiki rileva la difformità SHA-256 già registrata per
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-11-29] query | Ripetizione su Sub9 con alimentatore

La mid fusion è partita alle 00:09:47 e la early fusion alle 00:20:30,
dopo la chiusura della mid fusion. Windows riportava alimentazione da
rete all'avvio, dopo il caricamento, alla fine di ogni scansione e a
chiusura di entrambi i run. Il report storico della batteria ha restituito
accesso negato e l'alimentazione del run di riferimento resta da confermare.
[Prima misura](#2026-11-28-query--tempi-di-mid-ed-early-fusion-su-sub9).

La prova ha usato le stesse 268 coppie al cue, le finestre di 0,5 e 1 s,
cinque fold stratificati con seme 42 e un thread per OpenBLAS e OpenMP.
È stata invocata `main.main()` con `9 --fusion mid --seed 42` e poi
`9 --fusion early --seed 42`. `RESULTS` è stato impostato nel processo su
`results/classification/mat-iqr/cue/ac-2026-11-29_000947/`. I tempi
includono avvio, caricamento dei MAT, classificazione e salvataggio.
[Classificazione](../code/main.py).

| Metodo | Riferimento del 28 novembre | Con alimentatore | Riduzione misurata |
| --- | ---: | ---: | ---: |
| Mid fusion | 1.053,021 s | 642,710 s | 410,311 s (38,97%) |
| Early fusion | 1.088,375 s | 355,240 s | 733,135 s (67,36%) |
| Totale | 2.141,396 s | 997,950 s | 1.143,446 s (53,40%) |

Entrambi i run sono terminati con codice 0. I due CSV di ciascun metodo
coincidono con quelli precedenti e i quattro PNG delle matrici di
confusione sono integri. Il controllo della wiki rileva la difformità
SHA-256 già registrata per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-11-29] query | Effetto dei thread numerici su Sub9

Sul portatile alimentato da rete, `analyze_fusion` ha usato le 268 coppie
EEG–fEMG di Sub9 con cinque fold stratificati e seme 42. Per ciascuna
durata di 0,5 e 1 s sono state prese sei finestre a posizioni distribuite
con `np.linspace(0, len(eeg_ends) - 1, 6, dtype=int)`. I tempi misurano
estrazione delle feature e classificazione dopo il caricamento e
l'allineamento delle epoche. [Classificazione](../code/main.py).

Ogni configurazione è stata misurata tre volte variando l'ordine.
`threadpoolctl` ha impostato e verificato il limite di entrambi i pool
OpenBLAS e del pool OpenMP VCOMP. La tabella riporta il tempo mediano per
le 12 finestre di ciascun metodo.

| Thread per pool | Mid fusion | Early fusion |
| ---: | ---: | ---: |
| 1 | 4,032 s | 4,002 s |
| 2 | 4,315 s | 4,317 s |
| 4 | 4,477 s | 4,479 s |
| 8 | 4,533 s | 4,559 s |
| 16 | 4,622 s | 4,604 s |

Un thread è stato il più rapido per entrambi i metodi in ogni replica.
Il tempo mediano con 16 thread è aumentato del 14,6% per la mid fusion
e del 15,0% per la early fusion. Per ogni metodo e durata coincidono
`tmax` e le predizioni della finestra selezionata in tutte le prove.
[Scansione](../code/slda.py).

Il controllo della wiki rileva la difformità SHA-256 già registrata per
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-11-29] query | Picco di RAM su Sub9

Mid ed early fusion sono state avviate in processi Python distinti e
sequenziali con `main.main()`, un thread per pool numerico, seme 42 e i MAT
reali di Sub9. Ogni processo ha caricato le 268 coppie, classificato sei
finestre per durata con i cinque fold della pipeline e salvato CSV e
figure in una cartella temporanea. Le finestre sono quelle del
[confronto sui thread](#2026-11-29-query--effetto-dei-thread-numerici-su-sub9).

La misura usa il working set del processo Python. Windows riporta la RAM
residente corrente in `WorkingSetSize` e il massimo dall'avvio del
processo in `PeakWorkingSetSize`.
[Contatori di Windows](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters).

| Metodo | RAM a fine caricamento | Picco fino al caricamento | Picco della prova |
| --- | ---: | ---: | ---: |
| Mid fusion | 566,34 MiB | 1.356,56 MiB | 1.487,39 MiB |
| Early fusion | 566,57 MiB | 1.356,79 MiB | 1.487,32 MiB |

In entrambi i processi il picco finale è stato raggiunto nelle scansioni
e il contatore ha mantenuto quel valore fino al termine del salvataggio.
I due processi sono terminati con codice 0. I valori sono misure delle
esecuzioni campionate dedicate alla RAM. [Elaborazione](../code/main.py).

Il controllo della wiki rileva la difformità SHA-256 già registrata per
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-11-29] query | Due processi in parallelo per la fusione

Sul portatile con 15,71 GiB di RAM fisica utilizzabile e 16 processori
logici, `main.main()` ha elaborato Sub9 con mid ed early fusion in
processi distinti e un thread per OpenBLAS e OpenMP. Ciascun processo ha
caricato le stesse 268 coppie, valutato 16 finestre distribuite lungo
la scansione per ciascuna durata, usato seme 42 e salvato i CSV e i PNG.
La prova ha impiegato cartelle temporanee e ha incluso avvio, caricamento,
classificazione e salvataggio. [Comando](../code/main.py).

| Processi contemporanei | Tempo per completare entrambi i metodi | Mediana | RAM di sistema disponibile minima osservata |
| ---: | --- | ---: | ---: |
| 1 | 33,470 s e 33,073 s | 33,271 s | 3,058 GiB |
| 2 | 18,841 s e 18,244 s | 18,543 s | 1,840 GiB |

L'ordine delle prove era 1, 2, 2, 1. Il tempo mediano con due processi
si è ridotto del 44,3%. I CSV coincidono per metodo fra tutte le prove.
Il picco residente per processo era circa 1,45 GiB. Nel controllo di Sub3
con early fusion, il caricamento dell'XDF e la scansione campionata delle
178 coppie hanno raggiunto 1,022 GiB di picco residente.
[Caricatore](../code/mat_data.py).

Con la disponibilità di RAM osservata all'avvio delle prove, circa
4,5 GiB, il confronto supporta due processi simultanei. La CLI attuale
può eseguire un comando per metodo sulla coorte, scorrendo Sub1 e Sub3–Sub9
in ciascun processo. Gli aggregati sono salvati in `cue/all/` e
`cue/mid/all/` sotto `results/classification/mat-iqr/`.
[Salvataggio](../code/main.py).

Il controllo della wiki rileva la difformità SHA-256 già registrata per
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-11-29] ingest | Late fusion con soft voting

Il comando `uv run code/main.py 5 --fusion late` usa due sLDA con QIS
per fold e finestra e assegna ogni trial al fonema con la probabilità
media più alta. Le probabilità EEG e fEMG hanno peso 0,5 ciascuna.
La valutazione usa le coppie al cue e la scansione comune delle finestre.
[Classificazione](../code/main.py), [predittore](../code/slda.py),
[decisione D12](project/decisioni.md#d12---late-fusion-con-soft-voting).

Verificati l'help della CLI e i 27 test automatici, incluso un caso in cui
il fonema scelto dal voto è il secondo più probabile per entrambe le
modalità. La prova della CLI con i MAT reali di Sub5 ha usato 224 coppie,
sei finestre distribuite lungo la scansione per ciascuna durata di
0,5 e 1 s, cinque fold e seme 42. Verificati i due CSV e i tre PNG
delle matrici di confusione e del t-SNE in una cartella temporanea.

Aggiornati [README](../README.md#eseguire-la-late-fusion),
[validazione](concepts/validazione.md#late-fusion-con-soft-voting),
[stato](project/stato-e-roadmap.md), [scheda Python](sources/progetto-python.md),
[manifesto](sources/manifest.json) e [indice](index.md).
Il controllo della wiki rileva la difformità SHA-256 già presente
prima della modifica per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-02] ingest | Fusione con latenti EEG

Il comando `uv run code/main.py 5 --fusion eeg-latent` stima la
proiezione EEG sul training di ogni finestra e fold. La sLDA finale
classifica i latenti EEG insieme alle feature fEMG originali.
[Predittore](../code/slda.py), [validazione](concepts/validazione.md#fusione-con-latenti-eeg),
[decisione D13](project/decisioni.md#d13---fusione-con-latenti-eeg).

Verificati l'help della CLI e i 28 test automatici. La prova della CLI
su 50 coppie sintetiche usa una finestra per durata di 0,5 e 1 s e cinque
fold con seme 42. Verificati i due fit per fold, due CSV e tre PNG
prodotti in una cartella temporanea.

Aggiornati [README](../README.md#eseguire-la-fusione-con-latenti-eeg),
[stato](project/stato-e-roadmap.md), [scheda Python](sources/progetto-python.md),
[manifesto](sources/manifest.json) e [indice](index.md).
Il controllo della wiki segnala la difformità SHA-256 già registrata
per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-02] query | Scansione completa della fusione con latenti EEG

La CLI ha valutato 1.586 coppie al cue per durata su Sub1 e Sub3–Sub9,
con cinque fold stratificati, seme 42 e un thread per OpenBLAS e OpenMP.
L'EEG è campionato a 256 Hz e l'fEMG a 512 Hz per Sub1 e a 2.400 Hz
per gli altri soggetti. [Comando](../code/main.py),
[preparazione delle epoche](../README.md#riprodurre-la-baseline-del-problema).

Il primo avvio si è fermato sulla prima finestra da 0,5 s di Sub5.
La matrice di un fonema, con 39 trial e 36 feature, aveva un valore
singolare minimo di circa 5,13 × 10⁻⁸. L'autovalore minimo del suo
secondo momento risultava negativo per arrotondamento. La correzione
ripete QIS nella base dei vettori singolari quando la stima di riferimento
restituisce valori non finiti. Verificati 29 test e la finestra di Sub5.
[Stimatore](../code/slda.py), [test](../tests/test_mat_classification.py).

Il rilancio è terminato con codice 0. Le accuracy a `tmax` sono massimi
esplorativi della scansione, riassunti tra i soggetti.

| Finestra | Accuracy media | Deviazione standard | `tmax` medio dal cue |
| ---: | ---: | ---: | ---: |
| 0,5 s | 62,55% | 11,89 punti percentuali | 0,220 s |
| 1 s | 67,26% | 13,58 punti percentuali | 0,260 s |

Verificati 16 record in `accuracies.csv`, i corrispondenti aggregati in
`summary.csv` e l'integrità dei due PNG delle confusioni e del t-SNE di
Sub5. I file sono in `results/classification/mat-iqr/cue/eeg-latent/all/`.
Il controllo della wiki segnala la difformità SHA-256 già registrata
per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-05] ingest | Classificazione EEG e fEMG sui trial comuni

`--modality eeg` e `--modality emg` classificano solo i trial appaiati
dopo screening EEG e IQR fEMG. La sLDA con QIS usa la bandpower EEG o le
statistiche dell'inviluppo fEMG della modalità selezionata. La scansione
condivide con la fusione l'intervallo al cue, la griglia delle finestre
di 0,5 e 1 s e i cinque fold stratificati a parità di seme.
[Classificazione](../code/main.py),
[validazione](concepts/validazione.md#classificazione-su-una-sola-modalità),
[decisione D14](project/decisioni.md#d14---classificazione-delle-singole-modalità-sulle-coppie).

Passano l'help della CLI e i 30 test. Il nuovo test verifica gli indici
nelle due modalità, le feature in ingresso, gli estremi delle finestre
e le partizioni. La CLI esclude Sub2 in entrambe le modalità. La early
fusion su Sub1 riproduce le due righe del CSV della scansione precedente.
[Test](../tests/test_mat_classification.py).

La scansione solo fEMG è completa su Sub1 e Sub3–Sub9 con seme 42.
I CSV confermano 1.586 coppie al cue per durata, con gli stessi conteggi
della fusione per soggetto. Le tabelle e i tre PNG sono in
`results/classification/mat-iqr/cue/emg/all/`.

| Finestra | Accuracy media a `tmax` | Deviazione standard | `tmax` medio dal cue |
| ---: | ---: | ---: | ---: |
| 0,5 s | 46,77% | 11,46 punti percentuali | 0,511 s |
| 1 s | 46,92% | 12,69 punti percentuali | 0,317 s |

La scansione EEG ha completato le due durate su Sub1 con 129 coppie. La
prova della CLI solo EEG su tutti gli otto soggetti usa sei finestre
distribuite nella scansione per durata, sempre con seme 42. Verificati
le stesse 1.586 coppie per durata, i due CSV e i tre PNG generati in una
cartella temporanea. L'EEG è a 256 Hz e il fEMG è a 512 Hz per Sub1 e
2.400 Hz negli altri soggetti. [Comandi e dati](../README.md#riprodurre-la-baseline-del-problema).

Aggiornati [README](../README.md#classificare-solo-eeg-o-solo-femg),
[allineamento](concepts/allineamento-trial.md), [stato](project/stato-e-roadmap.md),
[scheda Python](sources/progetto-python.md), [manifesto](sources/manifest.json)
e [indice](index.md). Il controllo della wiki segnala la difformità
SHA-256 già registrata per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-05] ingest | Valutazione di tutte le finestre nei fold per trial

`--all-windows` addestra la pipeline una volta per fold sulle finestre
dei trial di training, per ciascuna durata di 0,5 e 1 s. La funzione
`evaluate_all_windows` seleziona i gruppi per trial prima di disporre
le finestre in righe. Le tabelle e le matrici di confusione misurano
le predizioni fuori campione a livello di finestra. Il CSV delle
predizioni riporta il fold, l'indice del trial tra le coppie e il
centro della finestra in secondi dal cue.
[Implementazione](../code/slda.py),
[reporting](../code/main.py),
[validazione](concepts/validazione.md#valutazione-di-tutte-le-finestre),
[decisione D15](project/decisioni.md#d15---valutazione-di-tutte-le-finestre-con-fold-per-trial).

Passano l'help e i 31 test automatici. Il nuovo test verifica lo split
per trial, l'ordine delle etichette con indici invertiti e una
predizione fuori campione per finestra. Su dati sintetici sono stati
verificati i sei metodi e i CSV e PNG della CLI a `tmax`.
La prova completa della early fusion sui MAT reali di Sub1 usa seme 42
e 129 coppie. I tre CSV e le due matrici di confusione prodotti in
una cartella temporanea concordano su 115.713 predizioni a 0,5 s e
99.201 a 1 s. Tutte le finestre di ogni trial hanno lo stesso fold
di test per entrambe le durate.
[Test](../tests/test_mat_classification.py).

Aggiornati [README](../README.md#valutare-tutte-le-finestre-per-fold),
[scheda Python](sources/progetto-python.md), [manifesto](sources/manifest.json),
[stato](project/stato-e-roadmap.md) e [indice](index.md).
Il controllo della wiki segnala la difformità SHA-256 già registrata
per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-05] query | Screening EEG nei quattro secondi comuni al cue

Sui MAT di Sub1 e Sub3–Sub9, `screen_eeg` è stato eseguito sia sull'epoca
EEG da −3 a +4 s sia sui campioni da −2 a +2 s (estremi inclusi). In entrambi
i casi si applicano CAR e soglia di ±100 µV sui 63 canali dello scalpo.
Il conteggio applica il taglio di Sub3 prima dei due screening e incrocia
gli indici EEG accettati con quelli accettati dall'IQR fEMG corrente.
[Funzioni di screening e allineamento](../code/mat_data.py),
[provenienza delle epoche](concepts/allineamento-trial.md#epoche-femg-con-pulizia-iqr).

| Soggetto | Epoche EEG | Scarti EEG su epoca intera | Superamenti solo fuori da ±2 s | Coppie con epoca intera | Coppie con ±2 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sub1 | 150 | 7 | 1 | 129 | 130 |
| Sub3 | 217 | 36 | 22 | 178 | 200 |
| Sub4 | 300 | 8 | 3 | 125 | 127 |
| Sub5 | 300 | 8 | 6 | 224 | 228 |
| Sub6 | 300 | 12 | 0 | 230 | 230 |
| Sub7 | 300 | 31 | 12 | 225 | 236 |
| Sub8 | 300 | 84 | 80 | 207 | 285 |
| Sub9 | 300 | 12 | 0 | 268 | 268 |
| Totale | 2.167 | 198 | 124 | 1.586 | 1.704 |

La prova riproduce le 1.586 coppie della baseline sull'epoca intera e
individua 118 coppie in più per una futura valutazione di classificazione.
Aggiornati [preprocessing](concepts/preprocessing-e-feature.md)
e [indice](index.md). Il controllo della wiki segnala la difformità SHA-256
già registrata per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-05] ingest | Opzione CLI per lo scarto dei trial

`--exclude-trials` resta il valore predefinito e applica lo screening EEG
a ±100 µV sull'intera epoca e l'IQR fEMG. `--no-exclude-trials` applica
il CAR EEG e il taglio temporale di Sub3, poi abbina tutte le epoche
disponibili. I salvataggi usano `mat-iqr/cue/` con scarto attivo e
`mat-no-exclusion/cue/` con scarto disattivato.
[Comandi](../README.md#controllare-lo-scarto-dei-trial),
[caricatore](../code/mat_data.py), [classificazione](../code/main.py).

Verificati l'help della CLI e i 31 test automatici, compreso l'abbinamento
del blocco 2 di Sub4 e il taglio di Sub3 con lo scarto disattivato.
Una prova della CLI sui MAT di Sub1 usa una finestra per durata. Produce
129 coppie con il default o `--exclude-trials` e 150 con
`--no-exclude-trials`, anche in modalità EEG con `--all-windows`.
[Test del caricatore](../tests/test_mat_classification.py).

Aggiornati [allineamento](concepts/allineamento-trial.md),
[preprocessing](concepts/preprocessing-e-feature.md),
[validazione](concepts/validazione.md), [stato](project/stato-e-roadmap.md),
[scheda Python](sources/progetto-python.md), [manifesto](sources/manifest.json)
e [indice](index.md). Il controllo della wiki segnala la difformità SHA-256
già registrata per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-05] ingest | Solo EEG sull'intera epoca

`--modality eeg` usa tutti i campioni da −3 a +4 s dal cue per i trial
dell'intersezione EEG–fEMG. Con 1.793 campioni a 256 Hz, le finestre da
0,5 e 1 s corrispondono rispettivamente a 1.665 e 1.537 posizioni per
trial. L'intervallo vale per la scansione a `tmax` e per `--all-windows`.
[Classificazione](../code/main.py),
[validazione](concepts/validazione.md#classificazione-su-una-sola-modalità),
[decisione D16](project/decisioni.md#d16---solo-eeg-sullintera-epoca).

Verificati l'help della CLI e i 31 test automatici, compreso il confronto
di trial, fold e feature EEG nelle finestre sovrapposte alla fusione.
Sui MAT di Sub1, la prova della CLI usa 129 coppie e quattro finestre per
durata, inclusi i due estremi della scansione. Verificati CSV e PNG
generati dalla scansione a `tmax` e da `--all-windows`, con i tempi al cue
e le assegnazioni di fold nel CSV delle predizioni.
[Test](../tests/test_mat_classification.py).

Aggiornati [README](../README.md#classificare-solo-eeg-o-solo-femg),
[allineamento](concepts/allineamento-trial.md),
[preprocessing](concepts/preprocessing-e-feature.md),
[stato](project/stato-e-roadmap.md), [scheda Python](sources/progetto-python.md),
[manifesto](sources/manifest.json) e [indice](index.md). Il controllo della
wiki segnala la difformità SHA-256 già registrata per
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-06] query | Dodici run con e senza scarto dei trial

Verificati i risultati del 5 dicembre 2026 in
`results/classification/{mat-iqr,mat-no-exclusion}/cue/`. I file della
early fusion si trovano in `all-windows/all/`. Per gli altri metodi il
percorso include prima `mid`, `late`, `eeg-latent`, `eeg` o `emg`.
Le 41.549.796 righe dei dodici `window_predictions.csv` riproducono le
192 accuracy per soggetto e le 24 medie e deviazioni standard nei
rispettivi `accuracies.csv` e `summary.csv`. Verificata anche l'integrità
dei 24 PNG. Le etichette coincidono con quelle del caricatore e ogni trial
ha un unico fold di test. Le assegnazioni combaciano con il seme 42 per
entrambi gli insiemi di trial in tutti gli otto soggetti.
[Salvataggio](../code/main.py), [fold e accuracy](../code/slda.py).

Per il confronto sulle coppie comuni, `trial_index` è stato ricondotto
alle righe EEG pre-screening dopo il taglio di Sub3, preservando l'ordine
dell'abbinamento. Le metriche sulle 1.586 coppie condivise sono state
ricalcolate dalle predizioni di ciascuna run. Per il confronto temporale
EEG sono state selezionate le finestre complete fra −2 e +2 s usando
`center_cue_s` e `window_s`. Il weighted F1 è stato calcolato per soggetto
su tutte le finestre e mediato tra soggetti.
[Caricatore](../code/mat_data.py),
[confronto e limiti](concepts/validazione.md#confronto-delle-dodici-run-con-e-senza-scarto).

Aggiornati [validazione](concepts/validazione.md),
[stato](project/stato-e-roadmap.md) e [indice](index.md). Il controllo della
wiki segnala le quattro difformità SHA-256 già rilevate prima di questa
voce, in `code/features.py`, `code/main.py`, `code/mat_data.py` e
`matlab code/combine_data2.m`.

## [2026-12-07] query | Prova di parallelismo dei fold esterni

Prova con 224 coppie EEG–fEMG di Sub5 dopo lo scarto, early fusion e
quattro finestre da 1 s con centri −1,5, −0,5, +0,5 e +1,5 s dal cue.
I cinque fold esterni e i quattro fold interni sono stratificati con
seme 42. Con due o quattro worker, l'esecuzione riusa un
`ThreadPoolExecutor` per distribuire i punteggi CV sui cinque training
esterni di ogni finestra. Ogni worker valuta i quattro fold interni del
gruppo assegnato.
`threadpoolctl` ha rilevato un thread ciascuno nei due pool OpenBLAS e
nel pool OpenMP. [Predittore](../code/slda.py),
[validazione](concepts/validazione.md#proposte-operative-da-fissare-prima-del-training).

| Worker | Tempi dei tre passaggi | Mediana |
| ---: | --- | ---: |
| 1 | 1,419 s, 1,290 s, 1,293 s | 1,293 s |
| 2 | 1,299 s, 1,219 s, 1,218 s | 1,219 s |
| 4 | 1,279 s, 1,233 s, 1,209 s | 1,233 s |

Gli ordini erano 1–2–4, 4–1–2 e 2–4–1. I tempi includono la scansione,
la gestione del pool e i fit finali eseguiti in sequenza. Il caricamento
delle epoche e l'estrazione delle feature sono stati eseguiti prima di
avviare il cronometro. I punteggi interni, i centri scelti e le predizioni
esterne coincidono nelle nove esecuzioni. Il confronto riguarda quattro
posizioni, una durata e un metodo.

Il [controllo della wiki](AGENTS.md#controllare-la-wiki-lint) segnala le
quattro difformità SHA-256 già registrate nella voce precedente.

## [2026-12-07] query | Raggruppamento delle finestre nella validazione annidata

Follow-up della [prova sui fold esterni](#2026-12-07-query--prova-di-parallelismo-dei-fold-esterni)
sulle 224 coppie di Sub5 con scarto, early fusion, seme 42, cinque fold
esterni e quattro interni. Precalcolate le feature di 16 finestre da
1 s distribuite fra le 769 posizioni disponibili con
`np.linspace(0, len(eeg_ends) - 1, 16, dtype=int)`. Un
`ThreadPoolExecutor` con due worker e un thread per pool numerico riceve
un lavoro per ogni fold esterno in ciascun blocco. Ogni lavoro usa i
propri quattro fold interni su tutte le finestre del blocco.
[Predittore](../code/slda.py),
[validazione](concepts/validazione.md#proposte-operative-da-fissare-prima-del-training).

| Finestre per lavoro | Lavori inviati | Tempi dei tre passaggi | Mediana |
| ---: | ---: | --- | ---: |
| 1 | 80 | 4,673 s, 4,629 s, 4,434 s | 4,629 s |
| 4 | 20 | 4,614 s, 4,570 s, 4,495 s | 4,570 s |
| 16 | 5 | 4,464 s, 4,485 s, 4,428 s | 4,464 s |

La prova include la gestione del pool, le valutazioni interne e i
cinque fit finali sequenziali su feature già estratte. Gli ordini erano
1–4–16, 16–1–4 e 4–16–1. I punteggi, le finestre scelte e le
predizioni esterne coincidono. Le durate delle singole repliche si
sovrappongono.

Ogni finestra contiene una matrice 224 × 352 in `float64`. Per
l'intera griglia da 1 s conservare tutte le feature richiederebbe circa
463 MiB. Conservare alla volta un blocco di 16 finestre richiederebbe al
massimo 9,625 MiB per le feature del blocco e 245 lavori complessivi per
la scansione, rispetto ai 3.845 lavori a finestre singole. I valori sono
calcoli sulle dimensioni delle matrici e sui cinque fold esterni.

Il controllo della wiki segnala le quattro difformità SHA-256 già
registrate nella voce precedente.

## [2026-12-07] ingest | Implementazione della validazione annidata del tmax

La CLI espone `--nested-tmax` come da
[decisione D17](project/decisioni.md#d17---validazione-annidata-del-tmax).
I sei metodi condividono la griglia delle finestre complete fra −2 e
+2 s dal cue. La scansione sequenziale valuta ciascuna finestra in
quattro fold interni per ognuno dei cinque fold esterni. Dopo il nuovo
fit alla finestra scelta, salva il `tmax` per fold e una predizione per
trial esterno e durata.
[Comandi](../README.md#valutare-il-tmax-con-validazione-annidata),
[implementazione](../code/slda.py),
[validazione](concepts/validazione.md#validazione-annidata-del-tmax).

Verificati l'help della CLI, l'esclusione reciproca con `--all-windows` e
i 35 test automatici. I test esistenti usano la griglia inclusiva e
l'interfaccia corrente dei MAT e della classificazione. I nuovi test
controllano la scelta separata del tempo, la griglia comune e l'ordine
delle predizioni. [Suite](../tests/test_mat_classification.py),
[test annidati](../tests/test_nested_tmax.py).

La prova CLI su Sub5 con scarto attivo ha verificato i CSV e le figure
per 224 coppie e per entrambe le durate. Solo EEG e le quattro fusioni
hanno usato tre finestre campionate per durata. Il solo fEMG ha usato
la griglia completa con 897 finestre da 0,5 s e 769 da 1 s. Verificati
la corrispondenza dei fold, una predizione per trial, i centri scelti
e la ricostruzione delle accuracy dalle predizioni. I file della prova
erano in una cartella temporanea.

Aggiornati [indice](index.md), [stato](project/stato-e-roadmap.md),
[allineamento](concepts/allineamento-trial.md),
[scheda Python](sources/progetto-python.md) e
[manifesto](sources/manifest.json).

Il controllo della wiki segnala la sola difformità SHA-256 già
documentata per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-07] query | Confronto tra fold interni ed esterni in parallelo

Confronto su 224 coppie di Sub5 con scarto, 16 finestre da 1 s
distribuite in modo uniforme sulla griglia, seme 42 e feature già
calcolate. Due worker Python e un thread per i pool OpenBLAS e OpenMP.
Nella variante con il pool in `_cross_validate_window`, ogni chiamata
invia un lavoro per fold e raccoglie le predizioni in ordine. Nella
variante sui training esterni, il pool invia un lavoro per fold esterno
su un blocco di 16 finestre. Ogni lavoro valuta in sequenza i quattro
fold interni per finestra. I fit finali sono sequenziali.

| Metodo e protocollo | Sequenziale | Pool nella funzione per finestra | Pool sui fold esterni |
| --- | ---: | ---: | ---: |
| Early fusion, nested | 4,812 s | 4,573 s | 4,430 s |
| Solo fEMG, nested | 0,749 s | 0,829 s | 0,780 s |
| Early fusion, tmax esplorativo | 1,314 s | 1,217 s | — |
| Solo fEMG, tmax esplorativo | 0,150 s | 0,193 s | — |

Mediane di tre repliche con l'ordine delle configurazioni variato. I
tempi includono la creazione del pool quando presente e i fit finali
nella nested. L'estrazione delle feature ha richiesto circa 3,183 s
per early fusion e 0,672 s per solo fEMG prima del cronometro.
Coincidono i centri scelti, le predizioni e le accuracy riportate per
ogni metodo e protocollo. Il test è campionato su un soggetto e una
durata. [Predittore](../code/slda.py),
[validazione](concepts/validazione.md#validazione-annidata-del-tmax).

Il controllo della wiki segnala la difformità SHA-256 già documentata
per [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-08] query | Scarto dei trial dopo normalizzazione e signed log

Conteggio delle maschere di scarto sulle epoche al cue di Sub1 e Sub3–Sub9,
leggendo `MATclasseeg` e `MATclass_env` e applicando il taglio dei primi
83 trial di Sub3. L'EEG usa l'intera epoca da −3 a +4 s a 256 Hz, con
CAR sui 63 canali dello scalpo. Gli inviluppi fEMG coprono da −2 a +2 s
a 512 Hz per Sub1 e a 2.400 Hz per gli altri soggetti. Sono già scalati
per canale e blocco nel MAT di input. I marker fEMG corrispondono alle
righe EEG abbinate. Il conteggio si ferma alle maschere di scarto.
[Caricatore](../code/mat_data.py),
[estrazione fEMG](../code/EMG_preproc.m),
[allineamento](concepts/allineamento-trial.md#epoche-femg-con-pulizia-iqr).

Lo z-score sottrae la media temporale e divide per la deviazione standard
con divisore N, usando solo i campioni dello stesso canale e trial.
Il signed log è `sign(x) × log1p(abs(x))` e nella combinazione segue lo
z-score. Per l'EEG i limiti fisici di ±100 µV subiscono la stessa
trasformazione dei campioni, con la stessa media e deviazione standard
quando si usa lo z-score. Gli indici EEG scartati coincidono in tutte
le condizioni. Per il fEMG, `_keep_emg_by_iqr` ricalcola la soglia
mediana + 9 × IQR dei picchi per soggetto, fonema e canale in ogni
condizione. Le trasformazioni sono crescenti, quindi il massimo
trasformato si ottiene applicando la trasformazione al massimo originale.
[Funzioni di screening](../code/mat_data.py),
[riepilogo del preprocessing](concepts/preprocessing-e-feature.md#scarto-dei-trial-dopo-normalizzazione-e-signed-log).

| Trasformazione | Scarti EEG su 2.167 epoche | Scarti fEMG su 2.017 epoche | Scarti su 2.017 coppie |
| --- | ---: | ---: | ---: |
| Screening corrente | 198 | 257 | 431 |
| Solo signed log | 198 | 220 | 402 |
| Solo z-score | 198 | 0 | 195 |
| Z-score e signed log | 198 | 0 | 195 |

| Soggetto | Coppie candidate | Scarti fEMG iniziali | Coppie scartate inizialmente | Coppie scartate con z-score e signed log | Coppie recuperate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sub1 | 150 | 15 | 21 | 7 | 14 |
| Sub3 | 217 | 6 | 39 | 36 | 3 |
| Sub4 | 150 | 20 | 25 | 5 | 20 |
| Sub5 | 300 | 71 | 76 | 8 | 68 |
| Sub6 | 300 | 62 | 70 | 12 | 58 |
| Sub7 | 300 | 52 | 75 | 31 | 44 |
| Sub8 | 300 | 11 | 93 | 84 | 9 |
| Sub9 | 300 | 20 | 32 | 12 | 20 |
| Totale | 2.017 | 257 | 431 | 195 | 236 |

Lo screening corrente riproduce le 1.586 coppie accettate e le relative
numerosità per soggetto della [verifica EEG precedente](#2026-12-05-query--screening-eeg-nei-quattro-secondi-comuni-al-cue).
Con z-score e signed log, 1.822 coppie passano entrambi i filtri. Le 236
coppie recuperate corrispondono al 54,8% degli scarti iniziali. Le
maschere fra z-score da solo e seguito dal log coincidono. Lo z-score
usa anche eventuali picchi artefattuali per stimare la deviazione
standard del trial. Gli scarti misurano la risposta del filtro alla
trasformazione dei dati.

Aggiornati [preprocessing](concepts/preprocessing-e-feature.md) e
[indice](index.md). Il controllo della wiki segnala la difformità
SHA-256 già rilevata prima della verifica in
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-08] query | Confronto tra all-windows e nested-tmax

Verificate le dodici run per protocollo in
`results/classification/{mat-iqr,mat-no-exclusion}/cue/`. La early fusion
scrive in `{all-windows,nested-tmax}/all/`. Per gli altri metodi il percorso
include prima `mid`, `late`, `eeg-latent`, `eeg` o `emg`. Gli ultimi due
`summary.csv` annidati sono stati scritti il 7 dicembre alle 22:16 per il
solo EEG senza scarto e alle 22:25 per il solo fEMG senza scarto.
[Salvataggio](../code/main.py).

Rilette 41.549.796 predizioni per finestra e 43.236 predizioni per trial,
congruenti con `accuracies.csv` e `summary.csv`. Verificati 960 record di
`tmax_by_fold.csv` e l'integrità dei 48 PNG. I MAT e i filtri di
[caricamento](../code/mat_data.py) riproducono le coppie, le etichette
e le assegnazioni di test con seme 42. Per ogni durata, metodo, coorte e
trial si recupera la predizione all-windows allo stesso centro di test del
nested. Per il confronto con e senza scarto sulle coppie comuni, si usano
gli indici EEG prima dello screening e si mantengono le partizioni delle
singole run. Il ricalcolo usa i t-max interni salvati. [Algoritmi di validazione](../code/slda.py).

Aggiornati [validazione](concepts/validazione.md), [indice](index.md) e
[stato](project/stato-e-roadmap.md). Lo snapshot interattivo è in
`results/panoramica-all-windows-nested-tmax.html`. Il controllo della wiki
segnala la difformità SHA-256 preesistente in
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-08] query | Confronto interattivo con e senza scarto

Aggiornato `results/panoramica-all-windows-nested-tmax.html` con i punteggi
affiancati e il Δ senza scarto meno con scarto per tutti i metodi, con
dettaglio per soggetto. Il filtro del protocollo include all-windows,
all-windows alla finestra del nested e nested-tmax. Durata, metrica e metodo
per il dettaglio sono sincronizzati con il resto del report.

Ricalcolate accuracy, balanced accuracy e F1 pesato dalle predizioni delle
24 run sia sulle rispettive coorti sia sulle 1.586 coppie comuni ricostruite
dagli indici EEG precedenti allo screening. Sulla coorte con scarto le due
basi di test riproducono gli stessi valori. Per la mid fusion nested da
1 s, il confronto dà 62,40% con scarto e 63,16% senza scarto sulle coorti
originali, 62,40% e 63,83% sulle coppie comuni. I modelli, gli split e i
centri di test restano quelli delle run salvate. [Validazione](concepts/validazione.md#confronto-tra-all-windows-e-nested-tmax).

Verificati in Chrome i due insiemi di test, la sincronizzazione dei filtri
e il layout su desktop e telefono. Il controllo della wiki segnala la
difformità SHA-256 già rilevata in [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-09] query | Scarti per fonema e rappresentazioni t-SNE

Ricostruite le maschere EEG e fEMG sulle 2.017 coppie candidate di Sub1
e Sub3–Sub9, dopo il taglio di Sub3. I conteggi per soggetto e fonema
riproducono quelli delle due coorti del report. Tra le 431 coppie scartate,
174 superano la sola soglia EEG, 236 la sola soglia fEMG e 21 entrambe.
[Abbinamento e screening](../code/mat_data.py).

| Fonema | Disponibili | Solo EEG | Solo fEMG | Entrambi | Scartate |
| --- | ---: | ---: | ---: | ---: | ---: |
| /sh/ | 403 | 36 | 51 | 3 | 90 |
| /ee/ | 404 | 42 | 57 | 8 | 107 |
| /oo/ | 402 | 36 | 33 | 3 | 72 |
| /p/ | 404 | 38 | 46 | 5 | 89 |
| /ar/ | 404 | 22 | 49 | 2 | 73 |

Aggiunte al report locale 96 combinazioni di soggetto, metodo e durata
per il t-SNE. Per ogni combinazione si estrae una finestra comune, centrata
alla mediana dei cinque t-max in `tmax_by_fold.csv` del nested-tmax senza
scarto già verificato. Le feature in ingresso sono standardizzate su tutte
le coppie candidate. Il t-SNE usa inizializzazione PCA, perplexity 30 e
seme 42. La vista mantiene le coordinate mentre filtra per fonema e stato
di scarto. [Feature](../code/features.py), [impostazioni t-SNE](../code/plots.py),
[validazione](concepts/validazione.md#trial-scartati-per-fonema-e-t-sne).

Incorporate le cinque figure originali di Sub5 da `mat-iqr/cue/`, dalla
scansione esplorativa con scarto a 1 s. La copia early fusion della cartella
`Sub5` coincide per SHA-256 con quella in `all`. I centri sono quelli dei
rispettivi `accuracies.csv`, colonna `tmax_s`.

Verificati i conteggi, i centri e le coordinate finite delle 96
combinazioni. In Chrome sono stati controllati i filtri, le coordinate
degli stessi punti dopo il cambio di filtro e il layout su desktop e
telefono. Il controllo della wiki segnala la difformità SHA-256 già
rilevata in [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-09] query | Confronto della fusione per fonema

Rilette le predizioni di test delle 24 run in
`results/classification/{mat-iqr,mat-no-exclusion}/cue/`. Per nested-tmax
coincidono soggetto, durata, indice del trial, fold ed etichetta fra i sei
metodi di ciascuna coorte. Con all-windows coincidono anche i centri di
test quando si selezionano le finestre complete fra −2 e +2 s dal cue.
Conteggi e medie del F1 pesato sulle griglie originali riproducono lo
snapshot della panoramica. I confronti per fonema usano le finestre comuni
per all-windows e i centri del fold per nested-tmax.
[Salvataggio](../code/main.py), [validazione](concepts/validazione.md#confronto-della-fusione-per-fonema).

Scelta la coppia /ee/–/ar/ per la massima somma di scambi nel nested-tmax
solo fEMG a 1 s senza scarto. Le quattro fusioni riducono i due scambi in
ciascuna delle otto configurazioni. Nello stesso nested, la mid fusion a
1 s riduce gli scambi da 196 a 91 su 808 trial pertinenti. Nel t-SNE di
Sub5 a 1 s senza scarto la silhouette 2D della coppia passa da 0,014 a
0,018. A 0,5 s senza scarto la early fusion aumenta la silhouette da
−0,052 a 0,203. La figura mostra un fold e l'analisi delle confusioni
copre tutti gli otto soggetti.

Generato `results/confronto-fonemi.html` con otto figure sui trial del
primo fold esterno di Sub5, usando EEG a 256 Hz e fEMG a 2400 Hz. I fit
ricostruiti riproducono tutte le 2.520 predizioni visualizzate. Le feature
EEG della proiezione riprendono l'integrazione a bande del periodogramma in
µV² prima del log. Le statistiche fEMG provengono dall'inviluppo
adimensionale. Gli script dell'analisi e le coordinate sono in
`results/confronto-fonemi/`. Verificati i 240 stati dei selettori e
ispezionate le figure. [Feature](../code/features.py), [fit](../code/slda.py).
Il controllo della wiki segnala la difformità SHA-256 già rilevata in
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-09] query | Confronto per fonema e modello

Estesa la scheda **Fonemi** in
`results/panoramica-all-windows-nested-tmax.html` con una griglia dei sei
modelli per cinque fonemi e un dettaglio di recall, precisione, F1, conteggi
e scambi più frequenti. Il dettaglio apre il t-SNE del metodo e del fonema
selezionati. [Validazione](concepts/validazione.md#metriche-per-fonema-e-modello).

Ricalcolate le matrici dalle predizioni delle run con e senza scarto,
conservando anche i conteggi sulle 1.586 coppie comuni. Per le 431 coppie
scartate si sottraggono i conteggi sulle coppie comuni alla matrice della
stessa run senza scarto. I conteggi per classe riproducono le numerosità
dei due insiemi, con una predizione per trial al t-max e una per finestra
in all-windows. Per `/ee/`, mid fusion nested da 1 s senza scarto
riconosce 236 trial su 404 in totale (58,42%) e 64 su 107 fra gli scartati
(59,81%). [Salvataggio delle predizioni](../code/main.py).

Verificate 2.880 righe di matrice per soggetto, durata, metodo, coorte e
protocollo. In Chrome sono stati controllati i valori della griglia, il
dettaglio per fonema, il passaggio al t-SNE e il layout desktop e mobile.
Il controllo della wiki segnala la difformità SHA-256 già rilevata in
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-09] query | Matrici di confusione filtrabili per metodo e soggetto

Aggiornato `results/panoramica-all-windows-nested-tmax.html` con una
sezione dedicata alle confusioni dei sei metodi. Per ogni configurazione
si possono vedere le 48 matrici individuali, una singola matrice per
soggetto e metodo, la somma o la media a pari peso dei soggetti. La
normalizzazione per riga, colonna o totale precede la media tra soggetti.
In modalità conteggi si mostrano le unità originali.

Per il filtro temporale all-windows sono state rilette dai CSV anche le
finestre complete nell'epoca comune da −2 a +2 s e la sola finestra
centrata al cue. I conteggi per le coppie conservate o scartate si
ricavano dalle predizioni delle rispettive run e dagli abbinamenti prima
dello screening. Il Δ usa le predizioni delle due run sulle coppie
comuni. Nel nested-tmax da 1 s senza scarto, il recall di `/ee/` per mid
fusion è 56,16% con la media per soggetto e 58,42% con la somma dei conteggi
normalizzata per riga. [Validazione](concepts/validazione.md#matrici-di-confusione-per-metodo-e-soggetto).

Confrontate 96 matrici aggregate con `results/confronto-fonemi/metriche.json`
per le due coorti, le due durate, i sei metodi e le quattro selezioni
temporali disponibili in quello snapshot. Tutte le celle coincidono.
Verificati in Chrome i filtri, le aggregazioni e il layout su desktop e
telefono. Il controllo della wiki segnala la difformità SHA-256 già
rilevata in [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-09] query | F1 per soggetto e generale pesato

Aggiornato `results/panoramica-all-windows-nested-tmax.html` con l'F1
pesato per occorrenze dei fonemi di ciascun soggetto, la media a pari peso
tra soggetti e l'F1 generale pesato per numerosità di test. Le viste delle
finestre e dei fold usano rispettivamente le predizioni all-windows a
ogni centro e le predizioni esterne al t-max. Scarto, confusioni e t-SNE
riportano il punteggio per il sottoinsieme di test pertinente.

Nel nested-tmax a 1 s senza scarto, mid fusion ha F1 61,81% su Sub5,
63,22% con media a pari peso e 65,70% con peso per numero di trial di
test. [Definizione delle aggregazioni](concepts/validazione.md#f1-individuale-e-generale).

Verificati con scikit-learn 1.152 F1 individuali e le relative
aggregazioni, le curve al cue e 960 fold annidati dalle predizioni di test.
Controllate in Chrome le viste filtrate su desktop e telefono. Il controllo
della wiki segnala la difformità SHA-256 già rilevata in
[combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-09] query | Lettura del F1 per scarto e protocollo

Ricalcolate 144 coppie di aggregazioni di F1 dalle matrici individuali in
`results/panoramica-all-windows-nested-tmax.html`, JSON `classification-data`,
chiavi `stats` e `shared`, per all-windows, all-windows al t-max del nested
e nested-tmax. Il ricalcolo riproduce sia la media a pari peso sia il F1
generale pesato per numerosità di test. Sulle coorti originali il F1
generale favorisce l'assenza di scarto in 14 confronti su 24, 6 annidati e
8 all-windows. Sulle 1.586 coppie comuni i conteggi sono 10 e 8.

A parità di trial e centro di test, il F1 generale annidato supera quello
del modello all-windows in 24 configurazioni su 24. Per mid fusion da 1 s
senza scarto il passaggio è dal 56,32% al 65,70%. I CSV delle run conservano
classi, fold e centri. Per un t-SNE dei punteggi finali sui trial esterni
si possono recuperare i t-max registrati e ricostruire i fit esterni dei
modelli selezionati. [Salvataggio](../code/main.py),
[validazione](concepts/validazione.md#f1-con-e-senza-scarto-dei-trial).

## [2026-12-09] query | Incertezza del confronto con e senza scarto

Ricalcolato il F1 pesato per fonema dalle matrici individuali in
`results/panoramica-all-windows-nested-tmax.html`, JSON `classification-data`,
chiavi `people` e `people.shared`, con verifica sulle aggregazioni `stats`
e `shared`. L'unità dell'analisi è il soggetto. Il Δ è senza scarto meno
con scarto. La media tra configurazioni assegna lo stesso peso ai metodi e
alle durate inclusi. Per gli IC al 95% si riaggregano gli F1 con i pesi di
test originali sui campioni bootstrap appaiati. I due punteggi di ciascun
soggetto e tutte le sue configurazioni si ricampionano insieme. Enumerate
le 6.435 composizioni di otto estrazioni, pesate con probabilità
multinomiale, e usati i percentili 2,5 e 97,5.

Per il test bilaterale si enumerano i 256 cambi di segno delle differenze
per soggetto, assumendo indipendenza tra soggetti e simmetria sotto
l'ipotesi nulla. Sulle coppie comuni le differenze individuali sono
pesate per le stesse numerosità di test delle due run. Sulle coorti
originali il test usa soggetti a pari peso per il confronto appaiato.
La correzione di Holm riguarda 24 configurazioni per base di test. Il
minimo p corretto è 0,375 sulle coorti originali e 0,563 sulle coppie comuni.

I 12 nested-tmax danno −0,45 punti sulle coorti originali (IC 95%
da −1,84 a +1,35) e +0,75 sulle coppie comuni (da −0,09 a +1,78,
p = 0,141). Limitando a posteriori il confronto sulle coppie comuni alle
quattro fusioni nested si ottiene +1,57 punti (da +0,71 a +2,77,
p nominale = 0,016). Le stime usano una sola realizzazione delle
partizioni e confrontano le predizioni di pipeline addestrate con coorti
e fold propri. [Validazione](concepts/validazione.md#f1-con-e-senza-scarto-dei-trial).

Verificati i p dei due confronti nested sulle coppie comuni con
`scipy.stats.permutation_test`. Il controllo della wiki segnala la
difformità SHA-256 già rilevata in [combine_data2.m](../matlab%20code/combine_data2.m).

## [2026-12-09] query | Scarto nei metodi unimodali

Applicato lo stesso test bilaterale appaiato sugli otto soggetti al solo
fEMG e al solo EEG. Mediando le durate nested-tmax sulle coppie comuni,
il Δ senza scarto meno con scarto è −3,13 punti per il fEMG (p nominale
0,078, p Holm 0,156) e +1,31 per l'EEG (p nominale e corretto 0,211).
Sulle coorti originali, per i rispettivi test i p nominali sono 0,094 e
0,789. Sulle coppie comuni, includendo entrambi i protocolli, il Δ fEMG è
−2,35 punti (p nominale 0,031, p Holm 0,063, due modalità). Nel singolo
confronto fEMG nested a 0,5 s, il Δ è −4,55 punti (p nominale 0,047,
p Holm 0,188 sui quattro confronti unimodali nested per durata).
[Validazione](concepts/validazione.md#f1-con-e-senza-scarto-dei-trial).

## [2026-12-11] lint | Guida alla consultazione della wiki

Aggiunta una guida per trovare fonti, metodi e risultati nel repository.
Il README principale indica dove collocare i file del corso per riprodurre
le analisi. Aggiornati indice, sintesi e snapshot del README nella scheda
del progetto Python. [Guida alla wiki](readme.md) ·
[Dati richiesti](../README.md#dati-disponibili) · [Scheda Python](sources/progetto-python.md).

Il controllo di link, metadati e hash segnala la sola discrepanza SHA-256
già registrata per [combine_data2.m](../matlab%20code/combine_data2.m).
Sullo snapshot dei soli file versionati, i collegamenti a registrazioni XDF
ed epoche MAT richiedono la copia locale dei dati del corso.
