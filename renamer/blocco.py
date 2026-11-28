"""Rinomina in blocco dei file di una cartella.

La logica è divisa in due passi: il calcolo del piano (``calcola_piano``,
puro rispetto ai nomi, non tocca il file system) e l'esecuzione
(``esegui_piano``). ``elenca_cartella`` legge i nomi dalla cartella.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

from renamer.slug import slugify


class ErroreCollisione(Exception):
    """Sollevata quando il piano porterebbe a nomi in conflitto."""

    def __init__(self, conflitti):
        self.conflitti = list(conflitti)
        super().__init__("; ".join(self.conflitti))


@dataclass
class Piano:
    """Esito del calcolo: cosa rinominare e cosa no."""

    rinomine: list = field(default_factory=list)  # coppie (vecchio, nuovo)
    invariati: int = 0
    saltati: list = field(default_factory=list)  # nomi con slug vuoto


def nome_nuovo(nome: str) -> str:
    """Restituisce il nome nuovo di ``nome``, o ``""`` se lo slug è vuoto.

    Nome nuovo = ``slugify(stem)`` + ultimo suffisso in minuscolo.
    """
    percorso = Path(nome)
    slug = slugify(percorso.stem)
    if not slug:
        return ""
    return slug + percorso.suffix.lower()


def calcola_piano(file, altri=()) -> Piano:
    """Calcola il piano di rinomina, senza toccare il file system.

    ``file`` sono i nomi dei file regolari da considerare; ``altri`` sono i
    nomi di tutte le altre voci della cartella (nascosti, sottocartelle,
    link simbolici) che restano come sono. Solleva ``ErroreCollisione`` se
    due nomi finali coincidono o se un nome nuovo coincide con una voce che
    resta com'è (confronto senza distinzione di maiuscole).
    """
    piano = Piano()
    occupati = {nome.casefold() for nome in altri}
    finali = {}  # nome finale (casefold) -> nomi vecchi che lo producono
    conflitti = []

    for vecchio in sorted(file):
        nuovo = nome_nuovo(vecchio)
        if not nuovo:
            piano.saltati.append(vecchio)
        elif nuovo == vecchio:
            piano.invariati += 1
            occupati.add(vecchio.casefold())
        else:
            piano.rinomine.append((vecchio, nuovo))
            finali.setdefault(nuovo.casefold(), []).append(vecchio)

    # i file saltati restano com'è: i loro nomi sono occupati
    occupati.update(nome.casefold() for nome in piano.saltati)

    for chiave, vecchi in sorted(finali.items()):
        nuovo = nome_nuovo(vecchi[0])
        if len(vecchi) > 1:
            conflitti.append(f"{', '.join(vecchi)} -> {nuovo}")
        elif chiave in occupati:
            conflitti.append(f"{vecchi[0]} -> {nuovo} (esiste già)")

    if conflitti:
        raise ErroreCollisione(conflitti)
    return piano


def elenca_cartella(cartella):
    """Legge ``cartella`` e restituisce ``(file, altri)`` come liste di nomi.

    ``file`` contiene solo i file regolari non nascosti; link simbolici,
    sottocartelle e nascosti finiscono in ``altri``. Nessuna ricorsione.
    """
    file, altri = [], []
    with os.scandir(cartella) as voci:
        for voce in voci:
            regolare = (
                not voce.name.startswith(".")
                and not voce.is_symlink()
                and voce.is_file(follow_symlinks=False)
            )
            (file if regolare else altri).append(voce.name)
    return file, altri


def esegui_piano(cartella, piano: Piano, fatti: list) -> None:
    """Esegue le rinomine del piano dentro ``cartella``.

    Ogni rinomina riuscita è aggiunta a ``fatti``, così chi chiama sa cosa è
    stato fatto anche se una rinomina successiva solleva ``OSError``. Nessun
    rollback.
    """
    for vecchio, nuovo in piano.rinomine:
        # i nomi vengono da una lettura della cartella e da slugify: niente
        # separatori; il controllo evita comunque di uscire dalla cartella
        if os.path.basename(vecchio) != vecchio or os.path.basename(nuovo) != nuovo:
            raise ValueError(f"nome non valido: {vecchio!r} -> {nuovo!r}")
        os.rename(os.path.join(cartella, vecchio), os.path.join(cartella, nuovo))
        fatti.append((vecchio, nuovo))
