# Schema e manutenzione della wiki

Queste istruzioni completano [quelle del progetto](../AGENTS.md). La wiki è in
italiano, usa Markdown standard ed è mantenuta dall'agente insieme all'utente.
L'[indice](index.md) è il punto di ingresso; il [registro](log.md) conserva la
storia delle operazioni. Il modello di partenza è descritto nella
[scheda LLM Wiki](sources/modello-llm-wiki.md).

## Strati e confini

- **Originali:** `docs/` e `data/Recordings/`, comprese le note e il codice MATLAB
  distribuito. Leggerli senza modificarli, spostarli o duplicarli per la wiki.
  Nuove fonti documentali vanno in `docs/`; nuovi dataset restano in `data/`.
- **Artefatti derivati:** `reports/` e il codice Python del progetto. Sono fonti
  locali aggiornabili dai rispettivi workflow, non nuovi originali immutabili.
  La wiki deve indicare quale snapshot ha usato.
- **Conoscenza compilata:** le pagine di `wiki/`. `sources/` contiene schede
  delle fonti; `concepts/` sintetizza temi trasversali; `project/` raccoglie stato,
  questioni aperte e decisioni. Creare altre categorie solo quando servono.

## Convenzioni delle pagine

Ogni pagina, tranne `AGENTS.md`, inizia con questo frontmatter YAML piatto:

```yaml
---
type: concept
updated: 2026-11-17
status: active
---
```

`type` ammette `index`, `log`, `source`, `concept`, `synthesis`, `project`;
`status` ammette `active`, `draft`, `superseded`. Usare date ISO locali e
aggiornare `updated` quando cambia il contenuto. `active` significa pagina
corrente, non verità scientifica verificata. Nomi dei file in minuscolo con
trattini, titoli descrittivi, un argomento per pagina.

Usare link Markdown inline con percorsi relativi alla pagina e slash `/`;
evitare wikilink e percorsi assoluti. Ogni pagina va elencata nell'indice con
una frase descrittiva e collegata da almeno un'altra pagina di contenuto, oltre
a indice e registro. Indice e registro sono esclusi da questo ultimo requisito.

Ogni pagina di contenuto ha `## Fonti` con link alle schede o agli originali e
locatori verificabili: pagina PDF, sezione del report, funzione/variabile MATLAB,
chiave JSON o comando con artefatto di risultato. Mettere citazioni anche vicino
alle affermazioni numeriche o controverse. Le schede fonte indicano ambito,
limiti e pagine della wiki interessate. Non inventare riferimenti bibliografici.

Distinguere sempre **osservazione dell'audit**, **descrizione della consegna**,
**comportamento letto nel codice**, **interpretazione/proposta** e **decisione
accettata**. Non trasformare una proposta in un requisito o una scelta approvata.
Documentare unità, Fs, allineamento, selezioni, semi e limiti quando pertinenti.
Conservare le contraddizioni in `project/questioni-aperte.md` con ID stabile,
evidenze, impatto e criterio di chiusura; non risolverle per supposizione.

## Integrare una fonte (ingest)

1. Leggere indice, pagine pertinenti e fonte. Per PDF leggere anche figure e
   tabelle rilevanti; per immagini leggere separatamente i riferimenti visivi.
   L'esistenza di un binario o di un hash non prova che sia stato analizzato.
2. Creare o aggiornare la scheda in `sources/`, indicando data di lettura,
   originali, contenuto utile e limiti. Per dati grandi partire dall'inventario
   e dichiarare se non è stata rieseguita la scansione.
3. Integrare i concetti e lo stato, aggiungere collegamenti reciproci, registrare
   contrasti e questioni ancora aperte. Non limitarsi alla scheda riassuntiva.
4. Aggiornare `sources/manifest.json`: `version` vale 1; ogni elemento di `sources`
   contiene `page` relativo a `wiki/`, `ingested` in formato ISO e `files`, lista
   di oggetti con `path` relativo alla radice e `sha256` del file letto. Le
   schede devono collegare tutti i file registrati nel proprio elemento.
   Calcolare gli hash solo dopo la lettura e l'integrazione. Non aggiornarli per
   nascondere una fonte cambiata. Un nuovo JSON di audit richiede riesame delle
   pagine dipendenti, anche se i file raw non sono cambiati.
5. Aggiornare indice e `updated`; aggiungere una voce in fondo al registro con
   fonti, pagine toccate, limiti e verifiche. Eseguire il controllo della wiki.

Il manifesto riguarda documenti, note, codice e snapshot JSON effettivamente
usati, non tutti gli 11 GB dei segnali. Gli hash dei dati nello snapshot restano
di competenza di `scripts/audit_data.py`. Non servono embedding o servizi esterni.

## Rispondere a una domanda (query)

Leggere indice e pagine pertinenti, risalire alle fonti per i dettagli e citare
i file nella risposta. Se non c'è evidenza sufficiente, indicare la lacuna.
Confronti o sintesi utili e durevoli possono diventare nuove pagine, aggiornando
collegamenti, indice e registro. Non archiviare automaticamente ogni scambio o
domanda occasionale; registrare le query che producono conoscenza persistente.

## Controllare la wiki (lint)

Eseguire dalla radice:

```powershell
uv run scripts/check_wiki.py
```

Il controllo è di sola lettura: verifica frontmatter, link a file locali,
catalogazione, pagine senza collegamenti in ingresso da altre pagine di
contenuto, presenza delle sezioni Fonti, formato del registro e hash delle
fonti registrate. Non controlla anchor, URL remoti, correttezza scientifica o
integrità corrente dei raw; supporta i link inline adottati qui.

Rivedere anche contraddizioni, affermazioni superate, concetti mancanti e
domande aperte. Un hash diverso richiede lettura e aggiornamento delle pagine
dipendenti. Registrare l'esito del lint con i limiti della verifica. Per
verificare lo strumento usare `uv run python -m unittest discover -s tests`.

## Registro e decisioni

Il registro è append-only: aggiungere voci con intestazione
`## [AAAA-MM-GG] ingest | Titolo`, oppure operazione `query`, `lint`, `decision`.
Aggiornare il frontmatter del registro senza riscrivere le vecchie voci;
correzioni a voci precedenti si aggiungono come nuove annotazioni.

Le decisioni hanno ID stabile, data, motivazione, stato (`adottata`, `proposta`,
`superata`) e conseguenze. Collegare l'eventuale decisione sostitutiva. La
scelta del percorso d'esame o degli esperimenti resta aperta finché non viene
effettivamente concordata o richiesta dall'utente.
