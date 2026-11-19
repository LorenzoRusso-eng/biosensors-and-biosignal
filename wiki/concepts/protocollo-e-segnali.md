---
type: concept
updated: 2026-11-18
status: active
---

# Protocollo e segnali

La [consegna](../sources/consegna-esame.md), pp. 3-4, descrive dieci partecipanti,
cinque fonemi, 60 ripetizioni per fonema e sincronizzazione LSL di EEG, fEMG e
cue visivi. I blocchi `block*` osservati dall'[audit](../sources/audit-dati.md)
hanno 150 marker ciascuno, 30 per classe. L'archivio effettivo non contiene
300 trial utilizzabili in entrambe le modalità per ogni partecipante.

## Classi

La mappa deriva da `phonemes` nel [codice MATLAB](../sources/codice-matlab.md),
non dall'ordine con cui i fonemi sono elencati nel PDF.

| Marker | Fonema | Esempio |
| --- | --- | --- |
| 1 | /sh/ | ship |
| 2 | /ee/ | tree |
| 3 | /oo/ | book |
| 4 | /p/ | pizza |
| 5 | /ar/ | car |

I marker non codificano loud/silent. `Sub1/rec2silent.xdf` contiene 30 trial,
ma il nome del file non fornisce una codifica completa di condizione per tutti
gli altri trial. Sub0 resta una misura di prova secondo le
[note originali](../sources/note-dataset.md).

## Stream XDF

| Nome | Modalità | Canali | Fs nominale | Unità dichiarata |
| --- | --- | ---: | --- | --- |
| `EEGstreamANTNeuro 000013` | EEG | 64 | 512 Hz | `microvolts` |
| `UB-2009.07.07` | fEMG | 8 | 2.400 Hz; 512 Hz per Sub1 | `uV` |
| `Stringstream` | Cue/classi | 1 | Irregolare, nominale 0 Hz | Stringhe 1-5 |

L'header fEMG dichiara anch'esso `type == EEG`. Selezionare per nome, numero
dei canali e dispositivo; non assumere un ordine fisso degli stream. Le unità
sono dichiarazioni degli header, non una calibrazione indipendente.
[Evidenze: report, Struttura delle registrazioni XDF](../sources/audit-dati.md).

### Scala dell'EEG ANT negli XDF

Nel primo blocco di Sub5 le etichette dei marker XDF coincidono con le prime
150 etichette del MAT EEG. Sui primi dieci trial, dopo passa-banda 0,5–70 Hz e
CAR, la correlazione mediana fra XDF e MAT è 0,94 su Cz, 0,89 su P7 e 0,92
su Oz. Il rapporto mediano fra deviazioni standard MAT/XDF sui tre canali è
rispettivamente 943.000, 907.000 e 958.000. La scala e la concordanza indicano
che i campioni XDF sono in volt, a fronte dell'etichetta `microvolts` negli
header. Per generare gli `.npz`, il preprocessing ha applicato il fattore
`10⁶` all'uscita dell'ICA e la soglia di ±100 µV. Il confronto è una verifica
di scala su Sub5. [Blocco XDF](../../data/Recordings/Sub5/block1.xdf),
[MAT EEG](../../data/Recordings/Sub5/EEGextracted2.mat),
[provenienza delle epoche Python](../../README.md#provenienza-delle-epoche-python).

Il canale EEG 32 è GND e non va trattato automaticamente come canale corticale.
L'associazione degli otto canali EMG ai muscoli viene dall'ordine nel codice,
non dai nomi numerici degli header.

## Epoche MAT

Gli array dei segnali sono `double` con assi **canali × campioni × trial**.
`X(:,:,j)` estrae tutti i canali e i campioni del trial `j` in MATLAB.
I vettori riga `markers` e `mark` contengono i codici dei fonemi. Nei MAT
la loro classe dichiarata è `double`. SciPy li legge come `uint8` con
`loadmat` e come `float64` con `loadmat(..., mat_dtype=True)`.
Frequenze e unità si ricavano da codice e documentazione. [Verifica](../log.md).

| Variabile | Forma tipica | Significato |
| --- | --- | --- |
| `MATclasseeg` | 64 × 1.793 × N | EEG a 256 Hz, da −3 a +4 s rispetto al cue. |
| `MATclasseeg_mo` | 64 × 1.793 × N | Stessa frequenza e finestra rispetto all'inizio del movimento. |
| `MATclassmrcp` | 64 × 113 × N | EEG passa-basso a 5 Hz e ricampionato a 16 Hz, da −3 a +4 s rispetto al cue. |
| `MATclassmrcp_car` | 64 × 113 × N | MRCP allineato al cue, ottenuto con il riferimento alla media dei canali EEG diversi da GND. |
| `MATclassmrcp_mo` | 64 × 113 × N | MRCP allineato all'inizio del movimento. |
| `MATclassmrcp_mo_car` | 64 × 113 × N | MRCP allineato all'inizio del movimento e con riferimento CAR. |
| `markers` (EEG) | 1 × N | Codici dei fonemi nell'ordine delle epoche allineate al cue. |
| `MATclass_env` | 8 × 9.601 × N | Inviluppo RMS EMG normalizzato, a 2.400 Hz, da −2 a +2 s rispetto allo zero nativo. Il confronto con gli XDF identifica l'onset per Sub1 e Sub3–Sub9. Per Sub2 il riferimento è indeterminato. |
| `MATclass_envrm` | 8 × 9.601 × R | Stesse finestre di `env` dopo l'esclusione dei trial con picchi anomali, con normalizzazione separata. |
| `markers` (EMG) | 1 × M | Codici del set prima delle esclusioni. In sette file M supera di 150 il numero di epoche di `MATclass_env`. |
| `mark` (EMG) | 1 × R | Codici dei fonemi nell'ordine delle epoche di `MATclass_envrm`. |

Le lunghezze delle epoche includono entrambi gli estremi. Per Sub1 i due
array EMG hanno 2.049 campioni per epoca a 512 Hz. Il codice calcola
l'inviluppo RMS su circa 100 ms e sottrae il minimo temporale per canale e
trial dopo la normalizzazione. Le ampiezze degli inviluppi sono adimensionali.
[Script di estrazione](../../data/Recordings/Processing/gtec_pipeline_eeg.m).

Sub2 dispone delle sole varianti EEG allineate al cue. Le tre varianti
`_mo` di Sub4 corrispondono alle epoche EEG 151–300. Per il riscontro e
le eccezioni dei vettori EMG vedi [allineamento](allineamento-trial.md).
Il confronto con gli XDF documenta il riferimento fEMG effettivo. Il ramo
attivo di `gtec_pipeline_eeg.m` estrae al cue e la riga alternativa
commentata estrae all'onset. [Verifica sugli originali](allineamento-trial.md#coppie-nella-classificazione-dai-mat).

## Fonti

- [Consegna](../sources/consegna-esame.md): §§3-6.
- [Audit](../sources/audit-dati.md): Protocollo e significato delle etichette; Struttura delle registrazioni XDF; Struttura delle epoche MATLAB.
- [Codice MATLAB](../sources/codice-matlab.md): `phonemes`, frequenze e `muscle`.
- [Script di estrazione](../../data/Recordings/Processing/gtec_pipeline_eeg.m): righe 67–114, CAR, filtro e ricampionamento MRCP. Righe 116–177 e 206–217, epoche, outlier e normalizzazione.
- [Note](../sources/note-dataset.md): misura di prova Sub0.
- [Provenienza delle epoche Python](../../README.md#provenienza-delle-epoche-python) per scala e soglia EEG.
