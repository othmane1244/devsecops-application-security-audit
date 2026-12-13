"""Diapos 14 à 19 : conformité, gouvernance, exceptions, décision, limites, clôture."""

from datetime import date
from manim import DOWN, LEFT, RIGHT, UP, FadeIn, VGroup, Write

from base import MaSlide
from theme import (
    ERR,
    GRAY,
    INK,
    LINE,
    PRIM,
    SEC,
    WARN,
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


class D14_Conformite(MaSlide):
    index, section = 14, "Conformité"

    def construct(self):
        t = titre("Relier les constats aux référentiels", taille=40, couleur=INK)
        t.to_edge(UP, buff=0.7)
        st = sous_titre("Exemple : F-002, la clé privée codée en dur", taille=26)
        st.next_to(t, DOWN, buff=0.24)
        self.add(t, st)

        lignes = [
            ("CWE", "CWE-321 — Use of Hard-coded Cryptographic Key"),
            ("OWASP 2021", "A02 — Cryptographic Failures"),
            ("ASVS 4.0.3", "V6.4.1 — gestion des secrets par un coffre"),
            ("ISO 27001", "A.8.28 — Codage sécurisé"),
            ("NIST SSDF", "PW.5.1 — pratiques de codage sécurisé"),
        ]
        bloc = VGroup()
        for ref, val in lignes:
            r = etiquette(ref, taille=22, couleur=PRIM)
            v = corps(val, taille=24, couleur=INK)
            r.move_to([-6.0, 0, 0], aligned_edge=LEFT)
            v.move_to([-3.4, 0, 0], aligned_edge=LEFT)
            ligne = VGroup(r, v)
            tenir_dans_cadre(ligne, limite=6.2)
            bloc.add(ligne)
        bloc.arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        encadre = carte(bloc, marge=0.32)
        encadre.next_to(st, DOWN, buff=0.45)

        self.play(FadeIn(encadre, shift=UP * 0.1), run_time=0.8)
        self.pause(
            "Un constat technique ne devient un constat de conformité que "
            "rattaché à un référentiel. Pour F-002 : une faiblesse CWE, une "
            "catégorie OWASP, une exigence ASVS, un contrôle ISO, une pratique "
            "NIST. Chaque identifiant a été vérifié dans la source officielle."
        )

        note = corps(
            "Chaque identifiant vérifié en source primaire. Là où aucune exigence\n"
            "ne correspond exactement, nous l'écrivons plutôt que de forcer.",
            taille=23, couleur=WARN, line_spacing=0.8,
        )
        note.next_to(encadre, DOWN, buff=0.4)
        if note.get_bottom()[1] < -3.0:
            note.shift(UP * (-3.0 - note.get_bottom()[1]))
        self.play(FadeIn(note), run_time=0.5)
        self.pause(
            "Précision d'honnêteté : aucune exigence ASVS n'interdit littéralement "
            "une clé « codée en dur ». La plus proche impose un coffre de secrets. "
            "Nous citons celle-là, et nous disons pourquoi."
        )


class D15_Gouvernance(MaSlide):
    index, section = 15, "Gouvernance"

    def construct(self):
        t = titre("Du contrôle technique à la gouvernance", taille=38, couleur=INK)
        t.to_edge(UP, buff=0.7)
        self.add(t)

        paires = [
            ("CI bloquante", "Contrôle préventif", SEC),
            ("Exceptions datées", "Risque accepté, tracé", WARN),
            ("SBOM", "Transparence de la chaîne", PRIM),
            ("Décision de livraison", "Go / no-go argumenté", ERR),
        ]
        bloc = VGroup()
        for tech, gouv, coul in paires:
            a = corps(tech, taille=25, couleur=INK)
            fl = donnee("→", taille=26, couleur=coul)
            b = corps(gouv, taille=25, couleur=coul)
            a.move_to([-5.6, 0, 0], aligned_edge=LEFT)
            fl.move_to([-1.0, 0, 0], aligned_edge=LEFT)
            b.move_to([0.1, 0, 0], aligned_edge=LEFT)
            bloc.add(VGroup(a, fl, b))
        bloc.arrange(DOWN, buff=0.34, aligned_edge=LEFT)
        encadre = carte(bloc, marge=0.36)
        encadre.next_to(t, DOWN, buff=0.6)

        for ligne in bloc:
            self.play(FadeIn(ligne, shift=RIGHT * 0.1), run_time=0.3)
        self.add(encadre)
        self.pause(
            "Chaque élément technique du projet répond à une fonction de "
            "gouvernance. La CI est un contrôle préventif. Les exceptions datées "
            "sont la trace d'un risque accepté, avec un responsable. Le SBOM est "
            "la transparence de la chaîne d'approvisionnement."
        )


class D16_Exceptions(MaSlide):
    index, section = 16, "Exceptions"

    def construct(self):
        t = titre("Accepter un risque, pas l'ignorer", taille=42, couleur=INK)
        t.to_edge(UP, buff=0.75)
        self.add(t)

        gros = donnee("28", taille=84, couleur=WARN)
        leg = corps("exceptions, chacune avec motif, périmètre et échéance",
                    taille=26, couleur=INK)
        bloc = VGroup(gros, leg).arrange(DOWN, buff=0.2)
        bloc.next_to(t, DOWN, buff=0.5)

        self.play(FadeIn(gros, scale=0.9), run_time=0.5)
        self.play(Write(leg), run_time=0.6)
        self.pause(
            "Vingt-huit vulnérabilités restent dans la ligne de base de la CI. "
            "Les ignorer serait une faute ; les accepter sans trace aussi. "
            "Chacune porte un motif, un périmètre précis et une date de fin."
        )

        ech = donnee("Échéance : 31 décembre 2026", taille=30, couleur=ERR)
        ech.next_to(bloc, DOWN, buff=0.5)
        self.play(Write(ech), run_time=0.6)
        self.pause(
            "Toutes expirent le 31 décembre. Passé cette date, la CI échoue de "
            "nouveau et chaque exception doit être revue : corrigée, ou prolongée "
            "avec un motif. Une exception sans date est un oubli déguisé."
        )

        # Le délai est calculé au rendu : écrit en dur, il serait faux le jour
        # de la soutenance. Source de l'échéance : .trivyignore.yaml du fork.
        reste = (date(2026, 12, 31) - date.today()).days
        if reste > 0:
            delai = f"Dans {reste} jour{'s' if reste > 1 else ''}."
        elif reste == 0:
            delai = "C'est aujourd'hui."
        else:
            delai = "Échéance dépassée : les exceptions sont expirées."
        note = corps(
            f"{delai} C'est volontaire : une exception doit redevenir\n"
            "une décision, pas se transformer en silence permanent.",
            taille=24, couleur=GRAY, line_spacing=0.8,
        )
        note.next_to(ech, DOWN, buff=0.42)
        if note.get_bottom()[1] < -3.0:
            note.shift(UP * (-3.0 - note.get_bottom()[1]))
        self.play(FadeIn(note), run_time=0.5)
        self.pause(
            "L'échéance tombe dans vingt jours. C'est le mécanisme même : "
            "obliger l'équipe à rouvrir le dossier plutôt qu'à l'oublier."
        )


class D17_Decision(MaSlide):
    index, section = 17, "Décision"

    def construct(self):
        t = titre("La décision de livraison", taille=46, couleur=INK)
        t.to_edge(UP, buff=0.75)
        self.add(t)

        c1 = carte(
            VGroup(
                etiquette("Exposition réelle", taille=23, couleur=GRAY),
                corps("Livraison bloquée", taille=30, couleur=ERR),
                corps("Injections SQL non authentifiées,\n"
                      "eval, MarsDB sans correctif", taille=21,
                      couleur=GRAY, line_spacing=0.8),
            ).arrange(DOWN, buff=0.16),
            marge=0.32,
        )
        c2 = carte(
            VGroup(
                etiquette("Cible d'entraînement isolée", taille=23, couleur=GRAY),
                corps("Sous conditions", taille=30, couleur=SEC),
                corps("Exécution locale, clé fournie,\n"
                      "revue des exceptions", taille=21,
                      couleur=GRAY, line_spacing=0.8),
            ).arrange(DOWN, buff=0.16),
            marge=0.32,
        )
        c1, c2 = egaliser(c1, c2)
        duo = VGroup(c1, c2).arrange(RIGHT, buff=0.7, aligned_edge=UP)
        duo.next_to(t, DOWN, buff=0.55)

        self.play(FadeIn(c1, shift=RIGHT * 0.12), run_time=0.5)
        self.play(FadeIn(c2, shift=LEFT * 0.12), run_time=0.5)
        self.pause(
            "Notre verdict dépend du contexte, et c'est volontaire. En exposition "
            "réelle : livraison bloquée. Comme cible d'entraînement isolée : "
            "acceptable sous conditions."
        )

        cle = corps(
            "Ce verdict est structurel, pas provisoire : corriger toutes les failles\n"
            "de Juice Shop, c'est cesser d'être Juice Shop.",
            taille=26, couleur=PRIM, line_spacing=0.8,
        )
        cle.next_to(duo, DOWN, buff=0.5)
        if cle.get_bottom()[1] < -3.0:
            cle.shift(UP * (-3.0 - cle.get_bottom()[1]))
        self.play(Write(cle), run_time=0.9)
        self.pause(
            "C'est la réponse à la question que le jury va poser : pourquoi "
            "conclure « non livrable » sur une application vulnérable par "
            "conception ? Parce que le verdict est structurel. Les failles ne sont "
            "pas des défauts à corriger : ce sont ses exercices."
        )


class D18_Limites(MaSlide):
    index, section = 18, "Limites"

    def construct(self):
        t = titre("Ce que nous n'avons pas fait", taille=44, couleur=INK)
        t.to_edge(UP, buff=0.75)
        self.add(t)

        limites = [
            "Jit n'a jamais été connecté : la plateforme est inaccessible.",
            "Une seule application auditée, non plusieurs.",
            "L'état d'exécution n'est pas établi pour toutes les détections.",
            "Les règles exactes qu'appliquait Jit restent inconnues.",
        ]
        bloc = VGroup()
        for txt in limites:
            puce = donnee("—", taille=24, couleur=ERR)
            c = corps(txt, taille=25, couleur=INK)
            ligne = VGroup(puce, c).arrange(RIGHT, buff=0.3)
            tenir_dans_cadre(ligne, limite=6.2)
            bloc.add(ligne)
        bloc.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        encadre = carte(bloc, marge=0.36)
        encadre.next_to(t, DOWN, buff=0.6)

        for ligne in bloc:
            self.play(FadeIn(ligne, shift=RIGHT * 0.08), run_time=0.3)
        self.add(encadre)
        self.pause(
            "Énoncer ses limites fait partie de l'audit. Jit n'a jamais été "
            "connecté. Une seule application. Et pour plusieurs détections, nous "
            "écrivons « mécanisme non confirmé » plutôt que de conclure."
        )

        fin = corps(
            "Une limite déclarée vaut mieux qu'une conclusion fabriquée.",
            taille=27, couleur=PRIM,
        )
        fin.next_to(encadre, DOWN, buff=0.45)
        if fin.get_bottom()[1] < -3.0:
            fin.shift(UP * (-3.0 - fin.get_bottom()[1]))
        self.play(Write(fin), run_time=0.8)
        self.pause(
            "C'est le principe que nous avons suivi du début à la fin. Un audit "
            "qui cache ses angles morts n'est pas un audit."
        )


class D19_Cloture(MaSlide):
    index, section = 19, "Clôture"

    def construct(self):
        t = titre("Ce que nous retenons", taille=46, couleur=INK)
        t.to_edge(UP, buff=0.8)
        self.add(t)

        points = [
            ("01", "Un scanner signale, il ne prouve pas.", PRIM),
            ("02", "Un contrôle qu'on n'a pas mis à l'épreuve\nn'est pas un contrôle.", SEC),
            ("03", "Une exception sans échéance\nest un risque oublié.", WARN),
            ("04", "La décision se juge au contexte,\npas au nombre d'alertes.", ERR),
        ]
        bloc = VGroup()
        for num, txt, coul in points:
            n = donnee(num, taille=26, couleur=coul)
            c = corps(txt, taille=25, couleur=INK, line_spacing=0.8)
            ligne = VGroup(n, c).arrange(RIGHT, buff=0.4, aligned_edge=UP)
            bloc.add(ligne)
        bloc.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        bloc.next_to(t, DOWN, buff=0.6)

        for ligne in bloc:
            self.play(FadeIn(ligne, shift=UP * 0.1), run_time=0.4)
        self.pause(
            "Quatre idées à retenir. Un scanner signale mais ne prouve pas. Un "
            "contrôle non éprouvé n'est pas un contrôle. Une exception sans "
            "échéance est un risque oublié. Et la décision se juge au contexte."
        )

        merci = titre("Merci", taille=40, couleur=PRIM)
        q = corps("Vos questions", taille=28, couleur=GRAY)
        fin = VGroup(merci, q).arrange(DOWN, buff=0.18)
        fin.next_to(bloc, DOWN, buff=0.5)
        if fin.get_bottom()[1] < -3.0:
            fin.shift(UP * (-3.0 - fin.get_bottom()[1]))
        self.play(FadeIn(fin, shift=UP * 0.1), run_time=0.6)
        self.pause(
            "Merci de votre attention. Nous sommes prêts pour vos questions, et "
            "chaque chiffre que nous avons cité renvoie à un fichier du dépôt."
        )
