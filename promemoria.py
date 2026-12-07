from pathlib import Path
import random


RADICE = Path(__file__).resolve().parent
RISORSE = RADICE / "illustrazioni"
MILLISECONDI_AL_MINUTO = 60 * 1000
MASSIMO_MINUTI = (2**32 - 1) // MILLISECONDI_AL_MINUTO
TOOLTIP_SOSPESO = "Bevi, eroe! · Promemoria sospesi"
VIGNETTE = (
    ("gatto.png", "Obiezione! Quel bicchiere è ancora pieno."),
    ("cactus.png", "Bevo anche io. E sono un cactus!"),
    ("goccia.png", "Il mio superpotere? Ricordarmi di bere."),
    ("polpo.png", "Otto braccia, zero scuse."),
    ("pinguino.png", "Acqua della casa. La casa è un igloo."),
    ("drago.png", "Il toast è cotto. Anch’io, quasi."),
    ("bradipo.png", "Sto arrivando. Il bicchiere mi aspetta."),
    ("robot.png", "Batteria all’1%. Inserire un sorso."),
    ("anatra.png", "Capitano, bicchiere a dritta!"),
    ("aliena.png", "Portatemi dal vostro rubinetto."),
)


def leggi_intervallo(percorso):
    try:
        minuti = int(percorso.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 15
    return minuti if 1 <= minuti <= MASSIMO_MINUTI else 15


def tooltip_prossima_bevuta(secondi):
    minuti, secondi = divmod(max(0, secondi), 60)
    return f"Bevi, eroe! · Prossima bevuta tra {minuti} min {secondi:02d} s"


def prossima_vignetta(rimanenti, ultima):
    if not rimanenti:
        rimanenti.extend(VIGNETTE)
        random.shuffle(rimanenti)
        if rimanenti[-1] == ultima:
            indice = random.randrange(len(rimanenti) - 1)
            rimanenti[-1], rimanenti[indice] = rimanenti[indice], rimanenti[-1]
    return rimanenti.pop()
