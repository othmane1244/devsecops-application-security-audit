"""Diapos 8 à 13 : preuve F-001, corrections, non-régression, CI bloquante, Jit."""
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Circle,
    FadeIn,
    FadeOut,
    Transform,
    VGroup,
    Write,
)

from base import MaSlide
from theme import (
    ERR,
    GRAY,
    INK,
    LINE,
    PRIM,
    SEC,
    WARN,
    barre,
    carte,
    corps,
    egaliser,
    donnee,
    etiquette,
    filet,
    pastille,
    sous_titre,
    tenir_dans_cadre,
    titre,
)


class D08_Preuve(MaSlide):
    index, section = 8, "La preuve"

    def construct(self):
        t = titre("Prouver F-001", taille=46, couleur=INK).to_edge(UP, buff=0.75)
        st = sous_titre("Un jeton forgé, deux versions, deux réponses", taille=27)
        st.next_to(t, DOWN, buff=0.26)
        self.add(t, st)

        # Le mouvement raconte l'expérience : même jeton, deux cibles.
        jeton = carte(
            VGroup(
                etiquette("Jeton forgé", taille=22, couleur=GRAY),
                donnee('{ "alg": "none" }', taille=25, couleur=ERR),
            ).arrange(DOWN, buff=0.14),
            marge=0.28,
        )
        jeton.next_to(st, DOWN, buff=0.5)

        self.play(FadeIn(jeton, shift=UP * 0.12), run_time=0.5)
        self.pause(
            "Nous forgeons un jeton dont l'en-tête annonce « aucun algorithme » : "
            "autrement dit, un jeton sans signature valide."
        )

        avant = VGroup(
            etiquette("Version d'origine", taille=23, couleur=GRAY),
            donnee("HTTP 200", taille=40, couleur=ERR),
            corps("Le jeton est accepté", taille=24, couleur=INK),
        ).arrange(DOWN, buff=0.16)
        apres = VGroup(
            etiquette("Version corrigée", taille=23, couleur=GRAY),
            donnee("HTTP 401", taille=40, couleur=SEC),
            corps("Le jeton est refusé", taille=24, couleur=INK),
        ).arrange(DOWN, buff=0.16)

        ca, cb = egaliser(carte(avant, marge=0.34), carte(apres, marge=0.34))
        duo = VGroup(ca, cb).arrange(RIGHT, buff=1.0, aligned_edge=UP)
        duo.next_to(jeton, DOWN, buff=0.55)

        self.play(FadeIn(ca, shift=UP * 0.1), run_time=0.5)
        self.pause(
            "Envoyé à la version d'origine : HTTP 200. L'application l'accepte. "
            "C'est un contournement d'authentification, démontré, pas supposé."
        )
        self.play(FadeIn(cb, shift=UP * 0.1), run_time=0.5)
        self.pause(
            "Le même jeton, envoyé à la version corrigée : 401. "
            "La correction est prouvée par la même expérience qui prouvait la faille."
        )

        src = etiquette(
            "preuve : reports/contre-audit/jwt-fonctionnel-origine.json et -corrige.json",
            taille=22, couleur=GRAY,
        )
        tenir_dans_cadre(src, limite=5.9)
        src.next_to(duo, DOWN, buff=0.45)
        if src.get_bottom()[1] < -3.0:
            src.shift(UP * (-3.0 - src.get_bottom()[1]))
        self.play(FadeIn(src), run_time=0.4)
        self.pause(
            "Les deux réponses sont enregistrées dans le dépôt. C'est ce que nous "
            "appelons une preuve : rejouable par un tiers."
        )


class D09_Corrections(MaSlide):
    index, section = 9, "Corrections"

    def construct(self):
        t = titre("Avant / après, à périmètre constant", taille=42, couleur=INK)
        t.to_edge(UP, buff=0.75)
        st = sous_titre("Même image de base, même base de vulnérabilités", taille=27)
        st.next_to(t, DOWN, buff=0.26)
        self.add(t, st)

        maxi = 124
        avant_b = barre(124, maxi, largeur=6.4, hauteur=0.42, couleur=WARN)
        apres_b = barre(105, maxi, largeur=6.4, hauteur=0.42, couleur=SEC)

        l1 = VGroup(
            etiquette("Avant", taille=23, couleur=GRAY), avant_b,
            donnee("124", taille=30, couleur=INK),
        ).arrange(RIGHT, buff=0.4)
        l2 = VGroup(
            etiquette("Après", taille=23, couleur=GRAY), apres_b,
            donnee("105", taille=30, couleur=INK),
        ).arrange(RIGHT, buff=0.4)
        bloc = VGroup(l1, l2).arrange(DOWN, buff=0.5, aligned_edge=LEFT)
        bloc.next_to(st, DOWN, buff=0.6)

        self.add(bloc)
        for b in (avant_b, apres_b):
            plein = b[1]
            cible = plein.copy()
            plein.stretch_to_fit_width(0.001)
            plein.align_to(b[0], LEFT)
            self.play(Transform(plein, cible), run_time=0.5)
        self.pause(
            "124 détections avant corrections, 105 après, sur la même base. "
            "Dix-neuf détections supprimées."
        )

        detail = corps(
            "19 supprimées, toutes par les corrections.  0 ajoutée.",
            taille=27, couleur=SEC,
        )
        detail.next_to(bloc, DOWN, buff=0.5)
        self.play(Write(detail), run_time=0.6)
        self.pause(
            "Le point important : aucune détection nouvelle. Corriger n'a rien cassé "
            "ni rien introduit."
        )

        avert = corps(
            "Pourquoi 124 et non 98 ? La base Trivy a changé entre le 20 octobre\n"
            "et le 4 novembre. Comparer 98 et 105 serait malhonnête.",
            taille=24, couleur=WARN, line_spacing=0.8,
        )
        avert.next_to(detail, DOWN, buff=0.4)
        if avert.get_bottom()[1] < -3.0:
            avert.shift(UP * (-3.0 - avert.get_bottom()[1]))
        self.play(FadeIn(avert), run_time=0.6)
        self.pause(
            "Nous avons rescanné l'image d'origine le même jour que la corrigée. "
            "Sans cette précaution, nous aurions annoncé une baisse de 98 à 105, "
            "qui aurait mélangé l'effet des corrections et celui de la base."
        )


class D10_NonRegression(MaSlide):
    index, section = 10, "Non-régression"

    def construct(self):
        t = titre("Corriger sans casser", taille=46, couleur=INK).to_edge(UP, buff=0.75)
        self.add(t)

        tests = [
            ("Tests serveur", "417 / 417", SEC),
            ("Tests d'intégration API", "545 / 545", SEC),
            ("TypeScript et ESLint", "aucune erreur", SEC),
        ]
        bloc = VGroup()
        for nom, val, coul in tests:
            n = corps(nom, taille=27, couleur=INK)
            v = donnee(val, taille=30, couleur=coul)
            n.move_to([-4.6, 0, 0], aligned_edge=LEFT)
            v.move_to([2.2, 0, 0], aligned_edge=LEFT)
            bloc.add(VGroup(n, v))
        bloc.arrange(DOWN, buff=0.38, aligned_edge=LEFT)
        encadre = carte(bloc, marge=0.4)
        encadre.next_to(t, DOWN, buff=0.7)

        self.play(FadeIn(encadre, shift=UP * 0.1), run_time=0.7)
        self.pause(
            "Une correction de sécurité qui casse l'application n'est pas une "
            "correction. Les deux suites de tests passent intégralement."
        )

        nuance = corps(
            "Sept tests ont été inversés : ils attendaient que l'attaque JWT\n"
            "réussisse. C'est l'effet voulu — et nous le disons.",
            taille=25, couleur=WARN, line_spacing=0.8,
        )
        nuance.next_to(encadre, DOWN, buff=0.5)
        if nuance.get_bottom()[1] < -3.0:
            nuance.shift(UP * (-3.0 - nuance.get_bottom()[1]))
        self.play(FadeIn(nuance), run_time=0.6)
        self.pause(
            "Nous signalons une nuance plutôt que de la masquer : sept tests de "
            "Juice Shop vérifiaient que les attaques JWT fonctionnaient, puisque "
            "ce sont des défis pédagogiques. Les corriger les fait échouer : "
            "nous les avons inversés et nous l'écrivons."
        )


class D11_CIBloquante(MaSlide):
    index, section = 11, "CI bloquante"

    def construct(self):
        t = titre("Le contrôle bloque-t-il vraiment ?", taille=42, couleur=INK)
        t.to_edge(UP, buff=0.75)
        st = sous_titre("Cas T06 : réintroduire volontairement une dépendance vulnérable",
                        taille=26)
        st.next_to(t, DOWN, buff=0.26)
        self.add(t, st)

        etapes = [
            ("1", "Une PR rétablit\njsonwebtoken 0.4.0", INK),
            ("2", "Audit Trivy échoue\n6 alertes, 1 CRITICAL", WARN),
            ("3", "Fusion tentée\npar un administrateur", INK),
            ("4", "HTTP 405\nFusion refusée", ERR),
        ]
        cartes = VGroup()
        for num, txt, coul in etapes:
            n = donnee(num, taille=24, couleur=coul)
            c = corps(txt, taille=22, couleur=INK, line_spacing=0.8)
            cartes.add(carte(VGroup(n, c).arrange(DOWN, buff=0.14), marge=0.26))
        cartes.arrange(RIGHT, buff=0.26)
        cartes.scale_to_fit_width(12.5)
        cartes.next_to(st, DOWN, buff=0.6)

        for c in cartes:
            self.play(FadeIn(c, shift=UP * 0.1), run_time=0.4)
        self.pause(
            "Affirmer qu'une CI bloque ne suffit pas : nous l'avons mis à "
            "l'épreuve. Une pull request réintroduit une dépendance vulnérable "
            "connue, et un administrateur tente de la fusionner."
        )

        verdict = donnee('HTTP 405 — "2 of 2 required status checks are failing."',
                         taille=25, couleur=ERR)
        verdict.next_to(cartes, DOWN, buff=0.55)
        tenir_dans_cadre(verdict)
        self.play(Write(verdict), run_time=0.8)
        self.pause(
            "GitHub refuse la fusion, même à un administrateur. Le contrôle n'est "
            "pas décoratif : c'est un contrôle préventif qui tient."
        )

        lim = corps(
            "Limite assumée : le propriétaire du dépôt pourrait désactiver\n"
            "la protection. Un contrôle technique ne remplace pas une règle.",
            taille=23, couleur=GRAY, line_spacing=0.8,
        )
        lim.next_to(verdict, DOWN, buff=0.38)
        if lim.get_bottom()[1] < -3.0:
            lim.shift(UP * (-3.0 - lim.get_bottom()[1]))
        self.play(FadeIn(lim), run_time=0.5)
        self.pause(
            "Nous précisons la limite nous-mêmes : le propriétaire peut lever la "
            "protection. C'est pourquoi la gouvernance ne peut pas reposer "
            "uniquement sur l'outil."
        )


class D12_JitImprevu(MaSlide):
    index, section = 12, "Jit"

    def construct(self):
        t = titre("L'imprévu : Jit a disparu", taille=46, couleur=INK)
        t.to_edge(UP, buff=0.75)
        self.add(t)

        faits = [
            ("19 mai 2026", "Torq annonce le rachat de Jit", INK),
            ("4–5 nov. 2026", "Sous-domaines en NXDOMAIN", WARN),
            ("11 déc. 2026", "Mesure refaite : toujours inaccessible", ERR),
        ]
        bloc = VGroup()
        for date, txt, coul in faits:
            d = donnee(date, taille=24, couleur=coul)
            c = corps(txt, taille=25, couleur=INK)
            d.move_to([-5.7, 0, 0], aligned_edge=LEFT)
            c.move_to([-2.5, 0, 0], aligned_edge=LEFT)
            bloc.add(VGroup(d, c))
        bloc.arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        encadre = carte(bloc, marge=0.34)
        encadre.next_to(t, DOWN, buff=0.6)

        self.play(FadeIn(encadre, shift=UP * 0.1), run_time=0.7)
        self.pause(
            "Le sujet imposait Jit. En cours de projet, la plateforme est devenue "
            "injoignable : ses sous-domaines n'existent plus dans le DNS. Torq "
            "l'avait rachetée en mai."
        )

        preuve = corps(
            "Vérifié avec un résolveur public : ce n'est pas notre réseau.\n"
            "Script rejouable : scripts/check-jit.ps1",
            taille=24, couleur=GRAY, line_spacing=0.8,
        )
        preuve.next_to(encadre, DOWN, buff=0.42)
        self.play(FadeIn(preuve), run_time=0.5)
        self.pause(
            "Nous avons contre-vérifié avec le résolveur de Cloudflare, pour "
            "écarter un filtrage de l'école. Et nous avons écrit un script, pour "
            "que la mesure soit rejouable et datée plutôt que racontée."
        )

        regle = corps(
            "Nous ne présentons aucun résultat comme un résultat Jit.",
            taille=27, couleur=ERR,
        )
        regle.next_to(preuve, DOWN, buff=0.42)
        if regle.get_bottom()[1] < -3.0:
            regle.shift(UP * (-3.0 - regle.get_bottom()[1]))
        self.play(Write(regle), run_time=0.7)
        self.pause(
            "C'est notre ligne rouge. Nous avons reproduit les contrôles du plan "
            "Jit avec les outils open source qu'il orchestrait, et nous le disons "
            "ainsi — jamais « Jit a trouvé »."
        )


class D13_Substitution(MaSlide):
    index, section = 13, "Substitution"

    def construct(self):
        t = titre("Ce que la substitution couvre", taille=44, couleur=INK)
        t.to_edge(UP, buff=0.75)
        self.add(t)

        couvert = VGroup(
            etiquette("Reproduit", taille=23, couleur=SEC),
            corps("Semgrep — analyse statique", taille=23, couleur=INK),
            corps("OSV-Scanner — dépendances", taille=23, couleur=INK),
            corps("Gitleaks — secrets", taille=23, couleur=INK),
            corps("KICS — infrastructure", taille=23, couleur=INK),
            corps("Trivy — Dockerfile", taille=23, couleur=INK),
        ).arrange(DOWN, buff=0.16, aligned_edge=LEFT)

        absent = VGroup(
            etiquette("Non reproduit", taille=23, couleur=ERR),
            corps("Backlog centralisé", taille=23, couleur=GRAY),
            corps("Déduplication entre outils", taille=23, couleur=GRAY),
            corps("Priorisation des constats", taille=23, couleur=GRAY),
            corps("Graphe de contexte", taille=23, couleur=GRAY),
            corps("PR de remédiation", taille=23, couleur=GRAY),
        ).arrange(DOWN, buff=0.16, aligned_edge=LEFT)

        duo = VGroup(*egaliser(carte(couvert, marge=0.32), carte(absent, marge=0.32)))
        duo.arrange(RIGHT, buff=0.7, aligned_edge=UP)
        duo.next_to(t, DOWN, buff=0.55)

        self.play(FadeIn(duo[0], shift=RIGHT * 0.12), run_time=0.5)
        self.pause(
            "À gauche, les cinq contrôles du plan « Minimal Viable Security » de "
            "Jit, que nous avons reproduits avec les outils qu'il orchestrait."
        )
        self.play(FadeIn(duo[1], shift=LEFT * 0.12), run_time=0.5)
        self.pause(
            "À droite, ce que nous n'avons pas : les fonctions propres à la "
            "plateforme. Nous préférons énoncer ce manque plutôt que de laisser "
            "croire à une équivalence."
        )

        note = corps(
            "Substitution validée oralement par l'encadrant le 6 novembre 2026.\n"
            "Trace écrite demandée — [À JOINDRE PAR L'ÉQUIPE]",
            taille=24, couleur=WARN, line_spacing=0.8,
        )
        note.next_to(duo, DOWN, buff=0.45)
        if note.get_bottom()[1] < -3.0:
            note.shift(UP * (-3.0 - note.get_bottom()[1]))
        self.play(FadeIn(note), run_time=0.5)
        self.pause(
            "La substitution a été validée à l'oral par notre encadrant. Nous en "
            "demandons une trace écrite, parce qu'un critère de validité qui "
            "repose sur un souvenir n'est pas vérifiable."
        )
