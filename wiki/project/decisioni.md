---
type: project
updated: 2026-12-07
status: active
---

# Decisioni

## D01 - Wiki locale in Markdown

**Data:** 2026-11-17. **Stato:** adottata per realizzare la wiki richiesta
dall'utente.

La conoscenza compilata risiede in `wiki/`, in italiano e con link Markdown
relativi. Gli originali si trovano in `docs/`, `data/` e `matlab code/`.
Indice e registro seguono il
[modello LLM Wiki](../sources/modello-llm-wiki.md), adattato nello
[schema](../AGENTS.md).

**Motivazione:** riusare la struttura esistente e permettere lettura da editor
o da Obsidian aprendo la radice del progetto.
**Conseguenze:** ogni integrazione aggiorna anche concetti, collegamenti e
registro; non introduce copie degli 11 GB né un servizio RAG.

## D02 - Tracciamento delle fonti e dei limiti

**Data:** 2026-11-17. **Stato:** adottata come convenzione della wiki.

Il manifesto registra SHA-256 dei documenti, note, codice e snapshot usati.
Il controllo segnala una fonte cambiata; l'agente deve rileggerla e rivedere le
pagine dipendenti prima di aggiornare l'hash. I raw non vengono riletti dal
controllo della wiki: i loro hash sono quelli dell'[audit](../sources/audit-dati.md).

**Motivazione:** rendere riconoscibile uno snapshot superato senza rieseguire
una scansione completa a ogni domanda.
**Conseguenze:** restano necessari lint semantico e revisione delle
[questioni aperte](questioni-aperte.md); un esito automatico positivo non
certifica risultati scientifici.

## D03 - Riproduzione Python della baseline del problema

**Data:** 2026-11-18. **Stato:** adottata per l'esecuzione storica e aggiornata
da [D04](#d04---rimozione-del-preprocessing-python) per le nuove analisi.

L'esecuzione ha seguito i §§6–7 con preprocessing dagli XDF e classificazione
sulle epoche che conservano l'identità del marker. Ha prodotto tabelle e figure
7.2–7.7. Sub5 con allineamento al cue è l'avvio predefinito della classificazione
Python. [README](../../README.md#riprodurre-la-baseline-del-problema).

## D04 - Rimozione del preprocessing Python

**Data:** 2026-11-18. **Stato:** adottata su richiesta dell'utente.

Le nuove analisi possono partire dalle epoche nei MAT distribuiti per
Sub1–Sub9. Lo script Python di estrazione dagli XDF è stato rimosso. Il
[registro](../log.md) documenta l'esecuzione storica con le epoche `.npz`.
[Provenienza delle epoche](../../README.md#provenienza-delle-epoche-python).

## D05 - Classificazione dai MAT e porting delle feature MATLAB

**Data:** 2026-11-18. **Stato:** adottata su richiesta dell'utente e aggiornata
da [D06](#d06---fusione-al-cue-e-taglio-di-sub3).

La prima classificazione dai MAT legge le epoche MATLAB e traduce le operazioni
attive dei quattro classificatori. La prima versione conserva la sLDA Python
con shrinkage fisso, sostituita da [D08](#d08---slda-come-nei-sorgenti-matlab).
Le formule fEMG usano
`MATclass_envrm` con `mark` e le finestre EEG-BP seguono il tempo fissato in
`classifydata_bp2.m`. Le funzioni e i test documentano l'equivalenza a parità
di ingressi. Quella versione salvava i risultati in `results/classification/mat/`.
[Formule e scelte](../concepts/preprocessing-e-feature.md),
[caricamento e fusione](../concepts/allineamento-trial.md),
[comandi](../../README.md#riprodurre-la-baseline-del-problema).

## D06 - Fusione al cue e taglio di Sub3

**Data:** 2026-11-19. **Stato:** superata da [D10](#d10---classificazione-al-cue).

La fusione interseca le righe originali EEG conservate e fEMG disponibili
in `MATclass_env`. Gli offset da EEG cue e `_mo` consentono un ritaglio
comune al cue per Sub1 e Sub3–Sub9. Sub2 è escluso per la disponibilità
delle registrazioni. Per Sub3 il caricatore applica la nota di acquisizione
usando i cue XDF, con soglie di taglio parziale del 50% fEMG e del 70% EEG.
La regola di taglio per Sub3 è stata aggiornata da [D07](#d07---esclusione-dei-trial-interi-di-sub3).
[Allineamento](../concepts/allineamento-trial.md).

## D07 - Esclusione dei trial interi di Sub3

**Data:** 2026-11-19. **Stato:** adottata su richiesta dell'utente.

Un trial di Sub3/block1 è escluso per intero se l'epoca EEG inizia prima
di 900 s. Nel percorso al cue l'EEG inizia a −3 s e il fEMG a −2 s.
La selezione si applica prima
dello screening EEG e dell'IQR.
[Dettagli del filtro](../concepts/allineamento-trial.md#coppie-nella-classificazione-dai-mat).

## D08 - sLDA come nei sorgenti MATLAB

Decisione adottata il 2026-11-23 su richiesta dell'utente per riprodurre
il classificatore dei sorgenti distribuiti. La stima usa `QIS(Y, 0)` per
fonema, pooling con peso `(n_c - 1) / (n - k)` e prior uguali.
La prima implementazione Python riceve le feature nella scala di estrazione.
Per matrici larghe calcola gli autovalori non nulli dal Gram dei trial e
risolve i discriminanti nel sottospazio generato dai trial. La decisione
successiva adotta l'adattatore di scikit-learn per le stesse formule.
[D09](#d09---slda-scikit-learn-con-matlabqis),
[validazione](../concepts/validazione.md),
[Q09](questioni-aperte.md#q09---centratura-della-matrice-usata-dalla-lda).

## D09 - sLDA scikit-learn con MatlabQIS

Decisione adottata il 2026-11-23 su richiesta dell'utente, dopo il confronto
con MATLAB R2026a su Sub5. La pipeline usa `LinearDiscriminantAnalysis` con
risolutore `lsqr` e `MatlabQIS` come stimatore della covarianza. Lo stimatore
calcola `QIS(Y, 0)` con la SVD ridotta per matrici con più feature che trial.
Usa la routine di `shrinkage` per gli altri rapporti dimensionali e quando
il minimo valore singolare è al più `10⁻⁴` del massimo.
L'adattatore riscalda la stima di ogni fonema per riprodurre il pooling
MATLAB con prior uniformi. `uv.lock` fissa la revisione `4211a408`.
Questa revisione usa la formula QIS anche per gli autovalori positivi
inferiori alla soglia di rango presente in `014591ed`. Nella prima
finestra fEMG da 0,5 s di Sub5, MATLAB ha accettato una matrice con
autovalore minimo di circa 1,53 × 10⁻¹⁶ e la revisione fissata ha
riprodotto le predizioni di quel fold.
[Implementazione](../../code/slda.py),
[risultati del confronto nativo](../log.md#2026-11-23-query--confronto-nativo-della-slda-su-sub5),
[revisione QIS](https://github.com/Jebel-Quant/shrinkage/commit/4211a40856935f0d8188d51bf9b454d0ab7ed51b).

## D10 - Classificazione al cue

**Data:** 2026-11-24. **Stato:** adottata su richiesta dell'utente.

Python classifica le epoche EEG dei MAT distribuiti e gli inviluppi
fEMG al cue prodotti da `EMG_preproc.m`. Applica l'IQR al fEMG dopo la
lettura e usa il cue come origine dei tempi per tutte le modalità.
La fusione usa i trial accoppiati dopo lo screening EEG e l'IQR fEMG,
ritagliati al loro intervallo comune.
[Comando di avvio](../../README.md#riprodurre-la-baseline-del-problema),
[abbinamento](../concepts/allineamento-trial.md#epoche-femg-con-pulizia-iqr).

## D11 - Mid fusion con latenti sLDA

Decisione adottata il 2026-11-28 su richiesta dell'utente. Per ogni fold
e finestra, EEG e fEMG vengono proiettati separatamente sulle basi SVD
dei contrasti sLDA appresi sul training, con centratura sul baricentro
dei fonemi a prior uniformi. Si concatenano fino a otto latenti per
trial e si addestra una sLDA finale. La mid fusion usa la stessa scansione
e seleziona il proprio `tmax` per ciascuna durata.
[Validazione](../concepts/validazione.md#mid-fusion-con-latenti-slda),
[comando](../../README.md#eseguire-la-mid-fusion).

## D12 - Late fusion con soft voting

Decisione adottata il 2026-11-29 su richiesta dell'utente. I due modelli
sLDA con QIS si addestrano per modalità sul training di ogni fold e
finestra. La media 50/50 delle loro probabilità sul test determina il
fonema predetto. La scansione usa le stesse coppie, finestre e
partizioni di early e mid fusion a parità di seme.
[Validazione](../concepts/validazione.md#late-fusion-con-soft-voting),
[comando](../../README.md#eseguire-la-late-fusion).

## D13 - Fusione con latenti EEG

Decisione adottata il 2026-12-02 su richiesta dell'utente. Una sLDA
con QIS apprende la proiezione EEG sul training di ogni finestra e fold.
Una seconda sLDA riceve i latenti EEG e le feature fEMG sulla loro
scala di estrazione. La CLI espone la variante con `--fusion eeg-latent`.
[Validazione](../concepts/validazione.md#fusione-con-latenti-eeg),
[comando](../../README.md#eseguire-la-fusione-con-latenti-eeg).

## D14 - Classificazione delle singole modalità sulle coppie

Decisione adottata il 2026-12-05 su richiesta dell'utente. Solo EEG e
solo fEMG usano le coppie della fusione ottenute dopo screening EEG e
IQR fEMG con lo scarto attivo. La sLDA riceve le feature della modalità
selezionata. L'ordine dei trial e le partizioni coincidono con quelli
della fusione a parità di seme e impostazione dello scarto. La griglia
solo EEG è stata estesa con la [decisione D16](#d16---solo-eeg-sullintera-epoca).
[Validazione](../concepts/validazione.md#classificazione-su-una-sola-modalità),
[comandi](../../README.md#classificare-solo-eeg-o-solo-femg).

## D15 - Valutazione di tutte le finestre con fold per trial

Decisione adottata il 2026-12-05 su richiesta dell'utente. La CLI espone
`--all-windows` per addestrare la pipeline una volta per fold su tutte le
finestre dei trial di training. Ogni trial e tutte le sue finestre entrano
insieme in un solo fold di test. Le metriche aggregano le predizioni
fuori campione a livello di finestra, per durata e soggetto.
[Validazione](../concepts/validazione.md#valutazione-di-tutte-le-finestre),
[comandi](../../README.md#valutare-tutte-le-finestre-per-fold).

## D16 - Solo EEG sull'intera epoca

Decisione adottata il 2026-12-05 su richiesta dell'utente. Il solo EEG
usa finestre da 0,5 e 1 s sull'epoca intera da −3 a +4 s dal cue, nella
scansione esplorativa a `tmax` e con `--all-windows`. Gli indici EEG sono quelli
delle coppie della fusione per la configurazione di scarto scelta.
[Validazione](../concepts/validazione.md#classificazione-su-una-sola-modalità),
[comando](../../README.md#classificare-solo-eeg-o-solo-femg).

## D17 - Validazione annidata del tmax

Decisione adottata il 2026-12-07 su richiesta dell'utente. `--nested-tmax`
uniforma la griglia delle finestre dei sei metodi da −2 a +2 s dal cue.
Per soggetto e durata usa cinque fold esterni e seleziona il centro della
finestra in quattro fold interni stratificati sul training esterno. Il
fit alla finestra selezionata produce una predizione per trial di test
esterno. L'accuracy riportata è la media dei cinque fold esterni.
[Validazione](../concepts/validazione.md#validazione-annidata-del-tmax),
[comando](../../README.md#valutare-il-tmax-con-validazione-annidata).

## P01 - Percorso d'esame

**Data:** 2026-11-17. **Stato:** proposta ancora aperta.

Concordare domanda e inclusioni per gli sviluppi successivi alla baseline.
La questione è Q08. [Roadmap](stato-e-roadmap.md),
[questioni aperte](questioni-aperte.md).

## Fonti

- [Modello LLM Wiki](../sources/modello-llm-wiki.md): Architecture e Operations.
- [Schema locale](../AGENTS.md): strati, conservazione degli originali e manifesto.
- [Consegna](../sources/consegna-esame.md): percorsi d'esame.
- [Audit](../sources/audit-dati.md): snapshot e limiti della scansione.
- [Progetto Python](../sources/progetto-python.md) per classificazione e input storici.
