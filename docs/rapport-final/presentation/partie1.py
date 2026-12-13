"""Diapos 1 à 7 : garde, sommaire, sujet, méthode, scan initial, triage, constats."""
from pathlib import Path

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UL,
    UP,
    UR,
    Create,
    FadeIn,
    GrowFromCenter,
    GrowFromEdge,
    ImageMobject,
    LaggedStart,
    Line,
    Transform,
    VGroup,
    Write,
    config,
)

from base import MaSlide
from theme import (
    ERR,
    MIN_TEXT,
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
    pastille_personne,
    sous_titre,
    surtitre,
    egaliser_largeur,
    tenir_dans_cadre,
    titre,
)

ASSETS = Path(__file__).parent / "assets"


class D01_Garde(MaSlide):
    """Page de garde : établissements, titre, auteurs, encadrant, filière."""

    index, section, sans_pied = 1, "Garde", True

    def construct(self):
        larg = config.frame_width

        # --- En-tête : les deux établissements, séparés par un filet.
        # Les deux logos n'ont pas le meme rapport : on egalise la marge
        # laterale et on aligne leurs centres, sinon l'un touche le bord.
        MARGE, HAUT = 0.42, 0.34
        ensa = ImageMobject(str(ASSETS / "ensa-logo.png"))
        ensa.scale_to_fit_height(0.88)
        usms = ImageMobject(str(ASSETS / "usms-logo.png"))
        usms.scale_to_fit_height(1.16)
        ensa.to_corner(UL, buff=MARGE).shift(DOWN * HAUT)
        usms.to_corner(UR, buff=MARGE).shift(DOWN * HAUT)
        usms.match_y(ensa)
        # Le filet se place SOUS le plus bas des deux logos : a hauteur fixe,
        # il traversait le logo ENSA (defaut vu a l'image, pas dans le code).
        bas_logos = min(ensa.get_bottom()[1], usms.get_bottom()[1])
        trait_haut = Line(
            LEFT * (larg / 2 - 0.45), RIGHT * (larg / 2 - 0.45),
            color=LINE, stroke_width=2,
        ).move_to([0, bas_logos - 0.18, 0])
        self.play(
            FadeIn(ensa, shift=DOWN * 0.15),
            FadeIn(usms, shift=DOWN * 0.15),
            Create(trait_haut),
            run_time=0.9,
        )

        # --- Le module, puis le titre sur deux lignes.
        sur = surtitre("Compliance et gouvernance")
        sur.shift(UP * 1.88)
        l1 = titre("Audit des applications", taille=48, couleur=INK)
        l2 = titre("modernes avec Trivy et Jit", taille=48, couleur=INK)
        l1.next_to(sur, DOWN, buff=0.38)
        l2.next_to(l1, DOWN, buff=0.16)
        for m in (l1, l2):
            tenir_dans_cadre(m, limite=6.1)
        self.play(FadeIn(sur, shift=DOWN * 0.1), run_time=0.4)
        self.play(Write(l1), Write(l2), run_time=1.1)

        # --- La promesse, soulignée d'un trait bleu : c'est le fil du travail.
        phrase = corps(
            "Une décision de livraison fondée sur des preuves reproductibles.",
            taille=27, couleur=INK,
        )
        phrase.next_to(l2, DOWN, buff=0.26)
        tenir_dans_cadre(phrase, limite=6.1)
        souligne = Line(
            phrase.get_corner(DOWN + LEFT), phrase.get_corner(DOWN + RIGHT),
            color=PRIM, stroke_width=5,
        ).shift(DOWN * 0.11)
        self.play(FadeIn(phrase, shift=UP * 0.12), run_time=0.5)
        self.play(GrowFromCenter(souligne), run_time=0.45)

        # --- Auteurs et encadrant, en deux colonnes comme la maquette.
        gauche = VGroup(
            surtitre("Réalisé par"),
            VGroup(
                pastille_personne("YA", "AIT KARROUM Youssef", True),
                pastille_personne("OA", "ALIOUALI Othmane", True),
            ).arrange(RIGHT, buff=0.3),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        droite = VGroup(
            surtitre("Encadré par"),
            pastille_personne("??", "[À REMPLACER : encadrant]"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        gens = VGroup(gauche, droite).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
        # On vise une largeur confortable, pas la largeur maximale : une page
        # de garde qui touche les deux marges se lit comme un debordement.
        if gens.width > larg - 2.0:
            gens.scale_to_fit_width(larg - 2.0)
        gens.next_to(souligne, DOWN, buff=0.62)
        self.play(FadeIn(gauche[0]), FadeIn(droite[0]), run_time=0.3)
        self.play(
            LaggedStart(
                FadeIn(gauche[1], shift=UP * 0.15),
                FadeIn(droite[1], shift=UP * 0.15),
                lag_ratio=0.25,
            ),
            run_time=0.9,
        )

        # --- Pied : filière et année, sous un filet bleu.
        base = Line(
            LEFT * (larg / 2 - 0.45), RIGHT * (larg / 2 - 0.45),
            color=PRIM, stroke_width=4,
        ).to_edge(DOWN, buff=0.72)
        # Le filet se cale a distance fixe du bloc des personnes : sinon un
        # grand vide s'installe entre les deux (mesure : 125 px avant).
        ECART = 0.95
        cible = gens.get_bottom()[1] - ECART
        base.shift(UP * (cible - base.get_top()[1]))
        if base.get_bottom()[1] < -3.25:
            base.shift(UP * (-3.25 - base.get_bottom()[1]))
        filiere = donnee("IA et Cybersécurité", taille=MIN_TEXT, couleur=GRAY)
        filiere.next_to(base, DOWN, buff=0.14).align_to(base, LEFT)
        annee = donnee("Année universitaire 2026/2027", taille=MIN_TEXT, couleur=GRAY)
        annee.next_to(base, DOWN, buff=0.14).align_to(base, RIGHT)
        if filiere.get_right()[0] > annee.get_left()[0] - 0.4:
            for t in (filiere, annee):
                t.scale(0.88)
            filiere.align_to(base, LEFT)
            annee.align_to(base, RIGHT)
        self.play(Create(base), FadeIn(filiere), FadeIn(annee), run_time=0.8)

        self.pause(
            "Bonjour. Nous présentons l'audit de sécurité d'une application "
            "conteneurisée moderne, avec Trivy et le plan Jit. Le fil conducteur : "
            "une décision de livraison que le jury peut vérifier lui-même, parce que "
            "chaque chiffre renvoie à un rapport présent dans le dépôt."
        )


class D02_Sommaire(MaSlide):
    index, section = 2, "Sommaire"

    def construct(self):
        t = titre("Sommaire", taille=46, couleur=INK).to_edge(UP, buff=0.75)
        self.add(t)

        lignes = [
            ("01", "Le sujet et la cible", "Juice Shop v20.3.0, figée par digest", "03"),
            ("02", "Méthode d'audit", "Détecter, prouver, corriger, décider", "04"),
            ("03", "Le scan initial", "98 détections, toutes triées à la main", "05"),
            ("04", "Détecté n'est pas exploitable", "Le cœur du travail de triage", "06"),
            ("05", "Les trois constats prouvés", "F-001, F-002, F-003", "07"),
            ("06", "Les corrections", "Contre-audit et non-régression", "09"),
            ("07", "La CI bloquante", "Une fusion réellement refusée", "11"),
            ("08", "Jit : l'imprévu", "Plateforme inaccessible, substitution", "13"),
            ("09", "Conformité et gouvernance", "CWE, OWASP, ISO 27001, NIST SSDF", "15"),
            ("10", "La décision", "Non livrable : un verdict structurel", "17"),
        ]

        groupe = VGroup()
        for num, titre_l, precision, page in lignes:
            n = donnee(num, taille=24, couleur=PRIM)
            ti = corps(titre_l, taille=26, couleur=INK)
            pr = corps(precision, taille=22, couleur=GRAY)
            pg = donnee(page, taille=22, couleur=GRAY)
            # Colonnes alignées : positions fixes, pas d'empilement approximatif.
            n.move_to([-6.1, 0, 0], aligned_edge=LEFT)
            ti.move_to([-5.4, 0, 0], aligned_edge=LEFT)
            pr.move_to([-0.4, 0, 0], aligned_edge=LEFT)
            pg.move_to([6.15, 0, 0], aligned_edge=RIGHT)
            ligne = VGroup(n, ti, pr, pg)
            trait = filet(largeur=12.4, couleur=LINE, epaisseur=0.8)
            trait.next_to(ligne, DOWN, buff=0.12)
            groupe.add(VGroup(ligne, trait))

        groupe.arrange(DOWN, buff=0.1, aligned_edge=LEFT)
        groupe.next_to(t, DOWN, buff=0.35)
        # Mesurer plutôt que deviner : le pied de page occupe le bas du cadre,
        # la liste doit s'arrêter nettement au-dessus.
        PLANCHER = -2.95
        if groupe.get_bottom()[1] < PLANCHER:
            hauteur_dispo = groupe.get_top()[1] - PLANCHER
            groupe.scale_to_fit_height(hauteur_dispo)
            groupe.next_to(t, DOWN, buff=0.35)

        self.play(FadeIn(groupe, lag_ratio=0.06, shift=UP * 0.08), run_time=1.2)
        self.pause(
            "Dix sections. Nous insistons sur trois moments : le triage, qui "
            "distingue une détection d'un risque réel ; la CI, qui prouve que le "
            "contrôle bloque vraiment ; et la conformité, qui relie tout cela aux "
            "référentiels du module."
        )


class D03_Sujet(MaSlide):
    index, section = 3, "Le sujet"

    def construct(self):
        t = titre("La cible auditée", taille=46, couleur=INK).to_edge(UP, buff=0.75)
        st = sous_titre(
            "Une application volontairement vulnérable, figée pour être reproductible.",
            taille=27,
        )
        st.next_to(t, DOWN, buff=0.28)
        self.add(t, st)

        faits = [
            ("Application", "OWASP Juice Shop v20.3.0", PRIM),
            ("Image", "bkimminich/juice-shop", INK),
            ("Digest", "sha256:cea5a4af4aac…", GRAY),
            ("Trivy", "0.76.0, épinglé par digest", INK),
            ("Exécution", "127.0.0.1 uniquement, jamais exposée", SEC),
        ]
        bloc = VGroup()
        for cle, val, coul in faits:
            k = etiquette(cle, taille=22, couleur=GRAY)
            v = donnee(val, taille=25, couleur=coul)
            k.move_to([-5.6, 0, 0], aligned_edge=LEFT)
            v.move_to([-2.9, 0, 0], aligned_edge=LEFT)
            bloc.add(VGroup(k, v))
        bloc.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        encadre = carte(bloc)
        encadre.next_to(st, DOWN, buff=0.5)

        self.play(FadeIn(encadre, shift=UP * 0.1), run_time=0.8)
        self.pause(
            "Juice Shop est une application d'entraînement de l'OWASP, "
            "délibérément vulnérable. Deux précautions : la version est figée par "
            "digest, donc nos résultats sont rejouables ; et elle n'a jamais écouté "
            "ailleurs que sur la boucle locale."
        )

        note = corps(
            "Auditer une application vulnérable par conception change la question :\n"
            "non pas « reste-t-il des failles ? », mais « lesquelles sont prouvées,\n"
            "lesquelles sont corrigeables, et que décide-t-on ? »",
            taille=25, couleur=WARN,
        )
        note.next_to(encadre, DOWN, buff=0.45)
        # Garde-fou : la note ne doit pas chevaucher le pied de page.
        if note.get_bottom()[1] < -3.0:
            note.shift(UP * (-3.0 - note.get_bottom()[1]))
        self.play(FadeIn(note), run_time=0.6)
        self.pause(
            "C'est le point que nous voulons faire comprendre d'emblée : sur une "
            "telle cible, compter les alertes n'a aucun sens. Ce qui compte, c'est "
            "ce qu'on prouve et ce qu'on décide."
        )


class D04_Methode(MaSlide):
    index, section = 4, "Méthode"

    def construct(self):
        t = titre("Quatre étapes, une règle", taille=46, couleur=INK).to_edge(UP, buff=0.75)
        self.add(t)

        etapes = [
            ("01", "Détecter", "Trivy : image, dépendances,\nsecrets, configurations", PRIM),
            ("02", "Prouver", "Lire le code, suivre l'appel,\nforger un jeton", PRIM),
            ("03", "Corriger", "Puis contre-auditer\net rejouer les tests", SEC),
            ("04", "Décider", "Critères fixés avant\nles scans", WARN),
        ]
        cartes = VGroup()
        for num, nom, desc, coul in etapes:
            n = donnee(num, taille=26, couleur=coul)
            no = corps(nom, taille=30, couleur=INK)
            de = corps(desc, taille=22, couleur=GRAY, line_spacing=0.8)
            inner = VGroup(n, no, de).arrange(DOWN, buff=0.18)
            cartes.add(carte(inner, marge=0.3))
        cartes.arrange(RIGHT, buff=0.3)
        cartes.scale_to_fit_width(12.4)
        cartes.next_to(t, DOWN, buff=0.7)

        for i, c in enumerate(cartes):
            self.play(FadeIn(c, shift=UP * 0.12), run_time=0.35)
        self.pause(
            "Notre méthode tient en quatre temps. Le deuxième est celui que les "
            "outils ne font pas à notre place : prouver. Un scanner signale, il ne "
            "démontre pas."
        )

        regle = corps(
            "La règle qui gouverne tout : une sévérité élevée ne prouve pas "
            "l'exposition.",
            taille=27, couleur=ERR,
        )
        regle.next_to(cartes, DOWN, buff=0.6)
        src = etiquette(
            "plan d'action, politique de priorité — annexe-criteres-livraison.md",
            taille=22, couleur=GRAY,
        )
        tenir_dans_cadre(src, limite=5.9)
        src.next_to(regle, DOWN, buff=0.22)
        if src.get_bottom()[1] < -3.0:
            VGroup(regle, src).shift(UP * (-3.0 - src.get_bottom()[1]))

        self.play(Write(regle), run_time=0.7)
        self.play(FadeIn(src), run_time=0.4)
        self.pause(
            "Cette phrase vient de notre plan d'action, écrit avant les scans. "
            "Elle nous interdit de présenter une alerte CRITICAL comme une preuve "
            "de vulnérabilité exploitable."
        )


class D05_ScanInitial(MaSlide):
    index, section = 5, "Scan initial"

    def construct(self):
        t = titre("Le scan initial", taille=46, couleur=INK).to_edge(UP, buff=0.75)
        st = sous_titre("20 octobre 2026 — 98 détections, toutes triées à la main", taille=27)
        st.next_to(t, DOWN, buff=0.26)
        self.add(t, st)

        # Les barres *dessinent* la répartition : le mouvement porte la mesure.
        donnees = [("CRITICAL", 11, ERR), ("HIGH", 27, WARN),
                   ("MEDIUM", 49, PRIM), ("LOW", 11, GRAY)]
        maxi = 49
        lignes, barres = VGroup(), []
        for nom, val, coul in donnees:
            lab = etiquette(nom, taille=22, couleur=coul)
            b = barre(val, maxi, largeur=5.6, hauteur=0.3, couleur=coul)
            num = donnee(str(val), taille=26, couleur=INK)
            lab.move_to([-5.9, 0, 0], aligned_edge=LEFT)
            b.move_to([-3.3, 0, 0], aligned_edge=LEFT)
            num.move_to([3.1, 0, 0], aligned_edge=LEFT)
            lignes.add(VGroup(lab, b, num))
            barres.append(b)
        lignes.arrange(DOWN, buff=0.42, aligned_edge=LEFT)
        lignes.next_to(st, DOWN, buff=0.6)

        self.add(lignes)
        # Chaque barre se remplit depuis la gauche : on voit la proportion naître.
        for b in barres:
            plein = b[1]
            cible = plein.copy()
            plein.stretch_to_fit_width(0.001)
            plein.align_to(b[0], LEFT)
            self.play(Transform(plein, cible), run_time=0.35)
        self.pause(
            "98 détections au premier scan : 11 critiques, 27 élevées, 49 moyennes, "
            "11 faibles. Nous les avons toutes examinées une par une — c'est ce "
            "travail, et non le chiffre, qui fait l'audit."
        )

        tot = donnee("98 détections  ·  rapport : reports/trivy-image-initial.json",
                     taille=24, couleur=GRAY)
        tot.next_to(lignes, DOWN, buff=0.5)
        if tot.get_bottom()[1] < -3.0:
            tot.shift(UP * (-3.0 - tot.get_bottom()[1]))
        self.play(FadeIn(tot), run_time=0.5)
        self.pause(
            "Le rapport brut est dans le dépôt : vous pouvez recompter. Nous avons "
            "nous-mêmes revérifié ce total depuis le JSON."
        )


class D06_Triage(MaSlide):
    index, section = 6, "Triage"

    def construct(self):
        t = titre("Détecté n'est pas exploitable", taille=44, couleur=INK)
        t.to_edge(UP, buff=0.75)
        self.add(t)

        gauche = VGroup(
            etiquette("Ce que dit Trivy", taille=23, couleur=GRAY),
            donnee("CVE-2026-xxxxx", taille=26, couleur=ERR),
            corps("Sévérité CRITICAL", taille=24, couleur=INK),
            corps("Le paquet vulnérable\nest présent", taille=23, couleur=GRAY,
                  line_spacing=0.8),
        ).arrange(DOWN, buff=0.2)

        droite = VGroup(
            etiquette("Ce que nous vérifions", taille=23, couleur=GRAY),
            corps("La fonction est-elle appelée ?", taille=24, couleur=INK),
            corps("L'entrée est-elle contrôlée\npar un utilisateur ?", taille=23,
                  couleur=INK, line_spacing=0.8),
            corps("Les conditions de l'avis\nsont-elles réunies ?", taille=23,
                  couleur=INK, line_spacing=0.8),
        ).arrange(DOWN, buff=0.2)

        c1, c2 = egaliser(carte(gauche, marge=0.32), carte(droite, marge=0.32))
        duo = VGroup(c1, c2).arrange(RIGHT, buff=0.75, aligned_edge=UP)
        duo.next_to(t, DOWN, buff=0.55)

        self.play(FadeIn(c1, shift=RIGHT * 0.15), run_time=0.5)
        self.pause(
            "À gauche, ce qu'un scanner produit : un identifiant, une sévérité, "
            "la présence d'un paquet."
        )
        self.play(FadeIn(c2, shift=LEFT * 0.15), run_time=0.5)
        self.pause(
            "À droite, les trois questions que nous posons à chaque détection. "
            "Y répondre demande de lire le code, pas de relire le rapport."
        )

        res = corps(
            "Résultat : 3 constats démontrés, et des risques documentés "
            "comme conditionnels.",
            taille=26, couleur=SEC,
        )
        res.next_to(duo, DOWN, buff=0.5)
        if res.get_bottom()[1] < -3.0:
            res.shift(UP * (-3.0 - res.get_bottom()[1]))
        self.play(Write(res), run_time=0.7)
        self.pause(
            "Sur 98 détections, trois seulement sont des constats que nous "
            "démontrons. Les autres sont documentées avec leurs limites, "
            "honnêtement : « mécanisme non confirmé » quand c'est le cas."
        )


class D07_Constats(MaSlide):
    index, section = 7, "Constats"

    def construct(self):
        t = titre("Trois constats prouvés", taille=46, couleur=INK).to_edge(UP, buff=0.75)
        st = sous_titre("Tous les trois sur la chaîne d'authentification JWT", taille=27)
        st.next_to(t, DOWN, buff=0.26)
        self.add(t, st)

        constats = [
            ("F-001", "Confusion d'algorithmes",
             "Aucune liste d'algorithmes autorisés :\nun jeton « alg: none » passe"),
            ("F-002", "Clé privée codée en dur",
             "La clé de signature est publique\ndans le dépôt amont depuis des années"),
            ("F-003", "Jetons sans expiration",
             "Aucun « expiresIn » :\nun jeton volé reste valide"),
        ]
        bloc = VGroup()
        for ref, nom, desc in constats:
            r = donnee(ref, taille=28, couleur=ERR)
            n = corps(nom, taille=27, couleur=INK)
            d = corps(desc, taille=22, couleur=GRAY, line_spacing=0.8)
            tete = VGroup(r, n).arrange(RIGHT, buff=0.4)
            inner = VGroup(tete, d).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
            bloc.add(carte(inner, marge=0.28))
        egaliser_largeur(*bloc)
        bloc.arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        bloc.next_to(st, DOWN, buff=0.45)
        if bloc.get_bottom()[1] < -2.95:
            bloc.scale_to_fit_height(abs(bloc.get_top()[1] - (-2.95)))
            bloc.next_to(st, DOWN, buff=0.4)

        for c in bloc:
            self.play(FadeIn(c, shift=UP * 0.1), run_time=0.4)
        self.pause(
            "Les trois constats portent sur la même chaîne : l'authentification "
            "par jeton. F-002 est le plus parlant — la clé privée qui signe les "
            "jetons est publiée dans le dépôt. Qui la lit peut se faire passer "
            "pour n'importe qui."
        )
