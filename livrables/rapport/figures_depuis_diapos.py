"""Extrait de la présentation les schémas réutilisés comme figures du rapport.

Prend l'image finale de chaque diapo (rendue dans presentation/_verif/), retire
le titre et le pied de page (la légende Word les remplace), puis resserre le
cadre sur le contenu réel : la grille de points du fond est trop claire pour
être prise pour du contenu.
"""
from pathlib import Path

from PIL import Image

ICI = Path(__file__).resolve().parent
SOURCE = ICI.parent / "presentation" / "_verif"
CIBLE = ICI / "figures"

DIAPOS = [
    "D04_CibleMethode", "D05_Triage", "D07_Preuve", "D08_AvantApres",
    "D09_CI", "D10_Jit", "D11_Conformite", "D13_Decision",
]
HAUT, BAS = 165, 640          # sous le titre, au-dessus du pied de page
GAUCHE, DROITE = 30, 1250
SEUIL = 170                   # un pixel plus sombre que ça est du contenu
MARGE = 18


def lignes_de_contenu(image):
    gris = image.convert("L")
    largeur = gris.width
    pixels = gris.load()
    return [y for y in range(HAUT, BAS)
            if any(pixels[x, y] < SEUIL for x in range(GAUCHE, DROITE, 2))]


CIBLE.mkdir(exist_ok=True)
for nom in DIAPOS:
    image = Image.open(SOURCE / f"{nom}.png").convert("RGB")
    lignes = lignes_de_contenu(image)
    haut = max(HAUT, lignes[0] - MARGE)
    bas = min(BAS, lignes[-1] + MARGE)
    image.crop((GAUCHE, haut, DROITE, bas)).save(CIBLE / f"{nom}.png")
    print(f"{nom}: lignes {haut}-{bas}")
