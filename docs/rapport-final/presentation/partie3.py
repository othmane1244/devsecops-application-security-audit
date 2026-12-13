"""Diapos 11 à 15 : conformité, gouvernance et exceptions, décision, limites,
clôture.

Trois couleurs : encre, bleu PRIM (démontré, corrigé), rouge ERR (danger).
"""
from datetime import date

from manim import *  # noqa: F401,F403

from base import MaSlide
from theme import (
    ERR,
    GRAY,
    INK,
    LINE,
    PAPER,
    PRIM,
    bandeau,
    corps,
    donnee,
    etiquette,
    source,
    tenir_dans_cadre,
    titre,
)


def puce(couleur, texte):
    """Petit carré plein, aligné sur la première ligne du texte."""
    carre = Square(side_length=0.11, stroke_width=0, fill_color=couleur,
                   fill_opacity=1)
    g = VGroup(carre, texte).arrange(RIGHT, buff=0.22, aligned_edge=UP)
    carre.shift(DOWN * 0.11)
    return g


def trait_v(couleur=INK, hauteur=0.8, epaisseur=5):
    return Line(UP, DOWN, color=couleur, stroke_width=epaisseur).set_height(hauteur)


class D11_Conformite(MaSlide):
    """Un constat technique devient un constat de conformité une fois rattaché."""

    index, section, partie = 11, "Conformité", "gouvernance"

    def construct(self):
        tete = bandeau("Relier les constats aux référentiels", "gouvernance", taille=40)
        st = etiquette("Exemple : F-002", taille=22, couleur=GRAY)
        st.next_to(tete, DOWN, buff=0.3).align_to(tete, LEFT)
        self.add(tete, st)

        # --- Le constat, à gauche.
        c = VGroup(
            donnee("F-002", taille=40, couleur=INK),
            corps("Clé privée\ncodée en dur", taille=28, couleur=INK, weight=BOLD,
                  line_spacing=0.85),
            etiquette("Critique", taille=22, couleur=ERR),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        cadre = Rectangle(width=c.width + 0.6, height=c.height + 0.6,
                          stroke_color=INK, stroke_width=3, fill_color=PAPER,
                          fill_opacity=1)
        constat = VGroup(cadre.move_to(c), c)
        constat.move_to([-4.6, -0.55, 0])

        # --- Les référentiels, à droite, reliés au constat.
        refs = [
            ("CWE", "CWE-321", "clé codée en dur"),
            ("OWASP", "A02:2021", "défaillances crypto."),
            ("ASVS", "V6.4.1", "coffre de secrets"),
            ("ISO 27001", "A.8.28", "codage sécurisé"),
            ("DNSSI", "CRYPTO-MES-GESTCLE", "gestion des clés"),
        ]
        lignes = VGroup()
        for ref, ident, sens in refs:
            l = VGroup(
                etiquette(ref, taille=24, couleur=GRAY),
                donnee(ident, taille=26, couleur=PRIM),
                corps(sens, taille=22, couleur=INK),
            )
            l[0].move_to([-1.3, 0, 0], aligned_edge=LEFT)
            l[1].move_to([1.2, 0, 0], aligned_edge=LEFT)
            l[2].next_to(l[1], RIGHT, buff=0.3)
            lignes.add(l)
        lignes.arrange(DOWN, aligned_edge=LEFT, buff=0.36)
        lignes.move_to([-1.3, constat.get_y(), 0], aligned_edge=LEFT)
        for l in lignes:
            l[1].set_x(1.2, direction=LEFT)
            l[2].set_opacity(0)
        if lignes.get_right()[0] > 6.3:
            lignes.scale_to_fit_width(6.3 + 1.3).set_x(-1.3, direction=LEFT)
        liens = VGroup(*[
            Line(constat.get_right(), l[0].get_left() + LEFT * 0.12,
                 color=LINE, stroke_width=2)
            for l in lignes
        ])

        self.play(FadeIn(constat, shift=RIGHT * 0.15), run_time=0.5)
        for lien, l in zip(liens, lignes):
            self.play(Create(lien), FadeIn(l, shift=RIGHT * 0.1), run_time=0.35)
        self.pause(
            "Un constat technique ne devient un constat de conformité qu'une fois "
            "rattaché à un référentiel. Pour F-002 : une faiblesse CWE, une "
            "catégorie OWASP, une exigence ASVS, un contrôle ISO 27001, et la règle "
            "DNSSI sur la gestion des clés. Chaque identifiant a été vérifié dans "
            "sa source officielle."
        )
        src = source("docs/conformite.md")
        self.play(FadeIn(src), run_time=0.3)
        self.pause(
            "Le tableau complet, constat par constat, est dans la matrice de "
            "conformité du dépôt, avec le cadre marocain : loi 05-20, décret "
            "2-21-406 et DNSSI."
        )


class D12_Gouvernance(MaSlide):
    """Chaque outil sert une fonction de gouvernance ; le risque accepté est daté."""

    index, section, partie = 12, "Gouvernance", "gouvernance"

    def construct(self):
        tete = bandeau("Du contrôle à la gouvernance", "gouvernance", taille=42)
        self.add(tete)

        paires = [
            ("CI bloquante", "contrôle préventif"),
            ("SBOM, 733 composants", "transparence de la chaîne"),
            ("Exceptions datées", "risque accepté, tracé"),
            ("Décision de livraison", "go / no-go argumenté"),
        ]
        rangs = VGroup()
        for tech, gouv in paires:
            a = corps(tech, taille=27, couleur=INK, weight=BOLD)
            f = Arrow(LEFT * 0.4, RIGHT * 0.4, buff=0, color=PRIM, stroke_width=4,
                      max_tip_length_to_length_ratio=0.3)
            b = corps(gouv, taille=26, couleur=PRIM)
            a.move_to([-6.0, 0, 0], aligned_edge=LEFT)
            f.move_to([-1.75, 0, 0])
            b.move_to([-1.15, 0, 0], aligned_edge=LEFT)
            trait = Line([-6.0, 0, 0], [2.0, 0, 0], color=LINE, stroke_width=1)
            trait.next_to(VGroup(a, b), DOWN, buff=0.18).set_x(-2.0)
            rangs.add(VGroup(a, f, b, trait))
        rangs.arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        rangs.next_to(tete, DOWN, buff=0.75).align_to(tete, LEFT)
        for r in rangs:
            r[1].set_x(-1.75 + (rangs.get_left()[0] + 6.0))
        for r in rangs:
            self.play(FadeIn(r[0]), GrowArrow(r[1]), FadeIn(r[2]), Create(r[3]),
                      run_time=0.4)
        self.pause(
            "Chaque élément technique du projet répond à une fonction de "
            "gouvernance. La CI est un contrôle préventif. Le SBOM, 733 composants, "
            "rend la chaîne d'approvisionnement transparente. Les exceptions datées "
            "sont la trace d'un risque accepté. Et la décision de livraison est "
            "argumentée."
        )

        # --- À droite : les 28 exceptions et leur échéance.
        reste = (date(2026, 12, 31) - date.today()).days
        if reste > 1:
            delai = f"dans {reste} jours"
        elif reste == 1:
            delai = "demain"
        elif reste == 0:
            delai = "aujourd'hui"
        else:
            delai = "échéance dépassée"
        bloc = VGroup(
            donnee("28", taille=130, couleur=INK),
            corps("exceptions datées", taille=26, couleur=GRAY),
            VGroup(trait_v(ERR, 0.75),
                   VGroup(donnee("31/12/2026", taille=28, couleur=ERR),
                          corps(delai, taille=23, couleur=ERR)
                          ).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
                   ).arrange(RIGHT, buff=0.22),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        bloc.move_to([3.0, 0, 0], aligned_edge=LEFT).align_to(rangs, UP)
        sep = Line(UP, DOWN, color=LINE, stroke_width=1.5).set_height(bloc.height)
        sep.move_to([2.55, bloc.get_y(), 0])
        self.play(Create(sep), FadeIn(bloc[0], shift=UP * 0.1), FadeIn(bloc[1]),
                  run_time=0.6)
        self.play(FadeIn(bloc[2], shift=UP * 0.1), run_time=0.4)
        self.pause(
            "Vingt-huit vulnérabilités restent acceptées dans la ligne de base de la "
            "CI. Chacune porte un motif, un périmètre et une échéance : le 31 "
            "décembre. Passé cette date, la CI échoue de nouveau et chaque "
            "exception redevient une décision. Une exception sans date est un "
            "oubli déguisé."
        )


class D13_Decision(MaSlide):
    """Le verdict dépend du contexte d'exposition."""

    index, section, partie = 13, "Décision", "gouvernance"

    def construct(self):
        tete = bandeau("La décision de livraison", "gouvernance")
        self.add(tete)

        def colonne(contexte, verdict, plein, couleur, points):
            v_t = corps(verdict, taille=30, couleur=PAPER if plein else couleur,
                        weight=BOLD)
            v_f = Rectangle(width=5.7, height=v_t.height + 0.42, stroke_color=couleur,
                            stroke_width=3, fill_color=couleur if plein else PAPER,
                            fill_opacity=1)
            v_t.move_to(v_f).align_to(v_f, LEFT).shift(RIGHT * 0.28)
            liste = VGroup(*[
                puce(couleur, corps(p, taille=26, couleur=INK))
                for p in points
            ]).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
            return VGroup(
                etiquette(contexte, taille=22, couleur=GRAY),
                VGroup(v_f, v_t),
                liste,
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)

        gauche = colonne(
            "Exposition réelle", "Livraison bloquée", True, ERR,
            ["Failles critiques sans authentification",
             "Aucun correctif possible"],
        )
        droite = colonne(
            "Cible d'entraînement isolée", "Acceptée sous conditions", False, PRIM,
            ["Exécution isolée",
             "Clé fournie par fichier",
             "Revue avant le 31/12/2026"],
        )
        duo = VGroup(gauche, droite).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        duo.next_to(tete, DOWN, buff=0.5).align_to(tete, LEFT)
        if duo.width > 12.6:
            duo.scale_to_fit_width(12.6).align_to(tete, LEFT)

        self.play(FadeIn(gauche, shift=UP * 0.12), run_time=0.6)
        self.pause(
            "Notre verdict dépend du contexte, et c'est voulu. En exposition "
            "réelle : livraison bloquée. Des défauts critiques sont atteignables "
            "sans authentification, et n'ont pas de correctif : ils font partie de "
            "l'application."
        )
        self.play(FadeIn(droite, shift=UP * 0.12), run_time=0.6)
        self.pause(
            "Comme cible d'entraînement isolée : acceptée, sous trois conditions "
            "vérifiables. Exécution isolée, clé fournie par fichier, et revue de "
            "body-parser et des exceptions avant le 31 décembre."
        )

        verdict = VGroup(
            trait_v(INK, 0.45),
            corps("Verdict structurel, pas provisoire.", taille=26, couleur=INK, weight=BOLD),
        ).arrange(RIGHT, buff=0.25)
        verdict.next_to(duo, DOWN, buff=0.45).align_to(tete, LEFT)
        if verdict.get_bottom()[1] < -2.75:
            verdict.shift(UP * (-2.75 - verdict.get_bottom()[1]))
        self.play(FadeIn(verdict), run_time=0.5)
        self.pause(
            "C'est notre réponse à la question qu'on peut nous poser : pourquoi "
            "conclure « non livrable » sur une application vulnérable par "
            "conception ? Parce que ses failles ne sont pas des défauts : ce sont "
            "ses exercices."
        )


class D14_Limites(MaSlide):
    """Les réserves de l'audit, énoncées par l'équipe elle-même."""

    index, section, partie = 14, "Limites", "gouvernance"

    def construct(self):
        tete = bandeau("Ce que nous n'avons pas fait", "gouvernance")
        self.add(tete)

        limites = [
            ("Jit", "jamais connecté"),
            ("Intrusion", "limitée au JWT"),
            ("Périmètre", "organisation, journaux, incidents"),
            ("Indépendance", "notre propre fork"),
            ("Qualification", "sous le niveau DGSSI"),
        ]
        rangs = VGroup()
        for cle, txt in limites:
            k = etiquette(cle, taille=22, couleur=ERR)
            v = corps(txt, taille=28, couleur=INK)
            k.move_to([-6.0, 0, 0], aligned_edge=LEFT)
            v.move_to([-3.4, 0, 0], aligned_edge=LEFT)
            trait = Line([-6.0, 0, 0], [6.2, 0, 0], color=LINE, stroke_width=1)
            trait.next_to(VGroup(k, v), DOWN, buff=0.16).set_x(0.1)
            rangs.add(VGroup(k, v, trait))
        rangs.arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        rangs.next_to(tete, DOWN, buff=0.55).align_to(tete, LEFT)
        for r in rangs:
            r[1].set_x(rangs.get_left()[0] + 2.6, direction=LEFT)
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rangs],
                              lag_ratio=0.2), run_time=1.4)
        self.pause(
            "Énoncer ses limites fait partie de l'audit. Jit n'a jamais été "
            "connecté. Les tests d'intrusion se limitent à l'authentification. "
            "Plusieurs domaines ne sont pas couverts. Nous auditons notre propre "
            "fork, et nous ne sommes pas des auditeurs qualifiés au sens de la DGSSI."
        )

        maxime = VGroup(
            trait_v(PRIM, 0.6, 7),
            corps("Une limite déclarée vaut mieux qu'une conclusion fabriquée.",
                  taille=30, couleur=PRIM, weight=BOLD),
        ).arrange(RIGHT, buff=0.3)
        tenir_dans_cadre(maxime, limite=6.3)
        maxime.next_to(rangs, DOWN, buff=0.45).align_to(tete, LEFT)
        if maxime.get_bottom()[1] < -2.75:
            maxime.shift(UP * (-2.75 - maxime.get_bottom()[1]))
        self.play(FadeIn(maxime, shift=UP * 0.1), run_time=0.5)
        self.pause(
            "C'est le principe que nous avons suivi du début à la fin : un audit "
            "qui cache ses angles morts n'est pas un audit."
        )


class D15_Cloture(MaSlide):
    """Quatre idées à retenir, puis les questions."""

    index, section, partie = 15, "Clôture", "gouvernance"

    def construct(self):
        tete = bandeau("Ce que nous retenons", "gouvernance")
        self.add(tete)

        idees = [
            "Un scanner signale,\nil ne prouve pas.",
            "Un contrôle jamais éprouvé\nn'est pas un contrôle.",
            "Une exception sans échéance\nest un risque oublié.",
            "La décision se juge au contexte,\npas au nombre d'alertes.",
        ]
        cases = VGroup()
        for i, txt in enumerate(idees):
            cases.add(VGroup(
                donnee(f"0{i + 1}", taille=34, couleur=PRIM),
                corps(txt, taille=28, couleur=INK, line_spacing=0.85),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.12))
        cases.arrange_in_grid(rows=2, cols=2, buff=(1.0, 0.5),
                              col_alignments="ll", row_alignments="uu")
        cases.next_to(tete, DOWN, buff=0.5).align_to(tete, LEFT)
        for c in cases:
            self.play(FadeIn(c, shift=UP * 0.12), run_time=0.4)
        self.pause(
            "Quatre idées à retenir. Un scanner signale mais ne prouve pas. Un "
            "contrôle qu'on n'a pas mis à l'épreuve n'est pas un contrôle. Une "
            "exception sans échéance est un risque oublié. Et une décision de "
            "livraison se juge au contexte, pas au nombre d'alertes."
        )

        merci = VGroup(
            titre("Merci", taille=44, couleur=PRIM),
            corps("Vos questions ?", taille=30, couleur=GRAY),
        ).arrange(RIGHT, buff=0.5, aligned_edge=DOWN)
        tenir_dans_cadre(merci, limite=6.3)
        filet_m = Line([-6.0, 0, 0], [6.2, 0, 0], color=PRIM, stroke_width=3)
        filet_m.next_to(cases, DOWN, buff=0.45).set_x(0.1)
        merci.next_to(filet_m, DOWN, buff=0.25).align_to(tete, LEFT)
        if merci.get_bottom()[1] < -2.75:
            VGroup(filet_m, merci).shift(UP * (-2.75 - merci.get_bottom()[1]))
        self.play(Create(filet_m), FadeIn(merci, shift=UP * 0.1), run_time=0.7)
        self.pause(
            "Merci de votre attention. Nous sommes prêts pour vos questions ; "
            "chaque chiffre que nous avons cité renvoie à un fichier du dépôt."
        )
