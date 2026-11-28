import argparse
import os
import sys

from renamer import __version__
from renamer.blocco import (
    ErroreCollisione,
    calcola_piano,
    elenca_cartella,
    esegui_piano,
)


def _crea_parser():
    parser = argparse.ArgumentParser(
        prog="renamer",
        description="Rinomina i file di una cartella con nomi normalizzati.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("cartella", nargs="?", help="cartella da elaborare")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="mostra le rinomine senza eseguirle",
    )
    return parser


def _stampa_rinomine(rinomine):
    for vecchio, nuovo in rinomine:
        print(f"{vecchio} -> {nuovo}")


def main(argv=None):
    """Punto di ingresso: restituisce il codice di uscita.

    0 completato o senza argomenti; 1 collisioni; 2 cartella non valida;
    3 errore durante la rinomina.
    """
    parser = _crea_parser()
    args = parser.parse_args(argv)

    if args.cartella is None:
        parser.print_help()
        return 0

    if not os.path.isdir(args.cartella):
        print(f"errore: {args.cartella}: non è una cartella", file=sys.stderr)
        return 2

    file, altri = elenca_cartella(args.cartella)
    try:
        piano = calcola_piano(file, altri)
    except ErroreCollisione as errore:
        print("errore: collisioni tra i nomi, nessun file rinominato:", file=sys.stderr)
        for conflitto in errore.conflitti:
            print(f"  {conflitto}", file=sys.stderr)
        return 1

    for nome in piano.saltati:
        print(f"saltato (nome vuoto dopo la normalizzazione): {nome}", file=sys.stderr)

    if args.dry_run:
        _stampa_rinomine(piano.rinomine)
    else:
        fatti = []
        try:
            esegui_piano(args.cartella, piano, fatti)
        except OSError as errore:
            _stampa_rinomine(fatti)
            print(f"errore durante la rinomina: {errore}", file=sys.stderr)
            return 3
        _stampa_rinomine(fatti)

    print(
        f"Riepilogo: {len(piano.rinomine)} rinominati, "
        f"{piano.invariati} invariati, {len(piano.saltati)} saltati"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
