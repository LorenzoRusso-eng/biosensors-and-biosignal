---
type: source
updated: 2026-11-18
status: active
---

# Fonte: stato del progetto Python

Snapshot del 18 novembre 2026 per la riproduzione Python dei §§6–7.

## Stato letto nei file

- Il punto d'ingresso radice controlla l'avvio dell'ambiente. [main.py](../../main.py).
- Il preprocessing legge XDF e salva epoche con assi trial × canale × tempo,
  frequenze, origini temporali, etichette e indici dei marker condivisi.
  [preprocessing/main.py](../../preprocessing/main.py).
- Il secondo punto d'ingresso legge le epoche e gestisce finestre, fusione e
  tabelle. I moduli raccolgono feature, predizioni sLDA a cinque fold e figure.
  [classification/main.py](../../classification/main.py),
  [features.py](../../classification/features.py), [slda.py](../../classification/slda.py),
  [plots.py](../../classification/plots.py).
- Python >=3.12 e dipendenze scientifiche sono dichiarati nella
  [configurazione](../../pyproject.toml).
- [.python-version](../../.python-version) fissa la versione di riferimento 3.12;
  [uv.lock](../../uv.lock) conserva la risoluzione delle dipendenze.
- Il README riporta i comandi di avvio, le formule e i parametri scelti per
  completare la descrizione. [Riproduzione della baseline](../../README.md#riprodurre-la-baseline-del-problema).

La presenza delle dipendenze nel lockfile non prova che un esperimento sia
stato eseguito. L'avvio va verificato con `uv run main.py`; un nuovo risultato
scientifico richiede codice, configurazione e artefatti tracciati.

## Pagine interessate

[Stato e roadmap](../project/stato-e-roadmap.md), [sintesi](../overview.md),
[decisioni](../project/decisioni.md), [preprocessing e feature](../concepts/preprocessing-e-feature.md),
[allineamento](../concepts/allineamento-trial.md), [validazione](../concepts/validazione.md).

## Fonti

- [main.py](../../main.py): `main`.
- [Configurazione](../../pyproject.toml): `[project]`, `[dependency-groups]`.
- [Versione Python](../../.python-version) e [lockfile](../../uv.lock).
- [README](../../README.md): Stato del progetto, Ambiente e avvio, Wiki del progetto.
- [Preprocessing](../../preprocessing/main.py): `process_block`, `screen_epochs` e formato delle epoche.
- [Classificazione](../../classification/main.py): `analyze_subject`, `write_tables` e scelta della coorte.
