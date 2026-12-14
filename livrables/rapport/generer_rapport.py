"""Génère le rapport Word du projet à partir du modèle ENSA Béni Mellal.

    py -3.13 generer_rapport.py

Le modèle (modele-ensa.docx) fournit la page de garde ; ce script remplit
ses champs, puis ajoute le corps du rapport. Ouvrir le résultat dans Word et
faire F9 sur la table des matières si les numéros de page ne sont pas à jour.
"""
import copy
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ICI = Path(__file__).resolve().parent
MODELE = ICI / "modele-ensa.docx"
SORTIE = ICI / "Rapport_Audit_JuiceShop.docx"
FIGURES = ICI / "figures"

POLICE = "Times New Roman"
BLEU = RGBColor(0x1F, 0x38, 0x64)          # titres et en-têtes de tableau
BLEU_HEX = "1F3864"
ROUGE_HEX = "B8180A"
GRIS_HEX = "595959"
FOND_CLAIR = "EEF2F8"
FOND_CODE = "F4F4F4"

TITRE = "Audit de sécurité applicative d'OWASP Juice Shop"
SOUS_TITRE = "De la détection à la décision de livraison : Trivy, CI et plan Jit"
MODULE = "Compliance et Gouvernance"
ENCADRANT = "Pr. Abdelhadi ZINEDDINE"
AUTEURS = "OTHMANE ALIOUALI et AIT KARROUM YOUSSEF"


# ---------------------------------------------------------------------------
#  Page de garde : remplissage des champs du modèle
# ---------------------------------------------------------------------------

def remplir_garde(doc):
    corps = doc.element.body
    for t in corps.iter(qn("w:t")):
        if t.text == "Module :":
            t.text = f"Module : {MODULE}"
        elif t.text == "Rapport du TP":
            t.text = "Rapport de projet"
        elif t.text == "TITREDUPROJET ICI":
            t.text = TITRE
        elif t.text == "Pr. ... (ENSA Béni Mellal":
            t.text = f"{ENCADRANT} (ENSA Béni Mellal"
        elif t.text == "Prénom NOM":
            t.text = AUTEURS

    # Titre sur deux niveaux dans le cadre arrondi : titre + sous-titre.
    for boite in corps.iter(qn("w:txbxContent")):
        paras = boite.findall(qn("w:p"))
        if not paras or TITRE not in "".join(x.text or "" for x in paras[0].iter(qn("w:t"))):
            continue
        for r in paras[0].iter(qn("w:r")):
            rpr = r.find(qn("w:rPr"))
            for balise in ("w:sz", "w:szCs"):
                rpr.find(qn(balise)).set(qn("w:val"), "40")
            b = OxmlElement("w:b")
            rpr.insert(1, b)
        sous = copy.deepcopy(paras[0])
        for r in sous.iter(qn("w:r")):
            rpr = r.find(qn("w:rPr"))
            for balise in ("w:sz", "w:szCs"):
                rpr.find(qn(balise)).set(qn("w:val"), "26")
            gras = rpr.find(qn("w:b"))
            if gras is not None:
                rpr.remove(gras)
            ital = OxmlElement("w:i")
            rpr.insert(1, ital)
        for t in sous.iter(qn("w:t")):
            t.text = SOUS_TITRE
        paras[0].addnext(sous)

    # Agrandir le cadre du titre pour qu'il contienne les deux lignes.
    for ext in corps.iter(qn("wp:extent")):
        if ext.get("cx") == "5629275":
            ext.set("cy", "1250000")
    for forme in corps.iter("{urn:schemas-microsoft-com:vml}roundrect"):
        forme.set("style", forme.get("style").replace("height:69pt", "height:98pt"))


# ---------------------------------------------------------------------------
#  Styles du corps
# ---------------------------------------------------------------------------

def regler_styles(doc):
    st = doc.styles
    normal = st["Normal"]
    normal.font.name = POLICE
    normal.font.size = Pt(12)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), POLICE)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    tailles = {"Heading 1": 18, "Heading 2": 14, "Heading 3": 12}
    for nom, taille in tailles.items():
        s = st[nom]
        s.font.name = POLICE
        s.element.rPr.rFonts.set(qn("w:eastAsia"), POLICE)
        s.element.rPr.rFonts.set(qn("w:cs"), POLICE)
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            s.element.rPr.rFonts.attrib.pop(qn(attr), None)
        s.font.size = Pt(taille)
        s.font.bold = True
        s.font.italic = False
        s.font.color.rgb = BLEU
        s.font.all_caps = False
        pf = s.paragraph_format
        pf.space_before = Pt(18 if nom == "Heading 1" else 12)
        pf.space_after = Pt(8 if nom == "Heading 1" else 4)
        pf.keep_with_next = True
    st["Heading 1"].paragraph_format.page_break_before = True

    leg = st["Caption"]
    leg.font.name = POLICE
    leg.font.size = Pt(10)
    leg.font.italic = True
    leg.font.bold = False
    leg.font.color.rgb = RGBColor(0x40, 0x40, 0x40)
    leg.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    leg.paragraph_format.space_after = Pt(12)


# ---------------------------------------------------------------------------
#  Listes (numbering.xml créé si le modèle n'en a pas)
# ---------------------------------------------------------------------------

class Listes:
    def __init__(self, doc):
        self.numbering = self._partie_numerotation(doc).element
        self.puce_id = self._abstrait(0, "bullet", "–")
        self.num_abs = self._abstrait(1, "decimal", "%1.")
        self.puce = self._num(self.puce_id)
        self.prochain = 10

    @staticmethod
    def _partie_numerotation(doc):
        """Le modèle n'a pas de numbering.xml : on le crée et on le relie."""
        from docx.opc.constants import CONTENT_TYPE as CT, RELATIONSHIP_TYPE as RT
        from docx.opc.packuri import PackURI
        from docx.oxml import parse_xml
        from docx.parts.numbering import NumberingPart
        try:
            return doc.part.part_related_by(RT.NUMBERING)
        except KeyError:
            xml = ('<w:numbering xmlns:w="http://schemas.openxmlformats.org/'
                   'wordprocessingml/2006/main"/>')
            partie = NumberingPart(PackURI("/word/numbering.xml"), CT.WML_NUMBERING,
                                   parse_xml(xml), doc.part.package)
            doc.part.relate_to(partie, RT.NUMBERING)
            return partie

    def _abstrait(self, ident, fmt, texte):
        a = OxmlElement("w:abstractNum")
        a.set(qn("w:abstractNumId"), str(ident))
        lvl = OxmlElement("w:lvl")
        lvl.set(qn("w:ilvl"), "0")
        for balise, val in (("w:start", "1"), ("w:numFmt", fmt), ("w:lvlText", texte), ("w:lvlJc", "left")):
            e = OxmlElement(balise)
            e.set(qn("w:val"), val)
            lvl.append(e)
        ppr = OxmlElement("w:pPr")
        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), "567")
        ind.set(qn("w:hanging"), "283")
        ppr.append(ind)
        lvl.append(ppr)
        a.append(lvl)
        premier_num = self.numbering.find(qn("w:num"))
        if premier_num is not None:
            premier_num.addprevious(a)
        else:
            self.numbering.append(a)
        return ident

    def _num(self, abstrait, redemarrer=False):
        n = OxmlElement("w:num")
        ident = len(self.numbering.findall(qn("w:num"))) + 1
        n.set(qn("w:numId"), str(ident))
        a = OxmlElement("w:abstractNumId")
        a.set(qn("w:val"), str(abstrait))
        n.append(a)
        if redemarrer:
            o = OxmlElement("w:lvlOverride")
            o.set(qn("w:ilvl"), "0")
            s = OxmlElement("w:startOverride")
            s.set(qn("w:val"), "1")
            o.append(s)
            n.append(o)
        self.numbering.append(n)
        return ident

    def nouvelle_numerotation(self):
        return self._num(self.num_abs, redemarrer=True)


# ---------------------------------------------------------------------------
#  Briques de mise en page
# ---------------------------------------------------------------------------

class Rapport:
    def __init__(self, doc):
        self.doc = doc
        self.listes = Listes(doc)
        self.n_fig = 0
        self.n_tab = 0

    # -- texte ---------------------------------------------------------------
    def _runs(self, p, texte, taille=None, couleur=None):
        """Texte avec **gras** et `code` en ligne."""
        morceaux = []
        i = 0
        while i < len(texte):
            if texte.startswith("**", i):
                j = texte.index("**", i + 2)
                morceaux.append(("b", texte[i + 2:j]))
                i = j + 2
            elif texte[i] == "`":
                j = texte.index("`", i + 1)
                morceaux.append(("c", texte[i + 1:j]))
                i = j + 1
            else:
                j = min([k for k in (texte.find("**", i), texte.find("`", i)) if k != -1] or [len(texte)])
                morceaux.append(("n", texte[i:j]))
                i = j
        for genre, bout in morceaux:
            r = p.add_run(bout)
            if genre == "b":
                r.bold = True
            elif genre == "c":
                r.font.name = "Consolas"
                r.font.size = Pt((taille or 12) - 1.5)
            if taille and genre != "c":
                r.font.size = Pt(taille)
            if couleur:
                r.font.color.rgb = couleur
        return p

    def para(self, texte, centre=False):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centre else WD_ALIGN_PARAGRAPH.JUSTIFY
        return self._runs(p, texte)

    def h1(self, texte):
        self.doc.add_heading(texte, level=1)

    def h2(self, texte):
        self.doc.add_heading(texte, level=2)

    def h3(self, texte):
        self.doc.add_heading(texte, level=3)

    def puces(self, items):
        for it in items:
            p = self.doc.add_paragraph(style="List Paragraph")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(3)
            self._numeroter(p, self.listes.puce)
            self._runs(p, it)

    def numeros(self, items):
        ident = self.listes.nouvelle_numerotation()
        for it in items:
            p = self.doc.add_paragraph(style="List Paragraph")
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(3)
            self._numeroter(p, ident)
            self._runs(p, it)

    @staticmethod
    def _numeroter(p, ident):
        ppr = p._p.get_or_add_pPr()
        num = OxmlElement("w:numPr")
        ilvl = OxmlElement("w:ilvl")
        ilvl.set(qn("w:val"), "0")
        nid = OxmlElement("w:numId")
        nid.set(qn("w:val"), str(ident))
        num.append(ilvl)
        num.append(nid)
        ppr.append(num)

    # -- cellules ------------------------------------------------------------
    @staticmethod
    def _fond(cellule, couleur):
        tcpr = cellule._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), couleur)
        tcpr.append(shd)

    @staticmethod
    def _bordures(element, spec):
        """spec : {bord: (taille_huitièmes_pt, couleur) ou None}."""
        bords = OxmlElement("w:tblBorders" if element.tag == qn("w:tblPr") else "w:tcBorders")
        for bord in ("top", "left", "bottom", "right", "insideH", "insideV"):
            if element.tag != qn("w:tblPr") and bord.startswith("inside"):
                continue
            e = OxmlElement(f"w:{bord}")
            val = spec.get(bord)
            if val is None:
                e.set(qn("w:val"), "nil")
            else:
                e.set(qn("w:val"), "single")
                e.set(qn("w:sz"), str(val[0]))
                e.set(qn("w:color"), val[1])
            bords.append(e)
        element.append(bords)

    @staticmethod
    def _largeurs(table, largeurs_cm):
        table.autofit = False
        grille = table._tbl.tblGrid
        for col, l in zip(grille.findall(qn("w:gridCol")), largeurs_cm):
            col.set(qn("w:w"), str(int(Cm(l).twips)))
        for ligne in table.rows:
            for c, l in zip(ligne.cells, largeurs_cm):
                c.width = Cm(l)

    # -- encadrés ------------------------------------------------------------
    def encadre(self, titre, texte, genre="note"):
        """Encadré à filet gauche : note (bleu), alerte (rouge), resultat (bleu plein)."""
        couleur = ROUGE_HEX if genre == "alerte" else BLEU_HEX
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        self._largeurs(t, [16.0])
        c = t.cell(0, 0)
        self._fond(c, "FBEFEE" if genre == "alerte" else FOND_CLAIR)
        self._bordures(t._tbl.tblPr, {"left": (24, couleur)})
        p = c.paragraphs[0]
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(titre)
        r.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor.from_string(couleur)
        for ligne in texte if isinstance(texte, list) else [texte]:
            q = c.add_paragraph()
            q.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            q.paragraph_format.space_after = Pt(4)
            self._runs(q, ligne, taille=11)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def code(self, lignes):
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        self._largeurs(t, [16.0])
        c = t.cell(0, 0)
        self._fond(c, FOND_CODE)
        self._bordures(t._tbl.tblPr, {k: (4, "C8C8C8") for k in ("top", "left", "bottom", "right")})
        for i, ligne in enumerate(lignes):
            p = c.paragraphs[0] if i == 0 else c.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(ligne)
            r.font.name = "Consolas"
            r.font.size = Pt(9.5)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # -- tableaux et figures ---------------------------------------------------
    def tableau(self, entetes, lignes, largeurs, legende, gras_col0=False):
        t = self.doc.add_table(rows=1 + len(lignes), cols=len(entetes))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        self._largeurs(t, largeurs)
        gris = (4, "BFBFBF")
        self._bordures(t._tbl.tblPr, {"top": gris, "bottom": gris, "insideH": gris,
                                      "left": gris, "right": gris, "insideV": gris})
        for j, e in enumerate(entetes):
            c = t.cell(0, j)
            self._fond(c, BLEU_HEX)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(e)
            r.bold = True
            r.font.size = Pt(10.5)
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        # répéter l'en-tête si le tableau passe sur deux pages
        trpr = t.rows[0]._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader")
        trpr.append(th)
        for i, ligne in enumerate(lignes, start=1):
            for j, val in enumerate(ligne):
                c = t.cell(i, j)
                if i % 2 == 0:
                    self._fond(c, "F5F7FA")
                p = c.paragraphs[0]
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.0
                p.paragraph_format.keep_with_next = True   # le tableau reste avec sa légende
                self._runs(p, val, taille=10.5)
                if gras_col0 and j == 0:
                    for r in p.runs:
                        r.bold = True
        self.n_tab += 1
        cap = self.doc.add_paragraph(style="Caption")
        cap.add_run(f"Tableau {self.n_tab} – {legende}")
        return t

    def figure(self, nom, legende, largeur_cm=14.0):
        p = self.doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(FIGURES / f"{nom}.png"), width=Cm(largeur_cm))
        self.n_fig += 1
        cap = self.doc.add_paragraph(style="Caption")
        cap.add_run(f"Figure {self.n_fig} – {legende}")

    # -- champs ----------------------------------------------------------------
    @staticmethod
    def champ(p, instruction, texte_provisoire=""):
        r = p.add_run()
        debut = OxmlElement("w:fldChar")
        debut.set(qn("w:fldCharType"), "begin")
        r._r.append(debut)
        r2 = p.add_run()
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = instruction
        r2._r.append(instr)
        r3 = p.add_run()
        sep = OxmlElement("w:fldChar")
        sep.set(qn("w:fldCharType"), "separate")
        r3._r.append(sep)
        p.add_run(texte_provisoire)
        r4 = p.add_run()
        fin = OxmlElement("w:fldChar")
        fin.set(qn("w:fldCharType"), "end")
        r4._r.append(fin)
        return p


# ---------------------------------------------------------------------------
#  En-tête et pied de page (pas sur la page de garde)
# ---------------------------------------------------------------------------

def entete_pied(doc):
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    sec.left_margin = sec.right_margin = Cm(2.2)
    sec.top_margin = sec.bottom_margin = Cm(2.3)

    h = sec.header.paragraphs[0]
    h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = h.add_run(f"Audit de sécurité applicative – OWASP Juice Shop  |  {MODULE}")
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor.from_string(GRIS_HEX)
    ppr = h._p.get_or_add_pPr()
    bas = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "4"), ("w:color", BLEU_HEX)):
        b.set(qn(k), v)
    bas.append(b)
    ppr.append(bas)

    f = sec.footer.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = f.add_run("ENSA Béni Mellal  –  page ")
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor.from_string(GRIS_HEX)
    Rapport.champ(f, "PAGE", "1")
    for run in f.runs:
        run.font.size = Pt(9)


# ---------------------------------------------------------------------------
#  Contenu
# ---------------------------------------------------------------------------

def sommaire(R):
    p = R.doc.add_paragraph()
    r = p.add_run("Table des matières")
    r.bold = True
    r.font.size = Pt(18)
    r.font.color.rgb = BLEU
    p.paragraph_format.space_after = Pt(12)
    R.champ(R.doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u',
            "Clic droit puis « Mettre à jour les champs » pour afficher la table des matières.")

    p = R.doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    r = p.add_run("Liste des abréviations")
    r.bold = True
    r.font.size = Pt(14)
    r.font.color.rgb = BLEU
    R.tableau(
        ["Sigle", "Signification"],
        [
            ["ASVS", "Application Security Verification Standard (OWASP)"],
            ["CI", "Intégration continue (Continuous Integration)"],
            ["CVE", "Common Vulnerabilities and Exposures : identifiant public d'une vulnérabilité"],
            ["CVSS", "Common Vulnerability Scoring System : score de sévérité de 0 à 10"],
            ["CWE", "Common Weakness Enumeration : catalogue des types de faiblesses"],
            ["DNSSI", "Directive nationale de la sécurité des systèmes d'information (Maroc, 2023)"],
            ["IaC", "Infrastructure as Code"],
            ["JWT", "JSON Web Token : jeton d'authentification signé"],
            ["PR", "Pull request : demande de fusion d'une modification"],
            ["SAST", "Static Application Security Testing : analyse statique du code"],
            ["SBOM", "Software Bill of Materials : nomenclature des composants logiciels"],
            ["SCA", "Software Composition Analysis : analyse des dépendances"],
            ["SSDF", "Secure Software Development Framework (NIST SP 800-218)"],
        ],
        [3.0, 13.0], "Abréviations utilisées", gras_col0=True,
    )


def introduction(R):
    R.h1("Introduction générale")
    R.h2("Contexte")
    R.para(
        "Les applications web modernes sont construites en grande partie à partir de composants "
        "tiers : une application Node.js courante embarque plusieurs centaines de paquets npm, "
        "auxquels s'ajoutent les paquets du système de l'image Docker. Chacun de ces composants "
        "peut porter des vulnérabilités publiques. Les scanners automatiques comme **Trivy** "
        "savent les détecter, mais ils produisent une **liste**, pas une **décision**."
    )
    R.para(
        "Ce projet, réalisé dans le cadre du module **Compliance et Gouvernance**, applique une "
        "démarche d'audit complète à l'application **OWASP Juice Shop v20.3.0**, une boutique en "
        "ligne volontairement vulnérable, utilisée comme cible d'entraînement."
    )
    R.h2("Problématique")
    R.encadre(
        "Question directrice",
        "Face à une image applicative et à la liste de vulnérabilités qu'un scanner en extrait, "
        "**comment décider, preuves à l'appui, si cette application peut être livrée ?**",
    )
    R.para("Cette question se décompose en trois sous-questions, qui structurent le travail :")
    R.numeros([
        "**Détecter** : que contient réellement l'image auditée ?",
        "**Prouver** : parmi les détections, qu'est-ce qui est effectivement exploitable ?",
        "**Décider** : faut-il livrer ou bloquer, et selon quels critères fixés à l'avance ?",
    ])
    R.h2("Objectifs")
    R.puces([
        "Réaliser un audit Trivy complet et **rejouable** d'une image figée par son empreinte (digest).",
        "Trier **à la main** chaque détection pour séparer le signalé de l'exploitable.",
        "**Démontrer** les failles majeures, les corriger, puis vérifier les corrections par un contre-audit.",
        "Installer dans l'intégration continue un **contrôle bloquant** et prouver qu'il bloque réellement.",
        "Rattacher les constats aux **référentiels** de conformité et rendre une **décision de livraison** argumentée.",
    ])
    R.h2("Organisation du rapport")
    R.para(
        "Le chapitre 1 présente le **cadre théorique** : DevSecOps, analyse des dépendances, "
        "référentiels de vulnérabilités, jetons JWT et cadre de conformité. Le chapitre 2 décrit "
        "la **démarche** et l'environnement. Le chapitre 3 expose la **réalisation pratique**, du "
        "scan initial au contrôle bloquant en CI. Le chapitre 4 traite de la **conformité, de la "
        "gouvernance et de la décision**. Le chapitre 5 énonce les **limites et contraintes**, "
        "avant la conclusion générale."
    )


def theorie(R):
    R.h1("1. Cadre théorique")

    R.h2("1.1 DevSecOps et « shift left »")
    R.para(
        "Le **DevSecOps** intègre la sécurité à chaque étape du cycle de développement, au lieu de "
        "la traiter en fin de projet. Le principe du **« shift left »** consiste à déplacer les "
        "contrôles de sécurité le plus tôt possible : un défaut détecté au moment d'une pull "
        "request coûte bien moins cher qu'un défaut découvert en production."
    )
    R.para(
        "Concrètement, les contrôles automatiques (analyse du code, des dépendances, des secrets, "
        "de la configuration) sont exécutés dans la chaîne d'**intégration continue**. Couplés à "
        "une **protection de branche**, ils deviennent des **contrôles préventifs** : une "
        "modification qui échoue aux contrôles obligatoires ne peut pas être fusionnée."
    )

    R.h2("1.2 Les familles d'analyse de sécurité")
    R.tableau(
        ["Famille", "Ce qui est analysé", "Outil utilisé dans le projet"],
        [
            ["SCA", "Dépendances tierces et leurs vulnérabilités connues", "Trivy, OSV-Scanner"],
            ["SAST", "Code source de l'application, sans l'exécuter", "Semgrep"],
            ["Secrets", "Clés, mots de passe et jetons présents dans le code ou l'image", "Trivy, Gitleaks"],
            ["IaC / configuration", "Dockerfile, Docker Compose, fichiers de déploiement", "Trivy, KICS"],
            ["SBOM", "Inventaire complet des composants livrés", "Trivy (format CycloneDX)"],
        ],
        [3.2, 7.3, 5.5], "Familles d'analyse et outils correspondants", gras_col0=True,
    )
    R.para(
        "Aucune famille ne suffit seule. Trivy, par exemple, voit les dépendances vulnérables mais "
        "ne voit pas une injection SQL écrite dans le code de l'application : c'est le rôle de "
        "l'analyse statique (SAST)."
    )

    R.h2("1.3 Identifier et mesurer une vulnérabilité : CVE, CWE, CVSS")
    R.puces([
        "Une **CVE** (Common Vulnerabilities and Exposures) identifie une vulnérabilité précise dans "
        "un produit précis, par exemple `CVE-2015-9235` dans la bibliothèque `jsonwebtoken`.",
        "Une **CWE** (Common Weakness Enumeration) décrit le **type** de faiblesse, indépendamment du "
        "produit, par exemple `CWE-321` : utilisation d'une clé cryptographique codée en dur.",
        "Le score **CVSS** mesure la sévérité théorique de 0 à 10 ; les scanners en déduisent les "
        "niveaux CRITICAL, HIGH, MEDIUM et LOW.",
    ])
    R.encadre(
        "Sévérité n'est pas exploitabilité",
        "Le score CVSS décrit le pire cas, dans l'absolu. Il ne dit pas si le code vulnérable est "
        "**chargé** par l'application, ni s'il est **atteignable** par un attaquant. Une sévérité "
        "élevée n'est donc pas une faille prouvée : c'est le principe directeur de ce projet.",
    )

    R.h2("1.4 Trivy et la nomenclature logicielle (SBOM)")
    R.para(
        "**Trivy** (Aqua Security) est un scanner libre qui analyse une image de conteneur, un "
        "système de fichiers ou un dépôt. Il identifie les paquets installés (système Debian et "
        "paquets npm), puis les compare à une **base de vulnérabilités** mise à jour plusieurs "
        "fois par jour. Il détecte aussi les secrets et les mauvaises configurations, et produit "
        "un **SBOM** au format **CycloneDX**."
    )
    R.para(
        "Conséquence importante : le résultat d'un scan dépend de la **date de la base**. La même "
        "image, scannée à deux dates différentes, peut donner deux résultats différents. Toute "
        "comparaison avant/après doit donc se faire **à base identique**."
    )

    R.h2("1.5 Les jetons JWT et leurs attaques classiques")
    R.para(
        "Un **JSON Web Token** se compose de trois parties encodées en base64 : un en-tête qui "
        "indique l'algorithme de signature (`alg`), une charge utile (identité, rôle, dates) et "
        "une signature. Le serveur fait confiance au contenu du jeton **parce que** la signature "
        "est valide. Trois défauts classiques ruinent cette confiance :"
    )
    R.tableau(
        ["Défaut", "Principe de l'attaque", "CWE"],
        [
            ["Confusion d'algorithme", "Le serveur accepte `alg: none` (jeton non signé) ou HS256 signé avec la clé publique RSA, que tout le monde connaît.", "CWE-347"],
            ["Clé codée en dur", "La clé privée de signature figure dans le code source : quiconque lit le code peut forger un jeton valide.", "CWE-321"],
            ["Absence d'expiration", "Le jeton ne porte pas de date `exp` : un jeton volé reste valable indéfiniment.", "CWE-613"],
        ],
        [3.6, 10.2, 2.2], "Attaques classiques sur les JWT", gras_col0=True,
    )

    R.h2("1.6 Cadre de conformité et de gouvernance")
    R.para(
        "Un audit gouverné ne se limite pas à exécuter des outils : il rattache chaque constat à des "
        "**référentiels** reconnus et soumet le processus lui-même à des règles. Le projet "
        "s'appuie sur les référentiels suivants :"
    )
    R.tableau(
        ["Référentiel", "Rôle dans l'audit"],
        [
            ["OWASP Top 10 (2021)", "Catégories de risques web, ex. A02 Cryptographic Failures"],
            ["OWASP ASVS 4.0.3", "Exigences vérifiables, ex. V3.5.3 contre les jetons falsifiés"],
            ["ISO/IEC 27001:2022, annexe A", "Mesures de sécurité, ex. A.8.28 Secure coding, A.8.8 Vulnérabilités techniques"],
            ["NIST SSDF (SP 800-218)", "Pratiques de développement sécurisé, ex. PO.4.1 critères de contrôle"],
            ["Loi 05-20 et décret 2-21-406", "Cadre marocain : audit avant mise en exploitation, plan d'actions"],
            ["DNSSI 2023", "Règles nationales, ex. CRYPTO-MES-GESTCLE pour la gestion des clés"],
            ["Loi 09-08", "Protection des données personnelles (CNDP)"],
        ],
        [5.4, 10.6], "Référentiels mobilisés", gras_col0=True,
    )
    R.para(
        "La **loi 05-20** (article 4) impose d'auditer un système d'information **avant sa mise en "
        "exploitation** : c'est exactement la situation d'une décision de livraison. Le cadre "
        "marocain est utilisé ici comme **référentiel de bonnes pratiques d'auditeur**, Juice Shop "
        "n'étant pas un système d'une infrastructure d'importance vitale."
    )


def demarche(R):
    R.h1("2. Démarche et environnement")
    R.h2("2.1 Une méthode en quatre étapes")
    R.para(
        "Le projet sépare systématiquement quatre étapes que l'on confond souvent. Chacune produit "
        "une preuve conservée dans le dépôt."
    )
    R.figure("D04_CibleMethode", "Cible auditée et méthode en quatre étapes")
    R.tableau(
        ["Étape", "Question", "Preuve produite"],
        [
            ["Détecter", "Que signale l'outil ?", "Rapports Trivy JSON, SBOM CycloneDX"],
            ["Prouver", "Qu'est-ce qui est réellement atteignable ?", "Fiches d'analyse, attaques JWT rejouées"],
            ["Corriger", "La correction casse-t-elle l'application ?", "Contre-audit, tests de non-régression"],
            ["Décider", "Peut-on livrer, à quelles conditions ?", "Décision fondée sur des critères fixés avant les scans"],
        ],
        [3.0, 6.0, 7.0], "Les quatre étapes de la démarche", gras_col0=True,
    )
    R.h2("2.2 Cible et environnement")
    R.tableau(
        ["Élément", "Valeur"],
        [
            ["Application", "OWASP Juice Shop v20.3.0 (Node.js, Express, Angular)"],
            ["Image auditée", "`bkimminich/juice-shop`, figée par digest `sha256:cea5a4af…3bf27`"],
            ["Plateforme", "linux/amd64"],
            ["Scanner principal", "Trivy 0.76.0"],
            ["Outils complémentaires", "Semgrep, OSV-Scanner, Gitleaks, KICS"],
            ["Environnement", "Windows 11, Docker Desktop, WSL 2, PowerShell"],
            ["Dépôts", "Dépôt d'audit (méthode, analyses, rapports) et fork `juice-shop` (corrections, CI)"],
        ],
        [4.2, 11.8], "Cible et environnement de l'audit", gras_col0=True,
    )
    R.encadre(
        "Pourquoi figer l'image par digest",
        "Un tag comme `v20.3.0` peut être republié. Le digest identifie une image octet par octet : "
        "il garantit que l'image analysée, corrigée et re-scannée est toujours la même, et qu'un "
        "tiers peut rejouer l'audit.",
    )
    R.h2("2.3 Des critères de livraison fixés avant les scans")
    R.para(
        "Les critères de décision ont été écrits **avant** le premier scan, pour qu'ils ne puissent "
        "pas être ajustés au résultat. Le plan prévoit quatre issues possibles : **audit "
        "incomplet**, **livraison bloquée**, **livraison sous conditions** et **critères "
        "satisfaits sur le périmètre**."
    )


def pratique(R):
    R.h1("3. Réalisation pratique")

    R.h2("3.1 Scan initial de l'image")
    R.para("Le scan initial du 20 octobre 2026 couvre les vulnérabilités, les secrets et la configuration :")
    R.code([
        "trivy image --format json --output reports/trivy-image-initial.json \\",
        "  bkimminich/juice-shop@sha256:<digest>",
        "trivy image --format cyclonedx --output reports/sbom/juice-shop.cdx.json \\",
        "  bkimminich/juice-shop@sha256:<digest>",
    ])
    R.tableau(
        ["Contrôle", "Résultat du scan initial"],
        [
            ["Vulnérabilités", "**98 détections** : 11 CRITICAL, 27 HIGH, 49 MEDIUM, 11 LOW"],
            ["Secrets", "5 détections dans l'image, dont la **clé privée JWT codée en dur**"],
            ["Mauvaises configurations", "66, dont 48 dans des exemples pédagogiques"],
            ["SBOM", "Inventaire CycloneDX des composants système et npm"],
        ],
        [5.0, 11.0], "Résultats du scan initial (20 octobre 2026)", gras_col0=True,
    )

    R.h2("3.2 Triage manuel des détections")
    R.para(
        "Chaque détection a été examinée à la main dans **22 fiches d'analyse**, paquet par paquet. "
        "Le triage vérifie l'**usage réel du paquet** dans le code exécuté, à partir du relevé des "
        "modules chargés à l'exécution, et pas seulement la liste des dépendances déclarées. Un "
        "paquet vulnérable jamais chargé ne porte pas le même risque qu'un paquet situé sur le "
        "chemin d'authentification."
    )
    R.figure("D05_Triage", "Répartition des 98 détections et entonnoir de triage : 98 → 84 → 3")
    R.para(
        "Après retrait des doublons (une même vulnérabilité remontée pour plusieurs copies d'un "
        "paquet), il reste 84 vulnérabilités distinctes. Le triage en retient **trois** dont "
        "l'exploitation est démontrable, toutes situées sur l'**authentification JWT**."
    )

    R.h2("3.3 Trois constats démontrés")
    R.tableau(
        ["Réf.", "Constat", "Sévérité", "Référence"],
        [
            ["F-001", "Confusion d'algorithme JWT : `alg: none` et HS256 acceptés", "CRITIQUE", "CVE-2015-9235, CWE-347"],
            ["F-002", "Clé privée de signature JWT codée en dur dans le code", "CRITIQUE", "CWE-321"],
            ["F-003", "Jetons émis sans date d'expiration", "ÉLEVÉE", "CWE-613"],
        ],
        [1.6, 8.0, 2.4, 4.0], "Les trois constats démontrés", gras_col0=True,
    )
    R.para(
        "**F-001.** Le middleware d'autorisation configure une clé publique RSA sans liste explicite "
        "d'algorithmes autorisés, et délègue la vérification à une version ancienne de "
        "`jsonwebtoken`. Un attaquant peut présenter un jeton non signé (`alg: none`) ou signé en "
        "HS256 avec la clé publique."
    )
    R.para(
        "**F-002.** La clé privée qui signe les jetons est présente dans le code de l'application. "
        "Quiconque lit le dépôt peut forger un jeton valide pour n'importe quel compte."
    )
    R.para(
        "**F-003.** Les jetons émis ne portent pas de date de péremption : un jeton dérobé reste "
        "utilisable sans limite de temps."
    )
    R.encadre(
        "Une chaîne d'attaque complète",
        "Pris ensemble, ces trois défauts permettent de **forger un jeton d'administrateur qui ne "
        "périme jamais**, sans connaître aucun mot de passe. Ce sont trois maillons d'une même "
        "chaîne, pas trois défauts isolés.",
        genre="alerte",
    )

    R.h2("3.4 Preuve d'exploitation et correction")
    R.para(
        "Les attaques ont été rejouées sur des instances locales (`127.0.0.1`), avant et après "
        "correction, sur la route authentifiée `/rest/basket/1`."
    )
    R.figure("D07_Preuve", "Le même jeton forgé : accepté par la version d'origine, refusé après correction")
    R.tableau(
        ["Constat", "Correction appliquée", "Vérification"],
        [
            ["F-001", "`express-jwt` 8.5.1, `jsonwebtoken` 9.0.3, `jws` 4.0.1 ; seul RS256 est accepté", "Jetons `alg: none` et HS256 : HTTP 200 avant, **HTTP 401** après"],
            ["F-002", "Clé fournie à l'exécution, ou paire RSA-2048 éphémère générée au démarrage", "Jeton signé avec l'ancienne clé : **401** ; clé absente des scans Semgrep, Gitleaks et Trivy"],
            ["F-003", "`jsonwebtoken` 9 applique `expiresIn`", "`exp − iat = 6 h` ; jeton expiré refusé (**401**)"],
        ],
        [1.8, 7.4, 6.8], "Corrections et vérifications", gras_col0=True,
    )
    R.para(
        "D'autres corrections ont été apportées au passage : mise à jour de `file-type` (CVE-2026-31808), "
        "ajout d'un `HEALTHCHECK` et épinglage de l'image de base par digest dans le Dockerfile, "
        "épinglage des actions GitHub par empreinte SHA."
    )

    R.h2("3.5 Contre-audit à périmètre constant")
    R.para(
        "Le contre-audit compare l'image d'origine et l'image corrigée **avec la même base Trivy**. "
        "C'est indispensable : entre le 20 octobre et le 4 novembre, la seule mise à jour de la base "
        "a fait passer la même image de 98 à **124** détections."
    )
    R.figure("D08_AvantApres", "Effet mesuré des corrections, à base Trivy identique")
    R.tableau(
        ["Mesure", "Avant", "Après"],
        [
            ["Jetons forgés sur une route authentifiée", "HTTP 200", "**HTTP 401**"],
            ["Contrôles JWT et parcours fonctionnel", "4/9", "**9/9**"],
            ["Tests unitaires serveur", "—", "**417/417**"],
            ["Tests d'intégration API", "—", "**545/545**"],
            ["Détections Trivy (même base)", "124", "**105**"],
        ],
        [9.0, 3.5, 3.5], "Résultats du contre-audit",
    )
    R.encadre(
        "Lecture",
        "Les 19 détections supprimées le sont **toutes** par les corrections, et **aucune** n'est "
        "ajoutée. Aucun test ne régresse : connexion, panier et envoi d'image fonctionnent à "
        "l'identique.",
    )

    R.h2("3.6 Contrôle bloquant dans l'intégration continue")
    R.para(
        "Un workflow GitHub Actions « Audit Trivy » a été ajouté au fork. Il bloque toute **nouvelle** "
        "vulnérabilité CRITICAL ou HIGH **corrigeable**, au-delà d'une ligne de base de **28 "
        "exceptions** justifiées et datées (échéance au 31 décembre 2026). Les deux jobs du "
        "workflow sont déclarés **contrôles obligatoires** dans la protection de la branche "
        "`audit/corrections`, administrateurs inclus."
    )
    R.para(
        "**Démonstration (cas T06, 6 novembre 2026).** Une pull request réintroduit volontairement "
        "`jsonwebtoken` 0.4.0. Les deux contrôles obligatoires échouent sur 6 alertes, dont "
        "CVE-2015-9235 (CRITICAL). La fusion est alors tentée par l'API avec le compte "
        "propriétaire et administrateur :"
    )
    R.code(['HTTP 405 — {"message":"2 of 2 required status checks are failing."}'])
    R.figure("D09_CI", "Démonstration du blocage : la fusion est refusée à un administrateur")
    R.para(
        "Le refus est attesté par la réponse de l'API, conservée dans le dépôt, et pas seulement "
        "par une capture d'écran. La pull request a été fermée sans fusion et la branche de test "
        "supprimée."
    )

    R.h2("3.7 Plan « Minimal Viable Security » reproduit en open source")
    R.para(
        "Le sujet prévoyait d'appliquer le plan « Minimal Viable Security » de la plateforme **Jit**. "
        "La plateforme s'est révélée inaccessible (voir chapitre 5). Avec l'accord de l'encadrant, "
        "obtenu le 6 novembre 2026, ses contrôles ont été reproduits avec des outils libres."
    )
    R.figure("D10_Jit", "Chronologie de l'indisponibilité de Jit et outils de substitution")
    R.tableau(
        ["Contrôle", "Outil", "v20.3.0", "Corrigé", "Apport principal"],
        [
            ["SAST", "Semgrep", "43", "46", "Injections SQL, `eval`, listages : invisibles pour Trivy"],
            ["SCA", "OSV-Scanner", "0*", "67", "59 avis communs avec Trivy"],
            ["Secrets", "Gitleaks", "69", "66", "La clé F-002 a disparu"],
            ["IaC", "KICS", "219", "219", "Docker Compose et OpenAPI, hors périmètre Trivy"],
        ],
        [1.8, 2.8, 1.8, 1.8, 7.8], "Résultats du plan reproduit (* pas de fichier de verrouillage dans l'image d'origine)",
    )
    R.encadre(
        "Honnêteté du résultat",
        "Ce n'est pas un audit Jit. Les résultats sont ceux de ces quatre outils, et ils ne sont "
        "jamais présentés comme des résultats Jit. Les fonctions propres à la plateforme "
        "(déduplication, priorisation, backlog) restent absentes.",
    )


def conformite(R):
    R.h1("4. Conformité, gouvernance et décision")

    R.h2("4.1 Rattachement des constats aux référentiels")
    R.figure("D11_Conformite", "Exemple de rattachement : le constat F-002 dans les référentiels")
    R.tableau(
        ["Réf.", "CWE", "OWASP 2021", "ASVS 4.0.3", "ISO 27001:2022", "NIST SSDF"],
        [
            ["F-001", "CWE-347", "A02, A07", "V3.5.3", "A.8.28, A.8.26", "PW.5.1, RV.1.2"],
            ["F-002", "CWE-321", "A02", "V6.4.1, V6.4.2", "A.8.24, A.8.28", "PW.5.1, PS.1.1"],
            ["F-003", "CWE-613", "A07", "V3.3.1, V3.3.2", "A.8.5, A.8.28", "PW.5.1, PW.1.3"],
        ],
        [1.4, 2.0, 2.3, 3.0, 3.6, 3.7], "Matrice de conformité des trois constats", gras_col0=True,
    )
    R.para(
        "Un rattachement n'est pas une preuve : il range un constat dans un référentiel. Les "
        "identifiants ont été vérifiés un par un dans les sources officielles. Deux rattachements "
        "attendus n'existent pas littéralement dans ASVS 4.0.3 (aucune exigence ne nomme un "
        "algorithme de signature ni n'interdit une clé « codée en dur ») ; ils sont signalés comme "
        "tels plutôt que forcés."
    )
    R.para(
        "Côté réglementation marocaine, F-002 relève de la règle DNSSI **CRYPTO-MES-GESTCLE** "
        "(gestion des clés), et F-001 et F-003 du contrôle d'accès applicatif. En exposition "
        "réelle, les injections SQL et l'usurpation d'identité exposeraient des données "
        "personnelles au sens de la **loi 09-08**."
    )

    R.h2("4.2 Gouvernance du processus d'audit")
    R.para(
        "Ce qui distingue un audit gouverné d'une simple exécution d'outils, c'est que le "
        "**processus** lui-même est soumis à des règles. Chaque élément du projet remplit une "
        "fonction de gouvernance identifiée :"
    )
    R.tableau(
        ["Élément du projet", "Fonction de gouvernance", "Repère"],
        [
            ["Critères fixés avant les scans", "Définir la règle de décision avant les résultats", "NIST PO.4.1"],
            ["CI Trivy bloquante", "Contrôle préventif", "ISO A.8.29"],
            ["Fusion refusée (HTTP 405)", "Vérifier que le contrôle fonctionne réellement", "NIST PO.4.2"],
            ["28 exceptions datées", "Gérer le risque accepté : motif, périmètre, échéance", "NIST RV.2.1"],
            ["SBOM CycloneDX", "Transparence de la chaîne d'approvisionnement", "ISO A.5.21, NIST PS.3.2"],
            ["Image figée par digest", "Reproductibilité de l'audit", "ISO A.8.32"],
            ["Rapports de secrets expurgés", "Protection des données d'audit", "ISO A.8.12"],
            ["Substitution de Jit déclarée", "Traçabilité des écarts au plan", "NIST PO.1.1"],
        ],
        [5.0, 7.4, 3.6], "Le processus d'audit vu comme un ensemble de contrôles", gras_col0=True,
    )

    R.h2("4.3 Décision de livraison")
    R.para(
        "La décision applique les critères fixés au départ. L'audit est **valide** : tous les "
        "contrôles obligatoires ont été réalisés et rattachés à la bonne version de l'image. Les "
        "corrections sont vérifiées et le contrôle CI est démontré. En revanche, des défauts "
        "bloquants subsistent sans correctif possible."
    )
    R.figure("D13_Decision", "Une décision différente selon le contexte d'usage")
    R.tableau(
        ["Contexte d'usage", "Verdict", "Motif"],
        [
            ["Exposition réelle (Internet, données réelles)", "**Livraison bloquée**", "Injections SQL, `eval`, MarsDB sans correctif possible"],
            ["Cible d'entraînement isolée", "**Acceptée sous conditions**", "Réseau isolé, données fictives, exceptions revues au 31/12/2026"],
        ],
        [5.6, 4.2, 6.2], "Décision de livraison", gras_col0=True,
    )
    R.encadre(
        "Un verdict structurel, pas provisoire",
        "Les défauts qui bloquent la livraison sont **voulus** par Juice Shop : ce sont ses défis "
        "pédagogiques. Les « corriger » détruirait l'intérêt de l'application. Le blocage en "
        "exposition réelle n'attend donc pas un correctif : il est définitif pour cette application.",
        genre="alerte",
    )


def limites(R):
    R.h1("5. Risques résiduels, limites et contraintes")

    R.h2("5.1 Risques résiduels")
    R.tableau(
        ["Risque", "Situation"],
        [
            ["MarsDB 0.6.11 (CRITICAL)", "Code exécuté via le constructeur `Function` ; dépôt archivé, **aucun correctif ne sortira**"],
            ["`decompress` 4.2.1 (2 CRITICAL)", "Sans correctif disponible"],
            ["`hbs` 4.3.1", "Champ `layout` contrôlable dans `POST /dataerasure`, sans correctif"],
            ["Injections SQL, `eval`, redirection ouverte, listages", "Présents **par conception** : ce sont les défis de Juice Shop"],
            ["Jetons valables 6 h", "Une expiration n'est pas une révocation : un jeton volé reste utilisable jusqu'à son terme"],
        ],
        [5.6, 10.4], "Risques résiduels documentés et acceptés pour une cible d'entraînement", gras_col0=True,
    )

    R.h2("5.2 Limites du travail")
    R.numeros([
        "**Ce n'est pas un audit Jit.** Le plan a été reproduit avec des outils libres ; les résultats sont ceux de ces outils.",
        "**La CI ne bloque pas tout.** Les vulnérabilités sans correctif (`--ignore-unfixed`) et les mauvaises configurations ne bloquent pas une pull request. Une seule régression a été démontrée.",
        "**Le garde-fou protège d'une erreur, pas d'une volonté.** Le propriétaire du dépôt peut retirer la protection ou ajouter une exception dans la pull request elle-même.",
        "**Les résultats sont datés.** Les comptes dépendent de la base Trivy du jour : 98 le 20 octobre, 124 le 4 novembre, sur la même image.",
        "**Périmètre partiel.** La journalisation (OWASP A09), la modélisation des menaces et les tests d'intrusion complets n'ont pas été couverts.",
    ])

    R.h2("5.3 Contraintes rencontrées")
    R.h3("Accès à la plateforme Jit")
    R.para(
        "La plateforme Jit, sur laquelle reposait le sujet, est devenue inaccessible après son rachat "
        "par Torq annoncé le 19 mai 2026. Les 4 et 5 novembre 2026, ses sous-domaines ne résolvaient "
        "plus (réponse DNS NXDOMAIN, vérifiée aussi auprès du résolveur public Cloudflare). Le 11 "
        "décembre 2026, `jit.io` résolvait de nouveau mais refusait la connexion TLS. Ces mesures sont "
        "conservées dans le dépôt. La substitution par des outils libres a été validée par "
        "l'encadrant le 6 novembre 2026 ; sa trace écrite (courriel ou compte rendu) reste à joindre au dossier."
    )
    R.h3("Une base de vulnérabilités qui évolue")
    R.para(
        "La base de Trivy change chaque jour. Sans image figée et sans comparaison à base identique, "
        "les 19 détections supprimées par les corrections auraient été indiscernables des "
        "variations dues à la mise à jour de la base."
    )
    R.h3("Une cible volontairement vulnérable")
    R.para(
        "Il a fallu distinguer le **défaut à corriger** du **défi pédagogique à préserver**. Cette "
        "distinction explique pourquoi certaines vulnérabilités sont documentées sans être corrigées."
    )
    R.h3("Confidentialité des sorties")
    R.para(
        "Publier le rapport brut d'un détecteur de secrets revient à publier les secrets eux-mêmes. "
        "Seuls des rapports expurgés sont versionnés ; les sorties brutes restent hors du dépôt."
    )


def conclusion(R):
    R.h1("Conclusion générale")
    R.para(
        "Ce projet répond à la question posée : **décider, preuves à l'appui, si une application peut "
        "être livrée**. Il montre une chaîne complète, de la détection à la décision, sur une cible "
        "réelle et avec des preuves rejouables."
    )
    R.tableau(
        ["Ce qui est établi", "Mesure"],
        [
            ["Détections triées à la main", "98"],
            ["Constats démontrés, corrigés et re-vérifiés", "3"],
            ["Jetons forgés après correction", "200 → **401**"],
            ["Tests de non-régression", "**417/417** et **545/545**"],
            ["Détections Trivy, base constante", "124 → **105**"],
            ["Fusion refusée par le garde-fou CI", "HTTP **405**"],
        ],
        [11.0, 5.0], "Synthèse des résultats mesurés",
    )
    R.para(
        "L'apport principal n'est pas d'avoir lancé un scanner, mais d'avoir **séparé ce que l'on "
        "confond** : ce qu'un outil signale, ce qui est réellement exploitable, ce qui est corrigé "
        "sans régression, et ce que l'on décide. Le second apport est la **démonstration du "
        "blocage** : un garde-fou dont on n'a pas vérifié qu'il bloque n'est qu'une intention."
    )
    R.para(
        "Le verdict est négatif pour une exposition réelle, et il est assumé. Conclure « non "
        "livrable » à partir de critères fixés avant les scans a plus de valeur qu'un feu vert "
        "accordé sans méthode : la décision est traçable, et on ne peut la contester qu'en "
        "contestant les critères."
    )
    R.h2("Perspectives")
    R.puces([
        "Étendre le blocage CI aux mauvaises configurations, aujourd'hui seulement collectées.",
        "Revoir la ligne de base des 28 exceptions à leur échéance du 31 décembre 2026.",
        "Ajouter la signature des images (OWASP A08) et l'examen de la journalisation (A09).",
        "Refaire le rattachement avec ASVS 5.0.0, référentiel recommandé par la DGSSI.",
        "Rejouer la comparaison avec la plateforme Jit si son accès est rétabli.",
    ])


def annexe(R):
    R.h1("Annexe – Livrables et reproduction")
    R.tableau(
        ["Livrable", "Contenu"],
        [
            ["Rapport", "Le présent document"],
            ["Codes sources et scripts", "Dépôt d'audit (méthode, 22 fiches d'analyse, rapports JSON, scripts) et fork `juice-shop` (corrections, workflow « Audit Trivy », `.trivyignore.yaml`)"],
            ["Vidéo de démonstration", "Démonstration du scan, de l'attaque JWT avant/après et du blocage en CI"],
            ["Présentation", "Diaporama Manim Slides autonome (`AuditTrivyJit.html`)"],
        ],
        [4.6, 11.4], "Livrables déposés", gras_col0=True,
    )
    R.para(
        "Principales commandes pour rejouer l'audit, sous forme simplifiée. Dans le projet, Trivy "
        "est exécuté dans un conteneur avec un cache de base partagé ; la procédure complète, pas à "
        "pas, figure dans le `README` du dépôt d'audit."
    )
    R.code([
        "# 1. Récupérer l'image figée",
        "docker pull bkimminich/juice-shop@sha256:<digest>",
        "",
        "# 2. Vulnérabilités, secrets, configuration",
        "trivy image --scanners vuln,secret,misconfig --format json `",
        "  --output reports/trivy-image-initial.json bkimminich/juice-shop@sha256:<digest>",
        "",
        "# 3. Nomenclature logicielle",
        "trivy image --format cyclonedx --output reports/sbom/juice-shop.cdx.json `",
        "  bkimminich/juice-shop@sha256:<digest>",
        "",
        "# 4. Contrôle CI : ne bloquer que les nouvelles CRITICAL/HIGH corrigeables",
        "trivy fs --severity CRITICAL,HIGH --ignore-unfixed --exit-code 1 `",
        "  --ignorefile .trivyignore.yaml .",
    ])


def main():
    doc = Document(str(MODELE))
    remplir_garde(doc)
    regler_styles(doc)
    entete_pied(doc)
    R = Rapport(doc)

    # Le modèle se termine par un paragraphe de saut de page : on écrit après.
    sommaire(R)
    introduction(R)
    theorie(R)
    demarche(R)
    pratique(R)
    conformite(R)
    limites(R)
    conclusion(R)
    annexe(R)

    doc.core_properties.title = TITRE
    doc.core_properties.author = AUTEURS
    doc.save(str(SORTIE))
    print("écrit :", SORTIE)


if __name__ == "__main__":
    main()

