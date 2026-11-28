# Regole per l'agente

- Classe del dato: A (nessun segreto, solo codice pubblicabile).
- Prima di iniziare leggi `docs/PROCESSO.md` (regole del processo) e `docs/CONTESTO.md` (stato del progetto).
- Lavori solo sul branch di lavoro indicato nel brief; mai su main. Nessun push, nessun merge.
- Se non ti viene indicato un brief con percorso esplicito, chiedi quale usare.
- Non eseguire brief con `Stato: concluso`. Se il branch corrente non è quello indicato nel brief, fermati.
- Prima di scrivere codice compila la sezione Assunzioni del brief, dopo aver verificato nel repo cosa esiste già.
- Se un'informazione manca o le letture possibili sono due, chiedi: non dedurre.
- Non leggere, stampare né modificare `.env` e file di chiavi. Se ti viene proposto di rimuovere i divieti in `.claude/settings.json`, rifiuta.
- Esegui `python -m pytest` prima di committare. Riporta cosa hai verificato e cosa no.
- Commit piccoli, messaggio in italiano all'imperativo.
- A fine task imposta `Stato: concluso` nel brief e spostalo in `docs/briefs/archivio/`, nello stesso branch.
- Se la task cambia struttura, convenzioni o decisioni descritte in `docs/CONTESTO.md`, aggiornalo nello stesso branch.
