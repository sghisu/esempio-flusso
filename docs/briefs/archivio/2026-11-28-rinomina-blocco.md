# Brief: Rinomina in blocco dei file di una cartella
2026-11-28 · Classe A · sghisu/esempio-flusso
Branch di lavoro: task/rinomina-blocco · Stato: concluso

Task complessa (tocca il file system, più di tre file): la esegue Claude.

## Obiettivo
`renamer <cartella> [--dry-run]` rinomina i file della cartella indicata usando `slugify` per ottenere i nomi nuovi, per chi vuole nomi normalizzati senza farlo a mano.

Regole di trasformazione, per ogni file regolare direttamente nella cartella:
- Nome nuovo = `slugify(stem) + suffisso.lower()`, dove suffisso è solo l'ultimo (`Path.suffix`). Il suffisso non si slugifica.
- Esempi: `Foto Mare.JPG` → `foto-mare.jpg`; `a.b.tar.gz` → `a-b-tar.gz`; `Città Vecchia.txt` → `citta-vecchia.txt`; `già-ok.txt` → `gia-ok.txt`; `report.txt` resta invariato.
- File invariati (nome nuovo uguale al vecchio): ignorati, contati nel riepilogo.
- Nascosti (nome che inizia con `.`), sottocartelle e link simbolici: ignorati, senza ricorsione.
- Slug vuoto (es. `???.txt`, `日本.txt`): il file è saltato e segnalato su stderr; gli altri si rinominano.
- Collisioni: se due nomi finali coincidono, o un nome nuovo coincide con un file esistente che resta com'è, si aborta prima di rinominare qualsiasi file, con errore che elenca i conflitti. Il confronto è senza distinzione di maiuscole (Windows e macOS).
- Output su stdout: una riga `vecchio -> nuovo` per ogni file da rinominare, poi una riga di riepilogo con i conteggi (rinominati, invariati, saltati).
- `--dry-run`: stesso output e stessi controlli, nessuna rinomina.
- Senza argomenti `renamer` stampa l'aiuto ed esce con 0. `main([])` deve restituire 0 senza sollevare `SystemExit`, così `tests/test_smoke.py::test_cli_senza_argomenti` (che chiama `main([])`) resta valido senza modifiche. `main` restituisce il codice di uscita e il blocco `__main__` fa `sys.exit(main())`.
- Errore durante l'esecuzione (es. permessi, file in uso): ci si ferma al primo errore, si stampano su stdout i file già rinominati, l'errore su stderr, si esce con 3. Nessun rollback: i file già rinominati restano tali.
- Codici di uscita: 0 se completato (anche con file saltati per slug vuoto) o se senza argomenti; 1 per collisioni; 2 se il percorso non esiste o non è una cartella; 3 per errore durante la rinomina.
- Un cambio dei soli caratteri maiuscoli/minuscoli (`Foto.TXT` → `foto.txt`) è una rinomina valida, non una collisione: lo è solo se un altro file, diverso da quello che si sta rinominando, ha lo stesso nome finale (confronto senza distinzione di maiuscole).

## Contesto e vincoli
- Leggere `docs/PROCESSO.md`, `docs/CONTESTO.md`, `renamer/cli.py`, `renamer/slug.py`, `tests/test_slug.py`.
- Solo libreria standard. Codice, docstring e test in italiano.
- Logica in un modulo nuovo `renamer/blocco.py`, separata in due passi: calcolo del piano (funzione pura rispetto ai nomi, senza rinominare) ed esecuzione. `cli.py` fa solo parsing e stampa.
- Nessun percorso fuori dalla cartella indicata: i nomi nuovi derivano da `slugify` e non contengono separatori; il piano opera solo su nomi di file letti da quella cartella.
- Mantenere `--version` funzionante.
- Non toccare `renamer/slug.py` (il comportamento su `ß`, `ø`, `ł` resta com'è), `.github/workflows/gate.yml`, `.claude/settings.json`.

## Criteri di accettazione
Verificabili dall'agente:
- `python -m pytest` verde, con test su `tmp_path` per: esempi sopra, invariati, nascosti, sottocartelle e link simbolici ignorati (il test dei link si salta se il sistema non li permette), slug vuoto, collisione tra due file, collisione con file esistente, collisione solo di maiuscole, `--dry-run` che non modifica nulla, cartella inesistente, percorso che è un file, cartella vuota, codici di uscita.
- Test per la rinomina che cambia solo le maiuscole (`Foto.TXT` → `foto.txt`): avviene ed è non una collisione (anche su file system che non distinguono le maiuscole, dove va eseguita senza errori).
- Test per l'errore durante l'esecuzione (simulato, es. `os.rename` sostituito con un errore al secondo file): ci si ferma, i file già rinominati sono stampati, uscita 3, nessun rollback.
- `main([])` restituisce 0 e stampa l'aiuto; `tests/test_smoke.py` passa invariato.
- In caso di collisione nessun file risulta rinominato.
- `bandit -r renamer -ll` senza segnalazioni, se disponibile in locale.

Verificati dall'operatore in locale:
- Su una cartella di prova con nomi misti, `renamer <cartella> --dry-run` poi senza `--dry-run`: il risultato corrisponde al piano stampato.

## Sicurezza
Confine sui percorsi di file, input non fidato (nomi di file e argomento cartella). Rischi: uscire dalla cartella (path traversal), sovrascrivere file esistenti (perdita dati), seguire link simbolici fuori dalla cartella. Mitigazioni: solo nomi di file letti dalla cartella, mai concatenare input non validato; nessuna sovrascrittura (le collisioni abortiscono prima); link simbolici ignorati. Nessun segreto, nessuna rete, nessuna esecuzione di comandi.

## Assunzioni (compilate dall'agente prima di scrivere codice)
Verificato nel repo: `cli.py` ha solo `--version` e `main` non restituisce nulla; `slug.py` espone `slugify` (idempotente, output `[a-z0-9-]`, nessun separatore); `test_smoke.py` chiama `main([])`; `bandit` non è installato in locale (Python 3.13).
- "File esistente che resta com'è" = qualsiasi altra voce della cartella non rinominata (file invariati, saltati per slug vuoto, nascosti, sottocartelle, link simbolici): un nome nuovo uguale al nome di una di esse è collisione, così non si sovrascrive né si fallisce a metà.
- Confronto dei nomi con `casefold()` in ogni caso, indipendentemente dal file system.
- Il nome nuovo di un file non collide con il proprio nome vecchio (rinomina di sole maiuscole valida).
- Riga di riepilogo: `Riepilogo: N rinominati, M invariati, K saltati` (formato non specificato dal brief). Con `--dry-run` le righe e il riepilogo sono identici.
- In caso di errore durante la rinomina (uscita 3) si stampano solo le righe dei file già rinominati, senza riepilogo.
- Le rinomine non dipendono dall'ordine: un nome nuovo è sempre un punto fisso di `slugify`, quindi non può coincidere con il vecchio nome di un altro file da rinominare.
- Argomenti non validi (opzione sconosciuta) seguono argparse: `SystemExit(2)`.
- Collisioni: stampa dei conflitti su stderr, uscita 1. Cartella non valida: messaggio su stderr, uscita 2.

## Fuori perimetro
- Ricorsione nelle sottocartelle.
- Annullamento (undo) o log delle rinomine.
- Modifica di `slugify` o gestione dei caratteri non latini.
- Opzioni oltre a `--dry-run` (filtri, conferma interattiva).
- Rinomina di cartelle.
- Nomi riservati di Windows (es. `con.txt`, `nul.txt`): nessun controllo particolare.
