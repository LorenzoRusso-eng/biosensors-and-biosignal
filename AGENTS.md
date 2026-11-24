# Istruzioni per gli agenti

## Contesto

Questo è il progetto Python del corso Biosensors and Biosignal.
Mantieni le modifiche focalizzate sulla richiesta e aggiorna il README quando
cambiano i comandi di avvio o la struttura del progetto.

## Stile di implementazione

- Scrivi in Python per uso interno. Mantieni il codice semplice e lineare,
  con un flusso facile da seguire e da eseguire subito.
- Progetta per il solo caso d'uso previsto. Per ora evita validazioni difensive
  e protezioni pensate per altri modi di usare il codice.
- Usa funzioni e moduli quando migliorano la leggibilità. Quando implementi
  preprocessing e classificazione, usa una cartella per ciascuna fase con il
  proprio `main.py`. Dividi in moduli soprattutto la classificazione e tieni
  il preprocessing nel suo `main.py` finché è sufficiente.
- Per la replica della baseline, segui per ora solo la descrizione del problema
  per la sequenza di preprocessing, la classificazione e i grafici. Affronta
  le tracce d'esame quando te lo chiede l'utente.
- Documenta le scelte che la descrizione del problema lascia aperte.

## Ambiente e dipendenze

- Usa `uv` per gestire ambiente, dipendenze ed esecuzione.
- La versione Python di riferimento è 3.12, indicata in `.python-version`.
- L'ambiente virtuale locale è `.venv`; non modificarlo manualmente.
- Usa `uv sync --locked` per riprodurre l'ambiente esistente.
- Usa `uv run <script.py>` per eseguire gli script.
- Aggiungi dipendenze con `uv add <pacchetto>` e strumenti di sviluppo con
  `uv add --dev <pacchetto>`, soltanto quando servono.
- Mantieni aggiornati insieme `pyproject.toml` e `uv.lock`; genera il lockfile
  tramite `uv`, senza modificarlo manualmente.
- Se la cache globale non è scrivibile, usa `uv --cache-dir .uv-cache <comando>`.

## Struttura e convenzioni

- `code/main.py` è il punto di ingresso della classificazione.
- Usa nomi descrittivi, indentazione di quattro spazi e annotazioni di tipo
  nelle nuove funzioni quando utili.
- Proteggi il codice eseguibile con `if __name__ == "__main__":`.
- Mantieni separati acquisizione, elaborazione e visualizzazione quando queste
  funzionalità vengono introdotte.
- Nelle analisi di segnali, esplicita unità di misura, frequenza di campionamento
  e parametri di elaborazione; conserva i dati originali.
- Per procedure casuali, rendi configurabile e documenta il seme usato.
- Non aggiungere ambienti virtuali, cache, credenziali o dati sensibili al repository.

## Verifica delle modifiche

- Dopo modifiche all'ambiente, esegui `uv sync --locked`.
- Per controllare l'avvio, esegui `uv run code/main.py --help`.
- Verifica il comportamento modificato con controlli mirati; introduci test
  quando aiutano a validare logica significativa.
- Nel resoconto finale indica cosa hai cambiato e quali verifiche hai eseguito.

## Wiki del progetto

- La base di conoscenza persistente è in `wiki/`. Prima di rispondere a domande
  sul progetto, integrare fonti o modificare analisi dei segnali, leggi
  `wiki/AGENTS.md`, `wiki/index.md` e le pagine pertinenti.
- Usa le fonti originali per verificare dettagli, contraddizioni e informazioni
  che la wiki non copre. Non presentare risultati della consegna come risultati
  ottenuti dal codice Python del progetto.
- Mantieni aggiornate le pagine coinvolte quando cambiano codice, dati,
  risultati o decisioni; aggiorna indice e registro secondo lo schema della wiki.
- Per verificare la wiki esegui `uv run scripts/check_wiki.py`. Il controllo
  non sostituisce la revisione scientifica o un nuovo audit dei segnali.
