"""Diapos 1 à 6 : garde, sommaire, problématique, cible et méthode,
du scan aux constats, les trois constats.

Trois couleurs seulement : l'encre (et ses gris), le bleu PRIM pour ce qui est
démontré, le rouge ERR pour le danger. Voir theme.py.
"""
from pathlib import Path

from manim import *  # noqa: F401,F403

from base import MaSlide
from theme import (
    ERR,
    GRAY,
    INK,
    LINE,
    MIN_TEXT,
    PAPER,
    PARTIES,
    PRIM,
    bandeau,
    corps,
    donnee,
    etiquette,
    filet,
    pastille_personne,
    source,
    surtitre,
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
        # Les deux logos n'ont pas le même rapport : on égalise la marge
        # latérale et on aligne leurs centres, sinon l'un touche le bord.
        MARGE, HAUT = 0.42, 0.34
        ensa = ImageMobject(str(ASSETS / "ensa-logo.png"))
        ensa.scale_to_fit_height(0.88)
        usms = ImageMobject(str(ASSETS / "usms-logo.png"))
        usms.scale_to_fit_height(1.16)
        ensa.to_corner(UL, buff=MARGE).shift(DOWN * HAUT)
        usms.to_corner(UR, buff=MARGE).shift(DOWN * HAUT)
        usms.match_y(ensa)
        # Le filet se place SOUS le plus bas des deux logos.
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

        # --- Auteurs et encadrant, en deux colonnes.
        gauche = VGroup(
            surtitre("Réalisé par"),
            VGroup(
                pastille_personne("OA", "OTHMANE ALIOUALI", True),
                pastille_personne("YA", "AIT KARROUM YOUSSEF", True),
            ).arrange(RIGHT, buff=0.3),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        droite = VGroup(
            surtitre("Encadré par"),
            pastille_personne("AZ", "Abdelhadi ZINEDDINE"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        gens = VGroup(gauche, droite).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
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
    """Quatre parties, numérotées. Le numéro revient dans le pied de page."""

    index, section = 2, "Sommaire"

    def construct(self):
        tete = bandeau("Sommaire")
        self.add(tete)

        lignes = [
            ("demarche", "Problématique, cible et méthode",
             "Détecter n'est pas prouver", "03 – 06"),
            ("preuves", "Prouver, corriger, bloquer",
             "Un jeton forgé, une CI qui refuse la fusion", "07 – 09"),
            ("jit", "L'imprévu Jit",
             "Plateforme inaccessible, plan reproduit", "10"),
            ("gouvernance", "Conformité et décision",
             "Référentiels, exceptions, verdict, limites", "11 – 15"),
        ]

        rangs = VGroup()
        for cle, nom, precision, pages in lignes:
            num = donnee(PARTIES[cle][0], taille=54, couleur=PRIM)
            textes = VGroup(
                corps(nom, taille=32, couleur=INK, weight=BOLD),
                corps(precision, taille=24, couleur=GRAY),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
            num.move_to([-5.75, 0, 0], aligned_edge=LEFT)
            textes.move_to([-3.95, 0, 0], aligned_edge=LEFT)
            pg = donnee(pages, taille=24, couleur=GRAY)
            pg.move_to([6.1, 0, 0], aligned_edge=RIGHT)
            trait = filet(largeur=12.1).next_to(VGroup(num, textes), DOWN, buff=0.2)
            trait.align_to(num, LEFT)
            rangs.add(VGroup(num, textes, pg, trait))

        rangs.arrange(DOWN, buff=0.34, aligned_edge=LEFT)
        rangs.next_to(tete, DOWN, buff=0.55)
        rangs.shift(RIGHT * (tete.get_left()[0] - rangs[0][0].get_left()[0]))

        for r in rangs:
            self.play(
                FadeIn(r[0], shift=RIGHT * 0.2),
                FadeIn(r[1], shift=RIGHT * 0.2),
                FadeIn(r[2]),
                Create(r[3]),
                run_time=0.45,
            )
        self.pause(
            "Quatre parties. D'abord la problématique et notre démarche ; puis "
            "les preuves et les corrections ; l'imprévu Jit ; enfin la conformité "
            "et la décision de livraison. Le numéro de partie reste affiché en bas "
            "de chaque diapo."
        )


class D03_Problematique(MaSlide):
    """La question du projet, posée avant toute réponse."""

    index, section, partie = 3, "Problématique", "demarche"

    def construct(self):
        tete = bandeau("Problématique", "demarche")
        self.add(tete)


        # 2. LA question : grande, bordée d'un trait bleu, c'est ce qu'on retient.
        question = VGroup(
            corps("Comment décider, preuves à l'appui,", taille=44,
                  couleur=INK, weight=BOLD),
            corps("si elle peut être livrée ?", taille=44,
                  couleur=PRIM, weight=BOLD),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        trait = Line(UP, DOWN, color=PRIM, stroke_width=8)
        trait.set_height(question.height + 0.2)
        q = VGroup(trait, question).arrange(RIGHT, buff=0.4)
        q.next_to(tete, DOWN, buff=0.8).align_to(tete, LEFT)
        self.play(Create(trait), run_time=0.4)
        self.play(Write(question), run_time=1.2)
        self.pause(
            "Juice Shop, comme toute application moderne, assemble des centaines "
            "de composants écrits par d'autres. Notre question est simple à poser : "
            "comment décider, preuves à l'appui, si elle peut être livrée ?"
        )

        # 3. Trois sous-questions = trois étapes, en colonnes séparées de filets.
        sous = [
            ("1", "Détecter", "Que contient l'image ?"),
            ("2", "Prouver", "Qu'est-ce qui est exploitable ?"),
            ("3", "Décider", "Livrer ou bloquer ?"),
        ]
        cols = VGroup()
        for num, verbe, txt in sous:
            col = VGroup(
                donnee(num, taille=30, couleur=PRIM),
                corps(verbe, taille=32, couleur=INK, weight=BOLD),
                corps(txt, taille=25, couleur=GRAY, line_spacing=0.85),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            cols.add(col)
        cols.next_to(q, DOWN, buff=0.9)
        x0 = tete.get_left()[0]
        for i, c in enumerate(cols):
            c.set_x(x0 + i * 4.15, direction=LEFT)
        seps = VGroup(*[
            Line(UP, DOWN, color=LINE, stroke_width=1.5)
            .set_height(cols.height).move_to(
                [cols[i + 1].get_left()[0] - 0.35, cols.get_y(), 0])
            for i in range(2)
        ])
        # Le mot qu'aucun outil ne fait à notre place : souligné.
        souligne = Line(cols[1][1].get_corner(DL), cols[1][1].get_corner(DR),
                        color=PRIM, stroke_width=4).shift(DOWN * 0.08)

        for i, c in enumerate(cols):
            anims = [FadeIn(c, shift=UP * 0.15)]
            if i:
                anims.append(Create(seps[i - 1]))
            self.play(*anims, run_time=0.5)
        self.play(Create(souligne), run_time=0.4)
        self.pause(
            "Elle se décompose en trois. Détecter : que contient vraiment l'image ? "
            "Prouver : parmi les alertes, lesquelles sont réellement exploitables ? "
            "C'est l'étape qu'aucun outil ne fait à notre place. Et décider : "
            "livrer ou bloquer, selon quel cadre : OWASP, la loi 05-20, la DNSSI."
        )


class D04_CibleMethode(MaSlide):
    """La cible, figée ; la méthode, en quatre temps."""

    index, section, partie = 4, "Cible et méthode", "demarche"

    def construct(self):
        tete = bandeau("Cible et méthode", "demarche")
        self.add(tete)

        # --- Colonne gauche : fiche d'identité de la cible.
        faits = [
            ("Application", "OWASP Juice Shop v20.3.0"),
            ("Digest", "sha256:cea5a4af4aac…"),
            ("Scanner", "Trivy 0.76.0"),
            ("Exécution", "127.0.0.1, jamais exposée"),
        ]
        fiche = VGroup(etiquette("La cible", taille=22, couleur=PRIM))
        for cle, val in faits:
            k = etiquette(cle, taille=22, couleur=GRAY)
            v = donnee(val, taille=23, couleur=INK)
            k.move_to([-6.0, 0, 0], aligned_edge=LEFT)
            v.move_to([-3.45, 0, 0], aligned_edge=LEFT)
            rang = VGroup(k, v)
            trait = Line([-6.0, 0, 0], [0.4, 0, 0], color=LINE, stroke_width=1)
            trait.next_to(rang, DOWN, buff=0.14).align_to(k, LEFT)
            fiche.add(VGroup(rang, trait))
        fiche.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        fiche.next_to(tete, DOWN, buff=0.55).align_to(tete, LEFT)

        self.play(FadeIn(fiche, lag_ratio=0.1, shift=UP * 0.08), run_time=1.0)
        self.pause(
            "La cible : Juice Shop, l'application d'entraînement de l'OWASP, "
            "vulnérable par conception. La version est figée par son digest, donc "
            "nos résultats sont rejouables ; et elle n'a jamais écouté ailleurs "
            "que sur la boucle locale."
        )

        # --- Colonne droite : la méthode, en frise verticale.
        etapes = [("Détecter", ""), ("Prouver", ""), ("Corriger", ""), ("Décider", "")]
        frise = VGroup(etiquette("La méthode", taille=22, couleur=PRIM))
        points = VGroup()
        for i, (nom, desc) in enumerate(etapes):
            cle = i == 1
            point = Circle(radius=0.13, stroke_color=PRIM, stroke_width=3,
                           fill_color=PRIM if cle else PAPER, fill_opacity=1)
            txt = corps(nom, taille=32, couleur=PRIM if cle else INK, weight=BOLD)
            frise.add(VGroup(point, txt).arrange(RIGHT, buff=0.3))
            points.add(point)
        frise.arrange(DOWN, aligned_edge=LEFT, buff=0.36)
        frise.move_to([1.15, 0, 0], aligned_edge=LEFT).align_to(fiche, UP)
        if frise.get_right()[0] > 6.3:
            frise.scale_to_fit_width(6.3 - frise.get_left()[0])
            frise.align_to(fiche, UP)
        rail = Line(points[0].get_center(), points[-1].get_center(),
                    color=LINE, stroke_width=3)
        self.play(FadeIn(frise[0]), run_time=0.3)
        self.play(Create(rail), run_time=0.4)
        for r in frise[1:]:
            self.play(FadeIn(r, shift=RIGHT * 0.15), run_time=0.35)

        regle = VGroup(
            Line(UP, DOWN, color=ERR, stroke_width=6).set_height(0.42),
            corps("Sévérité élevée ≠ faille prouvée.",
                  taille=27, couleur=INK, weight=BOLD),
        ).arrange(RIGHT, buff=0.3)
        regle.next_to(VGroup(fiche, frise), DOWN, buff=0.5).align_to(tete, LEFT)
        if regle.get_bottom()[1] < -2.75:
            regle.shift(UP * (-2.75 - regle.get_bottom()[1]))
        self.play(FadeIn(regle, shift=UP * 0.1), run_time=0.5)
        self.pause(
            "Notre méthode tient en quatre temps. Le deuxième, prouver, est celui "
            "que les outils ne font pas à notre place : un scanner signale, il ne "
            "démontre pas. D'où notre règle, écrite avant les scans : une sévérité "
            "élevée ne prouve pas l'exposition."
        )


class D05_Triage(MaSlide):
    """Du scan aux constats : 98 détections, 84 failles distinctes, 3 prouvées."""

    index, section, partie = 5, "Scan et triage", "demarche"

    def construct(self):
        tete = bandeau("98 détections, 3 constats", "demarche")
        self.add(tete)

        # --- La répartition : une seule barre empilée, proportionnelle.
        rep = [("CRITICAL", 11, ERR), ("HIGH", 27, INK),
               ("MEDIUM", 49, GRAY), ("LOW", 11, LINE)]
        total = sum(v for _, v, _ in rep)
        LARG = 12.2
        segs, legs = VGroup(), VGroup()
        for nom, val, coul in rep:
            r = Rectangle(width=LARG * val / total, height=0.42, stroke_width=2,
                          stroke_color=PAPER, fill_color=coul, fill_opacity=1)
            segs.add(r)
        segs.arrange(RIGHT, buff=0)
        segs.next_to(tete, DOWN, buff=0.85).set_x(0.1)
        for nom, val, coul in rep:
            carre = Square(side_length=0.2, stroke_color=GRAY, stroke_width=1,
                           fill_color=coul, fill_opacity=1)
            legs.add(VGroup(carre, donnee(str(val), taille=24,
                                          couleur=ERR if nom == "CRITICAL" else INK),
                            etiquette(nom, taille=22, couleur=GRAY)
                            ).arrange(RIGHT, buff=0.12))
        legs.arrange(RIGHT, buff=0.55)
        legs.next_to(segs, UP, buff=0.18).align_to(segs, LEFT)
        self.play(
            LaggedStart(*[GrowFromEdge(s, LEFT) for s in segs], lag_ratio=0.6),
            FadeIn(legs, lag_ratio=0.3), run_time=1.4,
        )
        self.pause(
            "Le premier scan Trivy, le 20 octobre : 98 détections, dont 11 "
            "critiques. Un scanner s'arrête là. Pour nous, c'est le point de départ."
        )

        # --- L'entonnoir : trois chiffres, deux filtres.
        etapes = [
            ("98", "détections", INK),
            ("84", "failles distinctes", INK),
            ("3", "constats prouvés", ERR),
        ]
        blocs = VGroup()
        for val, leg, coul in etapes:
            b = VGroup(
                donnee(val, taille=80, couleur=coul),
                corps(leg, taille=24, couleur=GRAY, line_spacing=0.85),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
            blocs.add(b)
        blocs.next_to(segs, DOWN, buff=1.25)
        for i, b in enumerate(blocs):
            b.set_x(-5.9 + i * 4.6, direction=LEFT)

        filtres = [
            "doublons retirés",
            "exploitable ?",
        ]
        fleches, notes = VGroup(), VGroup()
        for i in range(2):
            x0 = blocs[i][0].get_right()[0] + 0.25
            x1 = blocs[i + 1].get_left()[0] - 0.25
            y = blocs[i][0].get_y()
            f = Arrow([x0, y, 0], [x1, y, 0], buff=0, color=PRIM, stroke_width=4,
                      max_tip_length_to_length_ratio=0.12)
            n = corps(filtres[i], taille=22, couleur=PRIM, line_spacing=0.8)
            if n.width > (x1 - x0):
                n.scale_to_fit_width(x1 - x0)
            n.next_to(f, UP, buff=0.14)
            fleches.add(f)
            notes.add(n)

        self.play(FadeIn(blocs[0], shift=UP * 0.1), run_time=0.4)
        self.play(GrowArrow(fleches[0]), FadeIn(notes[0]), run_time=0.5)
        self.play(FadeIn(blocs[1], shift=UP * 0.1), run_time=0.4)
        self.pause(
            "Premier filtre, mécanique : une même faille porte souvent plusieurs "
            "noms, un CVE, un avis GitHub, un avis Debian. Une fois rapprochés, "
            "il reste 84 failles distinctes."
        )
        self.play(GrowArrow(fleches[1]), FadeIn(notes[1]), run_time=0.5)
        self.play(FadeIn(blocs[2], shift=UP * 0.1), run_time=0.4)
        self.pause(
            "Second filtre, le vrai travail d'audit : pour chacune, trois questions. "
            "La fonction vulnérable est-elle appelée ? L'entrée est-elle contrôlée "
            "par un utilisateur ? Les conditions de l'avis sont-elles réunies ? "
            "Résultat : trois constats démontrés. Les autres sont documentés comme "
            "risques résiduels, avec leurs limites."
        )
        src = source("reports/trivy-image-initial.json")
        self.play(FadeIn(src), run_time=0.3)
        self.pause("Le rapport brut est dans le dépôt : chacun peut recompter.")


class D06_Constats(MaSlide):
    """Trois constats, tous sur la chaîne d'authentification JWT."""

    index, section, partie = 6, "Constats", "demarche"

    def construct(self):
        tete = bandeau("Trois constats prouvés", "demarche")
        st = etiquette("Chaîne d'authentification JWT", taille=22, couleur=GRAY)
        st.next_to(tete, DOWN, buff=0.3).align_to(tete, LEFT)
        self.add(tete, st)

        constats = [
            ("F-001", "Critique", "Confusion\nd'algorithme",
             "Jeton sans signature\naccepté",
             "CVE-2015-9235"),
            ("F-002", "Critique", "Clé privée\ncodée en dur",
             "Clé de signature\npublique",
             "CWE-321"),
            ("F-003", "Élevée", "Jetons sans\nexpiration",
             "Jeton valable\nà vie",
             "CWE-613"),
        ]
        cols = VGroup()
        for ref, crit, nom, desc, cwe in constats:
            rouge = crit == "Critique"
            badge_t = etiquette(crit, taille=22, couleur=PAPER if rouge else ERR)
            badge = RoundedRectangle(
                corner_radius=0.06, width=badge_t.width + 0.3,
                height=badge_t.height + 0.2, stroke_color=ERR, stroke_width=2,
                fill_color=ERR if rouge else PAPER, fill_opacity=1,
            )
            badge_t.move_to(badge)
            col = VGroup(
                VGroup(donnee(ref, taille=34, couleur=INK),
                       VGroup(badge, badge_t)).arrange(RIGHT, buff=0.3),
                corps(nom, taille=30, couleur=INK, weight=BOLD, line_spacing=0.85),
                corps(desc, taille=26, couleur=GRAY, line_spacing=0.85),
                donnee(cwe, taille=22, couleur=PRIM),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
            haut = Line(LEFT, RIGHT, color=ERR if rouge else INK, stroke_width=5)
            haut.set_width(3.7)
            haut.next_to(col, UP, buff=0.25).align_to(col, LEFT)
            cols.add(VGroup(haut, col))
        cols.arrange(RIGHT, buff=0.55, aligned_edge=UP)
        cols.next_to(st, DOWN, buff=0.5).align_to(tete, LEFT)
        if cols.width > 12.6:
            cols.scale_to_fit_width(12.6).align_to(tete, LEFT)

        for c in cols:
            self.play(Create(c[0]), FadeIn(c[1], shift=UP * 0.12), run_time=0.5)
        self.pause(
            "Trois constats, tous sur la même chaîne : l'authentification par jeton. "
            "F-001, le vérificateur accepte un jeton sans signature. F-002, la clé "
            "privée qui signe les jetons est écrite dans le code public : qui la lit "
            "peut se faire passer pour n'importe qui. F-003, les jetons n'expirent "
            "jamais. Deux critiques, une élevée."
        )
