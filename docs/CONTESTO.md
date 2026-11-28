# Contesto del progetto: esempio-flusso

Ultimo aggiornamento: 2026-11-28 (dopo la PR #2). Si aggiorna nella stessa branch di ogni task che cambia struttura, convenzioni o decisioni.
Le regole del processo sono in `PROCESSO.md`.

## Scopo

Progetto pilota per provare il flusso di sviluppo assistito da AI (brief nel repo, sviluppatore su branch, gate automatico, merge a gate verde). L'obiettivo funzionale è un piccolo strumento da riga di comando, `renamer`, che normalizza i nomi dei file di una cartella.

## Classe del dato

A. Repo pubblico (`sghisu/esempio-flusso`). Nessun segreto; solo codice pubblicabile.

## Stack e struttura

- Python: il gate usa 3.12, in locale si usa 3.13. Il codice usa solo la libreria standard; le dipendenze di sviluppo sono in `requirements-dev.txt` (pytest, bandit, pip-audit).
- `renamer/__init__.py`: `__version__ = "0.1.0"`.
- `renamer/cli.py`: argparse; oggi gestisce solo `--version`, nessuna logica di rinomina.
- `renamer/slug.py`: `slugify(testo) -> str`, funzione pura (output solo `a-z`, `0-9`, `-`).
- `tests/`: `test_smoke.py`, `test_slug.py`.
- `pytest.ini`: `pythonpath = .`, `testpaths = tests`.
- `.github/workflows/gate.yml`: job `test`, `sast`, `audit`, `secrets`.
- `docs/briefs/`: `TEMPLATE.md` e `archivio/` (brief conclusi).
- `.gitattributes`: `* text=auto eol=lf`.

## Comandi

- Test: `python -m pytest -q`
- Analisi statica: `bandit -r renamer -ll`
- Audit dipendenze: `pip-audit -r requirements-dev.txt`

## Convenzioni

- Un branch per task, `task/<nome>`; commit piccoli, in italiano, all'imperativo.
- Brief in `docs/briefs/AAAA-MM-GG-nome.md`, archiviato nella stessa branch a fine task.
- Codice, docstring e test in italiano.
- Merge con squash dopo i controlli verdi; `main` protetto.

## Stato

- Fatte: struttura iniziale e gate (#0), `slugify` (#1, task semplice con DeepSeek), `.gitattributes` (#2, task minima).
- Nota su `slugify`: lettere non scomponibili da Unicode (`ß`, `ø`, `ł`) e caratteri non latini diventano separatori (`"Straße"` dà `"stra-e"`); non era specificato nel brief e non è stato deciso un comportamento diverso.

## Prossima task prevista

Rinomina in blocco dei file di una cartella: tocca il file system, quindi è complessa e va a Claude. Punti da trattare nel brief: collisioni tra nomi, nessun percorso fuori dalla cartella indicata, modalità `--dry-run`, gestione delle estensioni. Il brief non è ancora scritto.

## Cosa non toccare

`gate.yml` e `.claude/settings.json` si modificano solo con una task dedicata.
