---
type: project
updated: 2026-12-11
status: active
---

# Guida alla wiki

La wiki raccoglie la documentazione sulla classificazione dei fonemi mediante
EEG e fEMG. L'indice elenca le pagine e rimanda alle verifiche più recenti.
[Indice della wiki](index.md).

## Percorsi di lettura

- Per inquadrare lo studio e i dati disponibili, parti dalla sintesi.
  [Quadro del progetto](overview.md).
- Per seguire la pipeline, consulta la preparazione dei segnali, l'abbinamento
  delle epoche e la valutazione dei modelli.
  [Preprocessing e feature](concepts/preprocessing-e-feature.md) ·
  [Allineamento dei trial](concepts/allineamento-trial.md) ·
  [Validazione e reporting](concepts/validazione.md).
- Per ricostruire un risultato o la sua provenienza, consulta il registro e
  segui i rimandi alle schede delle fonti.
  [Registro delle analisi](log.md) · [Fonti integrate](index.md#fonti-integrate).
- Per verificare lo stato del lavoro, consulta la roadmap e le questioni aperte.
  [Stato e roadmap](project/stato-e-roadmap.md) ·
  [Questioni aperte](project/questioni-aperte.md).

## Consultazione e controllo locale

Puoi leggere le pagine nel repository oppure aprire la radice del progetto
come vault in Obsidian. Per cercare un termine nel testo, esegui
`rg -n "argomento" wiki` dalla radice.

Per seguire i collegamenti alle registrazioni XDF e alle epoche MAT, usa una
copia locale con i file del corso nelle rispettive cartelle `data/SubN/`.

Per controllare collegamenti, metadati e hash registrati, esegui dalla radice
del progetto il comando seguente.

```powershell
uv run scripts/check_wiki.py
```

## Fonti

- Ambiente, dati richiesti e comandi di riproduzione.
  [README del progetto](../README.md).
- Convenzioni delle pagine, aggiornamento delle fonti e ambito del controllo.
  [Schema della wiki](AGENTS.md).
