"""Classe de base des diapos : fond, trame, pied de page, points d'arrêt."""
from manim import config
from manim_slides import Slide

from theme import PAPER, pied, trame

# Fond clair, projetable en salle éclairée.
config.background_color = PAPER


class MaSlide(Slide):
    """Socle commun à toutes les diapos.

    Chaque sous-classe fixe `index` (numéro de page) et `section` (repère
    affiché en bas à gauche). La page de garde met `sans_pied = True`.
    """

    index: int = 0           # numéro de page (0 = pas de pied)
    section: str = ""        # repère affiché en bas à gauche
    sans_pied: bool = False  # la page de garde n'affiche pas de pied
    partie: str = ""         # clé de PARTIES : colore le pied de page
    total: int = 15          # nombre de diapos, pour « NN / TT »
    skip_reversing = True

    def setup(self) -> None:
        super().setup()
        self.camera.background_color = PAPER
        self.chrome = [trame()]
        if self.index and not self.sans_pied:
            self.chrome.append(
                pied(self.index, self.section, total=self.total, partie=self.partie)
            )
        self.add(*self.chrome)

    def pause(self, notes: str = "") -> None:
        """Point d'arrêt : l'orateur passe d'un clic.

        `notes` est ce qu'il faut dire. Le mode présentateur l'affiche sur
        l'écran de contrôle, et l'export HTML avec la touche S. Sans elles,
        aucun appui le jour de la soutenance.

        Le court temps d'arrêt avant la coupure sert à deux choses : la diapo
        se fige sur son état final plutôt que sur la dernière image d'une
        animation, et la vérification par capture d'image montre bien ce que
        le jury verra.
        """
        self.wait(0.35)
        self.next_slide(notes=notes)
