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

# Trois couleurs, pas une de plus :
#   INK (et ses gris)  : le texte, la structure ;
#   PRIM, bleu profond : le projet, ce qui est démontré ou corrigé ;
#   ERR, rouge         : le danger, ce qui est bloqué. Rien d'autre.
PRIM = ManimColor("#0015A8")    # bleu (12,6:1 sur blanc)
ERR = ManimColor("#B8180A")     # rouge (7,0:1)
SEC = PRIM                      # anciens noms : le succès est dit en bleu
WARN = INK                      # une réserve se dit en noir, pas en orange

# Les quatre parties : un numéro et un nom, même couleur partout.
PARTIES = {
    "demarche": ("01", "Démarche"),
    "preuves": ("02", "Preuves et corrections"),
    "jit": ("03", "L'imprévu Jit"),
    "gouvernance": ("04", "Conformité et décision"),
}

def teinte(couleur, force=0.10):
    """Mélange la couleur avec du blanc : force=0.10 donne un fond pâle."""
    return ManimColor.from_rgb(
        tuple(1 - force * (1 - c) for c in couleur.to_rgb())
    )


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


def pied(index, section, total=15, partie=""):
    """Pied de page : « 02  PREUVES ET CORRECTIONS » à gauche, numéro de
    page à droite. Le jury sait toujours où il en est."""
    groupe = VGroup()
    if partie:
        num, nom = PARTIES[partie]
        gauche = VGroup(
            donnee(num, taille=22, couleur=PRIM),
            etiquette(nom, taille=22, couleur=GRAY),
        ).arrange(RIGHT, buff=0.25)
    else:
        gauche = etiquette(section, taille=22, couleur=GRAY)
    droite = donnee("{:02d} / {:02d}".format(index, total), taille=22, couleur=INK)
    gauche.to_edge(DOWN, buff=0.28).to_edge(LEFT, buff=0.7)
    droite.to_edge(DOWN, buff=0.28).to_edge(RIGHT, buff=0.7)
    ligne = filet(largeur=12.6).next_to(gauche, UP, buff=0.16)
    ligne.set_x(0)
    groupe.add(ligne, gauche, droite)
    return groupe


def bandeau(titre_txt, partie="", taille=44):
    """En-tête : un trait bleu court, le surtitre en petites capitales, puis
    le titre. Calé en haut à gauche, toujours au même endroit."""
    t = titre(titre_txt, taille=taille, couleur=INK)
    if partie:
        num, nom = PARTIES[partie]
        trait = Line(LEFT * 0.3, RIGHT * 0.3, color=PRIM, stroke_width=6)
        sur = VGroup(trait, etiquette(nom, taille=22, couleur=PRIM)).arrange(RIGHT, buff=0.2)
        groupe = VGroup(sur, t).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
    else:
        groupe = VGroup(t)
    groupe.to_corner(UP + LEFT, buff=0.62).shift(RIGHT * 0.1)
    return groupe


def source(txt, y=-2.62):
    """Ligne de preuve, en bas de diapo : le fichier du dépôt qui fonde le
    chiffre. Grise, discrète, mais toujours là."""
    s = etiquette(txt, taille=22, couleur=GRAY)
    tenir_dans_cadre(s, limite=6.1)
    s.move_to([0, y, 0]).to_edge(LEFT, buff=0.8)
    return s


def chiffre_cle(valeur, legende, couleur=PRIM, taille=96, largeur_leg=3.6):
    """Un grand chiffre et sa légende dessous : la donnée d'abord."""
    v = donnee(valeur, taille=taille, couleur=couleur)
    l = corps(legende, taille=24, couleur=GRAY, line_spacing=0.85)
    if l.width > largeur_leg:
        l.scale_to_fit_width(largeur_leg)
    return VGroup(v, l).arrange(DOWN, aligned_edge=LEFT, buff=0.12)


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
    """Réduit un objet trop LARGE pour le cadre ; ne l'agrandit jamais.

    L'ancienne version testait la position plutôt que la largeur : un texte
    court collé à la marge gauche était alors agrandi à toute la largeur.
    """
    maxi = 2 * limite * 0.98
    if mobj.width > maxi:
        gauche = mobj.get_left()
        mobj.scale_to_fit_width(maxi)
        mobj.move_to(gauche, aligned_edge=LEFT)
    return mobj
