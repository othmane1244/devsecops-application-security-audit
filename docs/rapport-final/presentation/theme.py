"""Palette, polices et briques réutilisables de la présentation.

Toutes les couleurs sont calculées pour le contraste sur fond blanc (salle
éclairée, projecteur). Si une couleur change, vérifier son ratio : minimum
4,5:1 pour du texte. Ne pas deviner.
"""
from pathlib import Path

import manimpango
import numpy as np
from manim import (
    BOLD,
    DOWN,
    ManimColor,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Line,
    Rectangle,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
)

# --------------------------------------------------------------------------
# Polices : enregistrement AVANT toute création de Text.
#
# Point critique : si une police est absente, Manim la remplace en silence par
# une police de secours qui perd les accents français. Le code dit « réel »,
# l'image affiche « reel ». Aucune erreur, aucun avertissement : le défaut
# n'apparaît qu'à l'image projetée. D'où la vérification explicite ci-dessous.
# --------------------------------------------------------------------------
FONTS_DIR = Path(__file__).parent / "fonts"

DISPLAY = "Archivo"         # grands titres, en capitales
BODY = "Archivo Narrow"     # texte courant
MONO = "Space Mono"         # chiffres, identifiants, code, étiquettes

# Les polices déjà connues du système sont utilisées telles quelles.
# On n'enregistre que celles qui manquent.
#
# Pourquoi cette distinction : sous Windows, une police enregistrée par
# manimpango.register_font() force fontconfig à relire son cache à CHAQUE
# rendu de texte. Mesuré ici : ~8 s par objet Text, contre ~0,07 s pour une
# police installée — soit plus d'une heure pour la présentation entière.
# Installer les .ttf (voir LISEZMOI.md) ramène le rendu à quelques minutes.
_DISPONIBLES = set(manimpango.list_fonts())
_A_ENREGISTRER = [f for f in (DISPLAY, BODY, MONO) if f not in _DISPONIBLES]

if _A_ENREGISTRER:
    for _fichier in sorted(FONTS_DIR.glob("*.ttf")):
        manimpango.register_font(str(_fichier.resolve()))
    _DISPONIBLES = set(manimpango.list_fonts())
_MANQUANTES = [f for f in (DISPLAY, BODY, MONO) if f not in _DISPONIBLES]
if _MANQUANTES:
    raise RuntimeError(
        "Polices absentes : {}. Les fichiers .ttf doivent se trouver dans {} "
        "(voir LISEZMOI.md). Sans elles, Manim substitue une police de secours "
        "et les accents français disparaissent de l'image, sans erreur.".format(
            ", ".join(_MANQUANTES), FONTS_DIR
        )
    )

# --------------------------------------------------------------------------
# Palette. Un seul accent porteur de sens par diapo, jamais décoratif.
# --------------------------------------------------------------------------
PAPER = ManimColor("#FFFFFF")   # fond de page
INK = ManimColor("#111114")     # texte principal
GRAY = ManimColor("#55555E")    # texte secondaire (7,4:1 sur blanc)
LINE = ManimColor("#D4D4DA")    # bordures et trame de points
TILE = ManimColor("#F6F6F8")    # aplat des cartes

PRIM = ManimColor("#0015A8")    # accent principal : le projet, ce qui est démontré
SEC = ManimColor("#00765C")     # succès / validation (5,6:1)
ERR = ManimColor("#B8180A")     # erreur / danger (7,0:1)
WARN = ManimColor("#8A4A00")    # avertissement, réserve (6,4:1)

# Plancher de lisibilité au projecteur. Imposé par le code, pas par discipline :
# un texte à 15 px est illisible au fond d'une salle.
MIN_TEXT = 22


# --------------------------------------------------------------------------
# Fabriques de texte. Le max() rend l'erreur de taille impossible.
# --------------------------------------------------------------------------
def titre(txt, taille=54, couleur=INK, **kw):
    """Titre de diapo, en capitales."""
    return Text(
        txt.upper(), font=DISPLAY, weight="BOLD",
        font_size=max(taille, MIN_TEXT), color=couleur, **kw
    )


def sous_titre(txt, taille=30, couleur=GRAY, **kw):
    return Text(txt, font=BODY, font_size=max(taille, MIN_TEXT), color=couleur, **kw)


def corps(txt, taille=28, couleur=INK, **kw):
    """Phrase courante. Archivo Narrow : les phrases ne sont pas en chasse fixe."""
    return Text(txt, font=BODY, font_size=max(taille, MIN_TEXT), color=couleur, **kw)


def donnee(txt, taille=26, couleur=INK, **kw):
    """Chiffre, identifiant, CVE, commande : réservé à la chasse fixe."""
    return Text(txt, font=MONO, font_size=max(taille, MIN_TEXT), color=couleur, **kw)


def etiquette(txt, taille=22, couleur=GRAY, **kw):
    """Petite étiquette. Jamais sous MIN_TEXT, d'où le max()."""
    return Text(
        txt.upper(), font=MONO, font_size=max(taille, MIN_TEXT), color=couleur, **kw
    )


# --------------------------------------------------------------------------
# Briques de mise en page
# --------------------------------------------------------------------------
def trame(rayon=0.012, pas=0.5, couleur=LINE):
    """Trame de points discrète, posée par la classe de base sur chaque diapo.

    Un seul VMobject contenant tous les points plutôt que ~500 objets Dot :
    le rendu passe de plusieurs minutes à quelques secondes par diapo, pour un
    résultat visuellement identique.
    """
    grille = VMobject(stroke_width=0, color=couleur)
    grille.set_fill(couleur, opacity=1.0)
    sommets = []
    x = -7.5
    while x <= 7.5:
        y = -4.0
        while y <= 4.0:
            # Chaque point est un petit carré ferme : 4 sommets + retour.
            sommets.append(
                [
                    np.array([x - rayon, y - rayon, 0.0]),
                    np.array([x + rayon, y - rayon, 0.0]),
                    np.array([x + rayon, y + rayon, 0.0]),
                    np.array([x - rayon, y + rayon, 0.0]),
                ]
            )
            y += pas
        x += pas
    for carre in sommets:
        grille.start_new_path(carre[0])
        for sommet in carre[1:]:
            grille.add_line_to(sommet)
        grille.add_line_to(carre[0])
    return grille


def filet(largeur=12.0, couleur=LINE, epaisseur=1.2):
    """Filet horizontal fin : sépare sans peser."""
    return Line(LEFT * largeur / 2, RIGHT * largeur / 2,
                stroke_width=epaisseur, color=couleur)


def pied(index, section, total=19):
    """Pied de page : section à gauche (accent PRIM), AMAN NN / TT à droite.

    Le jury sait toujours où il en est.
    """
    groupe = VGroup()
    gauche = etiquette(section, taille=22, couleur=PRIM)
    droite = donnee("AMAN  {:02d} / {:02d}".format(index, total), taille=22, couleur=GRAY)
    gauche.to_edge(DOWN, buff=0.28).to_edge(LEFT, buff=0.7)
    droite.to_edge(DOWN, buff=0.28).to_edge(RIGHT, buff=0.7)
    ligne = filet(largeur=14.0).next_to(gauche, UP, buff=0.16)
    ligne.set_x(0)
    groupe.add(ligne, gauche, droite)
    return groupe


def carte(contenu, marge=0.34, couleur_bord=LINE, remplissage=TILE, rayon=0.08):
    """Encadre un contenu dans un aplat clair."""
    fond = RoundedRectangle(
        corner_radius=rayon,
        width=contenu.width + 2 * marge,
        height=contenu.height + 2 * marge,
        stroke_width=1.2,
        stroke_color=couleur_bord,
        fill_color=remplissage,
        fill_opacity=1.0,
    )
    fond.move_to(contenu.get_center())
    return VGroup(fond, contenu)


def egaliser(*cartes):
    """Donne la même hauteur à plusieurs cartes et aligne leurs sommets.

    Deux cartes côte à côte de hauteurs différentes se lisent comme un
    déséquilibre, alors qu'il ne s'agit que d'un écart de contenu.
    """
    if not cartes:
        return cartes
    hauteur = max(c.height for c in cartes)
    for c in cartes:
        fond, contenu = c[0], c[1]
        fond.stretch_to_fit_height(hauteur)
        contenu.move_to(fond.get_center())
    return cartes


def egaliser_largeur(*cartes):
    """Donne la même largeur à des cartes empilées, contenu calé à gauche.

    Empilées, des cartes de largeurs différentes font décrocher leurs bords
    gauches : l'oeil y lit un désalignement, pas une différence de contenu.
    """
    if not cartes:
        return cartes
    largeur = max(c.width for c in cartes)
    for c in cartes:
        fond, contenu = c[0], c[1]
        marge = (fond.width - contenu.width) / 2
        fond.stretch_to_fit_width(largeur)
        contenu.align_to(fond, LEFT).shift(RIGHT * marge)
    return cartes


def surtitre(txt, couleur=PRIM):
    """Petite étiquette en capitales, au-dessus d'un titre ou d'un groupe."""
    return Text(txt.upper(), font=MONO, font_size=MIN_TEXT, color=couleur,
                weight=BOLD)


def pastille_personne(initiales, nom, accent=False):
    """Initiales dans un disque, puis le nom, le tout dans une pastille.

    `accent` distingue l'auteur de l'encadrant : trait bleu plutôt que gris.
    Les initiales se réduisent si elles débordent du disque.
    """
    couleur = PRIM if accent else GRAY
    disque = Circle(radius=0.30, fill_color=PAPER, fill_opacity=1,
                    stroke_color=couleur, stroke_width=3)
    lettres = donnee(initiales, taille=MIN_TEXT, couleur=couleur).move_to(disque)
    if lettres.width > 0.46:
        lettres.scale_to_fit_width(0.46)
    label = corps(nom, taille=25, couleur=INK)
    contenu = VGroup(VGroup(disque, lettres), label).arrange(RIGHT, buff=0.22)
    fond = RoundedRectangle(
        corner_radius=0.38,
        width=contenu.width + 0.5,
        height=0.80,
        fill_color=TILE,
        fill_opacity=1,
        stroke_color=couleur if accent else LINE,
        stroke_width=2 if accent else 1.5,
    )
    return VGroup(fond, contenu.move_to(fond))


def pastille(txt, couleur=PRIM, taille=24):
    """Pastille pleine : met en avant un nom ou un état."""
    t = etiquette(txt, taille=taille, couleur=PAPER)
    fond = RoundedRectangle(
        corner_radius=0.1,
        width=t.width + 0.5,
        height=t.height + 0.32,
        stroke_width=0,
        fill_color=couleur,
        fill_opacity=1.0,
    )
    fond.move_to(t.get_center())
    return VGroup(fond, t)


def barre(valeur, maximum, largeur=5.0, hauteur=0.26, couleur=PRIM):
    """Barre de mesure : le remplissage *dessine* la proportion.

    Le mouvement doit dire quelque chose, pas décorer.
    """
    fond = Rectangle(
        width=largeur, height=hauteur, stroke_width=1.0,
        stroke_color=LINE, fill_color=PAPER, fill_opacity=1.0,
    )
    part = max(0.0, min(1.0, valeur / maximum if maximum else 0.0))
    plein = Rectangle(
        width=max(largeur * part, 0.001), height=hauteur,
        stroke_width=0, fill_color=couleur, fill_opacity=1.0,
    )
    plein.align_to(fond, LEFT)
    plein.set_y(fond.get_y())
    return VGroup(fond, plein)


def tenir_dans_cadre(mobj, limite=6.4):
    """Réduit un objet qui dépasserait le cadre. On mesure, on ne devine pas."""
    if mobj.get_right()[0] > limite or mobj.get_left()[0] < -limite:
        mobj.scale_to_fit_width(2 * limite * 0.98)
    return mobj
