"""Diapos 7 à 10 : preuve F-001, avant / après, CI bloquante, l'imprévu Jit.

Trois couleurs : encre, bleu PRIM (démontré, corrigé), rouge ERR (danger).
"""
from manim import *  # noqa: F401,F403

from base import MaSlide
from theme import (
    ERR,
    GRAY,
    INK,
    LINE,
    PAPER,
    PRIM,
    TILE,
    bandeau,
    corps,
    donnee,
    etiquette,
    source,
    tenir_dans_cadre,
)


def boite(contenu, bord=LINE, fond=PAPER, marge=0.3, epaisseur=2):
    """Cadre fin à angles droits : plus sobre qu'une carte arrondie."""
    r = Rectangle(width=contenu.width + 2 * marge, height=contenu.height + 2 * marge,
                  stroke_color=bord, stroke_width=epaisseur,
                  fill_color=fond, fill_opacity=1)
    r.move_to(contenu)
    return VGroup(r, contenu)


class D07_Preuve(MaSlide):
    """Un jeton forgé, deux versions de l'application, deux réponses."""

    index, section, partie = 7, "La preuve", "preuves"

    def construct(self):
        tete = bandeau("Prouver F-001", "preuves")
        st = etiquette("Même jeton, deux versions", taille=22, couleur=GRAY)
        st.next_to(tete, DOWN, buff=0.3).align_to(tete, LEFT)
        self.add(tete, st)

        # --- Le jeton forgé, à gauche.
        jeton_txt = VGroup(
            etiquette("Jeton forgé", taille=22, couleur=GRAY),
            donnee('{"alg": "none"}', taille=26, couleur=INK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        jeton = boite(jeton_txt, bord=INK)
        jeton.move_to([-4.55, -0.55, 0])

        # --- Les deux versions, à droite, l'une au-dessus de l'autre.
        def cible(nom, version):
            c = VGroup(
                etiquette(nom, taille=22, couleur=GRAY),
                corps(version, taille=26, couleur=INK, weight=BOLD),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
            return boite(c, marge=0.26)

        origine = cible("Version d'origine", "jsonwebtoken 0.4.0")
        corrigee = cible("Version corrigée", "jsonwebtoken 9.0.3")
        for c in (origine, corrigee):
            c[0].stretch_to_fit_width(3.6)
            c[1].align_to(c[0], LEFT).shift(RIGHT * 0.26)
        origine.move_to([-0.6, 0.55, 0], aligned_edge=LEFT)
        corrigee.move_to([-0.6, -1.65, 0], aligned_edge=LEFT)

        self.play(FadeIn(jeton, shift=RIGHT * 0.2), run_time=0.5)
        self.play(FadeIn(origine), FadeIn(corrigee), run_time=0.5)
        self.pause(
            "Nous forgeons un jeton dont l'en-tête annonce « aucun algorithme » : "
            "autrement dit, un jeton sans signature. Nous l'envoyons à deux "
            "versions de l'application : l'origine, et la version corrigée."
        )

        def reponse(code, texte, couleur):
            r = VGroup(
                donnee(code, taille=34, couleur=couleur),
                corps(texte, taille=24, couleur=couleur),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
            return r

        rep1 = reponse("HTTP 200", "jeton accepté", ERR)
        rep1.next_to(origine, RIGHT, buff=0.45)
        rep2 = reponse("HTTP 401", "jeton refusé", PRIM)
        rep2.next_to(corrigee, RIGHT, buff=0.45)

        # Le jeton voyage : une copie part vers chaque cible.
        f1 = Arrow(jeton.get_right(), origine.get_left(), buff=0.12,
                   color=INK, stroke_width=4, max_tip_length_to_length_ratio=0.08)
        f2 = Arrow(jeton.get_right(), corrigee.get_left(), buff=0.12,
                   color=INK, stroke_width=4, max_tip_length_to_length_ratio=0.08)
        pastille = Square(side_length=0.22, stroke_width=0, fill_color=INK,
                          fill_opacity=1).move_to(jeton.get_right())

        self.play(GrowArrow(f1), run_time=0.5)
        self.play(MoveAlongPath(pastille, f1), run_time=0.6)
        self.remove(pastille)
        self.play(origine[0].animate.set_stroke(ERR, width=4), FadeIn(rep1, shift=LEFT * 0.15),
                  run_time=0.5)
        self.pause(
            "Version d'origine : HTTP 200. L'application accepte un jeton sans "
            "signature. C'est un contournement complet de l'authentification, "
            "démontré, pas supposé."
        )
        pastille.move_to(jeton.get_right())
        self.play(GrowArrow(f2), run_time=0.5)
        self.play(MoveAlongPath(pastille, f2), run_time=0.6)
        self.remove(pastille)
        self.play(corrigee[0].animate.set_stroke(PRIM, width=4),
                  FadeIn(rep2, shift=LEFT * 0.15), run_time=0.5)
        self.pause(
            "Le même jeton, envoyé à la version corrigée : 401, refusé. La "
            "correction est prouvée par la même expérience qui prouvait la faille."
        )

        src = source("preuve : reports/contre-audit/jwt-fonctionnel-*.json")
        self.play(FadeIn(src), run_time=0.3)
        self.pause(
            "Les deux réponses sont enregistrées dans le dépôt. Une preuve, pour "
            "nous, c'est ce qu'un tiers peut rejouer."
        )


class D08_AvantApres(MaSlide):
    """Les corrections réduisent le risque sans rien casser."""

    index, section, partie = 8, "Corrections", "preuves"

    def construct(self):
        tete = bandeau("Corriger sans casser", "preuves")
        self.add(tete)

        # --- Colonne gauche : 124 -> 105, à base constante.
        gauche_titre = etiquette("Scan Trivy, même base de vulnérabilités",
                                 taille=22, couleur=PRIM)
        LARG = 4.5

        def ligne(nom, val, coul):
            lab = corps(nom, taille=26, couleur=INK)
            bar = Rectangle(width=LARG * val / 124, height=0.5, stroke_width=0,
                            fill_color=coul, fill_opacity=1)
            num = donnee(str(val), taille=34, couleur=coul)
            lab.move_to([-6.0, 0, 0], aligned_edge=LEFT)
            bar.move_to([-4.6, 0, 0], aligned_edge=LEFT)
            num.next_to(bar, RIGHT, buff=0.2)
            return VGroup(lab, bar, num)

        avant = ligne("Avant", 124, INK)
        apres = ligne("Après", 105, PRIM)
        gauche = VGroup(gauche_titre, avant, apres).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
        gauche.next_to(tete, DOWN, buff=0.6).align_to(tete, LEFT)
        for l in (avant, apres):
            l[1].set_x(-4.6, direction=LEFT)
            l[2].next_to(l[1], RIGHT, buff=0.2)

        for l in (avant, apres):
            barre = l[1]
            self.play(FadeIn(l[0]), GrowFromEdge(barre, LEFT), FadeIn(l[2]),
                      run_time=0.6)
        delta = VGroup(
            donnee("−19", taille=40, couleur=PRIM),
            corps("détections · 0 ajoutée", taille=26, couleur=GRAY),
        ).arrange(RIGHT, buff=0.3)
        delta.next_to(gauche, DOWN, buff=0.4).align_to(tete, LEFT)
        self.play(FadeIn(delta, shift=UP * 0.1), run_time=0.5)
        self.pause(
            "Avant corrections, 124 détections ; après, 105. Dix-neuf de moins, "
            "toutes grâce aux corrections, et aucune nouvelle."
        )

        pourquoi = VGroup(
            Line(UP, DOWN, color=INK, stroke_width=4).set_height(0.42),
            corps("124, pas 98 : base Trivy mise à jour", taille=24, couleur=INK),
        ).arrange(RIGHT, buff=0.25)
        pourquoi.next_to(delta, DOWN, buff=0.4).align_to(tete, LEFT)
        if pourquoi.get_bottom()[1] < -2.75:
            pourquoi.shift(UP * (-2.75 - pourquoi.get_bottom()[1]))
        self.play(FadeIn(pourquoi), run_time=0.5)
        self.pause(
            "Pourquoi 124 et non les 98 du premier scan ? Parce que la base de "
            "vulnérabilités de Trivy a été mise à jour entre-temps. Nous avons "
            "rescanné l'image d'origine le même jour que la corrigée : comparer "
            "98 et 105 aurait mélangé deux effets."
        )

        # --- Colonne droite : la non-régression.
        droite = VGroup(etiquette("Non-régression", taille=22, couleur=PRIM))
        for val, leg in [("417 / 417", "tests serveur"),
                         ("545 / 545", "tests d'intégration API"),
                         ("0 erreur", "TypeScript et ESLint")]:
            droite.add(VGroup(donnee(val, taille=36, couleur=INK),
                              corps(leg, taille=23, couleur=GRAY)
                              ).arrange(DOWN, aligned_edge=LEFT, buff=0.04))
        droite.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        droite.move_to([2.6, 0, 0], aligned_edge=LEFT).align_to(gauche, UP)
        sep = Line(UP, DOWN, color=LINE, stroke_width=1.5).set_height(4.6)
        sep.move_to([2.15, droite.get_top()[1] - 2.3, 0])
        self.play(Create(sep), FadeIn(droite, lag_ratio=0.2, shift=UP * 0.1), run_time=0.9)
        note = corps("7 tests JWT inversés", taille=24, couleur=GRAY)
        note.next_to(droite, DOWN, buff=0.3).align_to(droite, LEFT)
        self.play(FadeIn(note), run_time=0.4)
        self.pause(
            "Une correction de sécurité qui casse l'application n'en est pas une. "
            "Les deux suites de tests passent intégralement. Une nuance, que nous "
            "disons plutôt que de la cacher : sept tests de Juice Shop vérifiaient "
            "que l'attaque JWT réussissait. Nous les avons inversés."
        )


class D09_CI(MaSlide):
    """Le contrôle préventif mis à l'épreuve : cas T06."""

    index, section, partie = 9, "CI bloquante", "preuves"

    def construct(self):
        tete = bandeau("La CI bloque-t-elle vraiment ?", "preuves")
        st = etiquette("Cas T06 · 6 novembre 2026", taille=22, couleur=GRAY)
        st.next_to(tete, DOWN, buff=0.3).align_to(tete, LEFT)
        self.add(tete, st)

        etapes = [
            ("Pull request", "faille réintroduite", INK, PAPER, INK),
            ("Audit Trivy", "1 CRITICAL", ERR, PAPER, ERR),
            ("Fusion", "par un admin", INK, PAPER, INK),
            ("HTTP 405", "refusée", PAPER, ERR, ERR),
        ]
        noeuds = VGroup()
        for nom, desc, coul_txt, fond, bord in etapes:
            c = VGroup(
                corps(nom, taille=28, couleur=coul_txt, weight=BOLD),
                corps(desc, taille=23, couleur=coul_txt if fond == ERR else GRAY,
                      line_spacing=0.85),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
            b = boite(c, bord=bord, fond=fond, marge=0.24)
            noeuds.add(b)
        hauteur = max(n.height for n in noeuds)
        for n in noeuds:
            n[0].stretch_to_fit_width(2.55).stretch_to_fit_height(hauteur)
            n[1].align_to(n[0], LEFT).shift(RIGHT * 0.24)
        noeuds.arrange(RIGHT, buff=0.62)
        noeuds.next_to(st, DOWN, buff=0.7).set_x(0.1)
        fleches = VGroup(*[
            Arrow(noeuds[i].get_right(), noeuds[i + 1].get_left(), buff=0.06,
                  color=GRAY, stroke_width=4, max_tip_length_to_length_ratio=0.3)
            for i in range(3)
        ])

        for i, n in enumerate(noeuds):
            anims = [FadeIn(n, shift=RIGHT * 0.15)]
            if i:
                anims.insert(0, GrowArrow(fleches[i - 1]))
            self.play(*anims, run_time=0.5)
            if i == 1:
                self.pause(
                    "Dire qu'une CI bloque ne suffit pas : nous l'avons éprouvée. "
                    "Une pull request réintroduit la version vulnérable de "
                    "jsonwebtoken. Le contrôle Audit Trivy échoue."
                )
        self.play(Indicate(noeuds[3], color=ERR, scale_factor=1.06), run_time=0.6)

        citation = donnee('"2 of 2 required status checks are failing."',
                          taille=24, couleur=INK)
        citation.next_to(noeuds, DOWN, buff=0.55).align_to(noeuds, LEFT)
        tenir_dans_cadre(citation, limite=6.2)
        self.play(FadeIn(citation), run_time=0.4)
        self.pause(
            "Un administrateur tente la fusion : GitHub répond 405, fusion refusée. "
            "Le contrôle n'est pas décoratif : il tient, même face à un "
            "administrateur."
        )

        limite = VGroup(
            Line(UP, DOWN, color=INK, stroke_width=4).set_height(0.42),
            corps("Limite : le propriétaire peut lever la protection.", taille=24, couleur=INK),
        ).arrange(RIGHT, buff=0.25)
        limite.next_to(citation, DOWN, buff=0.4).align_to(noeuds, LEFT)
        if limite.get_bottom()[1] < -2.75:
            limite.shift(UP * (-2.75 - limite.get_bottom()[1]))
        self.play(FadeIn(limite), run_time=0.5)
        self.pause(
            "Nous précisons la limite nous-mêmes : le propriétaire peut désactiver "
            "la protection. C'est pourquoi la gouvernance ne peut pas reposer "
            "uniquement sur l'outil."
        )


class D10_Jit(MaSlide):
    """La plateforme imposée a disparu : mesure, substitution, ligne rouge."""

    index, section, partie = 10, "Jit", "jit"

    def construct(self):
        tete = bandeau("L'imprévu : Jit a disparu", "jit")
        self.add(tete)

        # --- Frise horizontale de trois dates.
        dates = [
            ("19 mai 2026", "rachat par Torq"),
            ("4–5 nov. 2026", "DNS : introuvable"),
            ("11 déc. 2026", "TLS refusé"),
        ]
        rail = Line([-6.0, 0, 0], [6.0, 0, 0], color=LINE, stroke_width=3)
        rail.next_to(tete, DOWN, buff=0.45).set_x(0.1)
        jalons = VGroup()
        for i, (d, txt) in enumerate(dates):
            x = -6.0 + 0.1 + i * 4.4
            dernier = i == 2
            p = Circle(radius=0.12, stroke_color=ERR if dernier else INK, stroke_width=3,
                       fill_color=ERR if dernier else PAPER, fill_opacity=1)
            p.move_to([x, rail.get_y(), 0])
            t = VGroup(donnee(d, taille=23, couleur=ERR if dernier else INK),
                       corps(txt, taille=22, couleur=GRAY, line_spacing=0.8)
                       ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
            t.next_to(p, DOWN, buff=0.18).align_to(p, LEFT)
            jalons.add(VGroup(p, t))
        self.play(Create(rail), run_time=0.4)
        for j in jalons:
            self.play(FadeIn(j, shift=UP * 0.1), run_time=0.35)
        self.pause(
            "Le sujet imposait Jit. En cours de projet, la plateforme est devenue "
            "injoignable : rachetée par Torq en mai, ses sous-domaines ont disparu "
            "du DNS en novembre, et au 11 décembre le site refuse toujours la "
            "connexion. Mesures datées, script rejouable dans le dépôt."
        )

        # --- Ce que la substitution couvre, et ce qu'elle ne couvre pas.
        couvert = VGroup(etiquette("Plan Jit reproduit", taille=22, couleur=PRIM))
        for outil, role in [("Semgrep", "analyse statique"),
                            ("OSV-Scanner", "dépendances"),
                            ("Gitleaks", "secrets"),
                            ("KICS", "infrastructure")]:
            o = donnee(outil, taille=23, couleur=INK)
            r = corps(role, taille=22, couleur=GRAY)
            r.move_to(o.get_left() + RIGHT * 2.45, aligned_edge=LEFT)
            couvert.add(VGroup(o, r))
        couvert.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        manque = VGroup(etiquette("Non reproduit", taille=22, couleur=GRAY))
        for f in ["déduplication entre outils", "priorisation, backlog",
                  "PR de remédiation"]:
            manque.add(corps(f, taille=23, couleur=GRAY))
        manque.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        bas = VGroup(couvert, manque).arrange(RIGHT, buff=1.6, aligned_edge=UP)
        bas.next_to(jalons, DOWN, buff=0.4).align_to(tete, LEFT)
        self.play(FadeIn(couvert, lag_ratio=0.15), run_time=0.7)
        self.play(FadeIn(manque, lag_ratio=0.15), run_time=0.5)

        regle = VGroup(
            Line(UP, DOWN, color=PRIM, stroke_width=6).set_height(0.45),
            corps("Jamais présenté comme un résultat Jit.",
                  taille=26, couleur=INK, weight=BOLD),
        ).arrange(RIGHT, buff=0.25)
        regle.next_to(bas, DOWN, buff=0.3).align_to(tete, LEFT)
        tenir_dans_cadre(regle, limite=6.3)
        if regle.get_bottom()[1] < -2.75:
            regle.shift(UP * (-2.75 - regle.get_bottom()[1]))
        self.play(FadeIn(regle, shift=UP * 0.1), run_time=0.5)
        self.pause(
            "Nous avons reproduit le plan de Jit avec les outils open source qu'il "
            "orchestrait. Ce que la plateforme ajoutait, déduplication, "
            "priorisation, PR automatiques, nous ne l'avons pas, et nous le disons. "
            "Notre ligne rouge : jamais « Jit a trouvé ». La substitution a été "
            "validée à l'oral ; nous en demandons la trace écrite."
        )
