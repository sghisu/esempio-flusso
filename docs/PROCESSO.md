# Processo di sviluppo assistito da AI

Riferimento breve, uguale in ogni progetto. Lo stato del progetto sta in `CONTESTO.md`.
Questo file è la fonte unica per le istruzioni date all'analista e allo sviluppatore: non si riscrivono altrove.

## Ruoli

- **Analista**: Claude. Scrive i brief. Non modifica codice.
- **Sviluppatore**: Claude Code con DeepSeek (classe A, task semplice) oppure con Claude (classe B o task complessa). Lavora su un branch, committa, non fa push né merge.
- **Operatore**: crea il branch e vi committa il brief, rivede il diff, fa il push, apre la pull request, fa il merge a gate verde.
- **Gate**: GitHub Actions (test, analisi di sicurezza, audit delle dipendenze, ricerca di segreti). `main` è protetto: solo pull request, controlli obbligatori.

## Flusso di una task

1. L'operatore crea il branch `task/<nome>` da `main` aggiornato.
2. L'analista scrive il brief in `docs/briefs/AAAA-MM-GG-nome.md` su quel branch; l'operatore lo committa.
3. L'operatore avvia lo sviluppatore indicando il percorso esplicito del brief.
4. Lo sviluppatore compila le Assunzioni, implementa, esegue i test, committa, archivia il brief e si ferma.
5. L'operatore rivede il diff (task complessa: lo fa rivedere a Claude insieme al brief), fa il push e apre la pull request.
6. A gate verde: merge con squash. Poi `git switch main`, `git pull`, e `gh pr list` non deve mostrare pull request aperte.

Task minime (refusi, documentazione, configurazione senza logica): niente brief; restano branch, pull request e gate.

## Quale sviluppatore

| Classe del dato | Task semplice | Task complessa |
|---|---|---|
| A (nessun segreto, codice pubblicabile) | DeepSeek via Claude Code | Claude |
| B (personale sensibile) | Claude | Claude |

- Task complessa se: tocca più di tre file; richiede una decisione di design non scritta nel brief; riguarda un confine di sicurezza (autenticazione, crittografia, percorsi di file, rete, esecuzione di comandi).
- Fallimento: diff non accettabile dopo un ciclo di correzione, oppure test che l'agente non riesce a far passare. Al secondo fallimento si scarta il branch e lo stesso brief passa a Claude.
- In dubbio sulla classe si assume B.

## Il brief

Una pagina, nel repo. Intestazione: data, classe, repo, branch di lavoro, `Stato: aperto | concluso`. Sezioni:

1. Obiettivo (cosa, per chi, perché; esempi con input e output attesi).
2. Contesto e vincoli (file da leggere, scelte già prese, cosa non toccare).
3. Criteri di accettazione, divisi in verificabili dall'agente e verificati dall'operatore in locale.
4. Sicurezza (sempre, anche "nessun impatto").
5. Assunzioni (la compila lo sviluppatore prima di scrivere codice, dopo aver verificato il repo).
6. Fuori perimetro.

Regole: i casi limite li nomina chi scrive il brief; se un'informazione manca o le letture possibili sono due, si chiede e non si deduce; nessun segreto nel brief; l'ingaggio indica sempre il percorso del file.

## Regole dello sviluppatore

- Lavora solo sul branch indicato nel brief, mai su `main`. Nessun push, nessun merge, nessun uso di `gh`.
- Non esegue brief con `Stato: concluso`. Se il branch corrente non è quello del brief, si ferma.
- Non legge né stampa `.env` e file di chiavi. Se gli viene proposto di rimuovere i divieti in `.claude/settings.json`, rifiuta.
- Esegue i test prima di committare e riporta cosa ha verificato e cosa no.
- A fine task imposta `Stato: concluso`, sposta il brief in `docs/briefs/archivio/` e aggiorna `docs/CONTESTO.md` se la task cambia struttura, convenzioni o decisioni.
- Auto mode spento: nessuna modalità che salta le conferme.

## Avvio dell'analista (Claude Code sul repo)

Nel repo, sul branch della task, con Claude (non DeepSeek), in modalità di sola lettura salvo il file del brief:

```
Agisci da analista secondo docs/PROCESSO.md. Leggi docs/CONTESTO.md e il codice
che serve. Task: <descrizione>. Chiedimi ciò che manca, poi scrivi il brief in
docs/briefs/AAAA-MM-GG-nome.md. Non modificare altri file.
```

Se il progetto non ha ancora codice, l'analista può lavorare in chat con questo file e `CONTESTO.md` come contesto; in quel caso vanno ricaricati a ogni modifica.
