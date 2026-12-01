"""Rebuild the ten-slide course deck from the shared aggregate package."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "presentation" / "SP500_volatilite_ML.pdf"
W, H = 960, 540
INK, MUTED, ACCENT, CLAY, PAPER, LINE = map(HexColor,
    ("#14283A", "#506678", "#007669", "#9B4423", "#F5F7F6", "#D7E1E3"))
NIGHT, AQUA = HexColor("#14283A"), HexColor("#88DAC9")


class Deck:
    def __init__(self):
        self.c = Canvas(str(OUT), pagesize=(W, H), invariant=1)
        self.c.setTitle("Prévoir le risque réalisé du S&P 500")
        self.c.setAuthor("Projet collectif · Machine Learning en finance")
        self.slide = 0

    def text(self, x, top, value, size=17, *, width=820, color=INK, bold=False):
        style = ParagraphStyle("slide", fontName="Helvetica-Bold" if bold else "Helvetica",
                               fontSize=size, leading=size*1.21, textColor=color)
        p = Paragraph(escape(value).replace("\n", "<br/>"), style)
        _, height = p.wrap(width, H)
        p.drawOn(self.c, x, H-top-height)
        return top+height

    def line(self, x, top, x2, color=LINE, weight=1):
        self.c.setStrokeColor(color)
        self.c.setLineWidth(weight)
        self.c.line(x, H-top, x2, H-top)

    def rect(self, x, top, width, height, color):
        self.c.setFillColor(color)
        self.c.rect(x, H-top-height, width, height, fill=1, stroke=0)

    def start(self, theme, title, *, dark=False):
        self.slide += 1
        self.rect(0, 0, W, H, NIGHT if dark else white)
        self.text(50, 29, theme.upper(), 11, bold=True, color=AQUA if dark else ACCENT)
        self.text(50, 54, title, 30, width=865, bold=True, color=white if dark else INK)

    def end(self, scope, *, dark=False):
        tone = AQUA if dark else MUTED
        self.line(50, 499, W-50, color=tone)
        self.text(50, 512, scope, 9.5, width=790, color=tone)
        self.text(W-78, 510, f"{self.slide:02d}", 11, width=31, color=tone, bold=True)
        self.c.showPage()

    def visual(self, name, x, top, width, height):
        img = ImageReader(str(ROOT / "docs" / "figures" / f"{name}.png"))
        iw, ih = img.getSize()
        ratio = min(width/iw, height/ih)
        self.c.drawImage(img, x, H-top-ih*ratio, width=iw*ratio, height=ih*ratio, mask="auto")

    def note(self, x, top, title, body, width=255):
        self.text(x, top, title, 15, width=width, bold=True, color=ACCENT)
        return self.text(x, top+24, body, 15, width=width, color=INK)

    def table(self, headers, rows, col_widths, *, x=50, top=136, step=42, size=15):
        for i, row in enumerate([headers, *rows]):
            y = top + i*step
            if i==0:
                self.rect(x, y-6, sum(col_widths), step-3, PAPER)
            else:
                self.line(x, y-8, x+sum(col_widths))
            position = x
            for value, width in zip(row, col_widths):
                self.text(position+11, y, value, size if i else 12, width=width-18, bold=i==0)
                position += width

    def save(self):
        self.c.save()


def main():
    data = json.loads((ROOT / "docs" / "resultats_groupe.json").read_text())
    main_metric = data["main"]["main_metrics"]
    main = data["main"]
    paired = data["paired"]
    dev = data["development"]
    d = Deck()

    d.start("Machine learning en finance", "Prévoir le risque réalisé du S&P 500", dark=True)
    d.text(50, 119, "Une prévision de l’amplitude des mouvements\nsur les vingt prochaines séances", 26, width=800, color=white)
    d.line(51, 308, 907, color=AQUA, weight=1.5)
    for i in range(20):
        d.rect(308 + i*29.3, 304, 8, 8, AQUA)
    for x, title, info in ((50,"Passé observé","Prix et risque implicite"), (282,"t","Date de prévision"), (600,"t + 20","Dernière séance de la cible")):
        d.text(x, 336, title, 16, color=white, bold=True)
        d.text(x, 361, info, 13, color=AQUA)
    d.text(50, 434, "Projet collectif · 1 décembre 2026", 12, color=white)
    d.end("Étude rétrospective · SP500 FRED / VIX Cboe · détails dans le dossier du groupe", dark=True)

    d.start("Données", "Un indice, deux sources, un contrat temporel")
    d.table(["Série", "Mesure", "Information retenue"], [
        ["S&P 500 · FRED", "Niveau de l’indice en points", "Clôtures du 01/12/2016 au 30/11/2026"],
        ["VIX · Cboe", "Volatilité implicite annualisée en %", "Valeur de la séance précédente"],
        ["VIXCLS · FRED", "Copie diffusée par FRED", "Rapprochement des valeurs avec Cboe"],
    ], [212, 277, 371], step=56, size=15)
    for x, big, small in ((50,"2 512","séances alignées"),(322,"37","origines de validation"),(601,"61","origines de pseudo-test")):
        d.text(x, 381, big, 35, bold=True)
        d.text(x, 429, small, 16, color=MUTED)
    d.end("Calendrier séances NYSE · indice de prix hors dividendes · les heures historiques de réception restent inconnues")

    d.start("Exploration", "L’amplitude est plus persistante que le signe")
    d.visual("02_dependance", 50, 130, 585, 330)
    d.note(656, 147, "Regard sur le risque", "L’autocorrélation des carrés motive l’usage de plusieurs mémoires de prix.")
    d.note(656, 262, "Test ARCH-LM", f"Statistique {dev['arch_lm']['statistic']:.1f} à dix retards. Les amplitudes passées sont informatives sur ce segment.")
    d.text(657, 395, "Les chocs extrêmes rendent l’approximation gaussienne fragile.", 14, width=245, color=MUTED)
    d.end("Statistiques sur le développement · 1 200 dates quotidiennes · test asymptotique indicatif")

    d.start("Construction de la donnée", "Chaque ligne associe un passé et une cible future")
    d.table(["Bloc", "Ce qu’il mesure", "Pourquoi ce choix"], [
        ["H0 · 5, 20, 60 séances", "Log des moyennes des carrés", "Mémoire courte, horizon cible et inertie"],
        ["H1 · deux entrées", "Part négative sur 20 et signe sur 5", "Séparer direction et taille des chocs"],
        ["VIX · retardé", "Log de la variance quotidienne implicite", "Information issue du marché d’options"],
    ], [215, 308, 337], step=53, size=15)
    d.rect(50, 360, 860, 93, PAPER)
    d.text(68, 379, "Y20 = moyenne des vingt rendements au carré après la date de prévision", 17, bold=True)
    d.text(68, 414, "Prix 100 → 98 : log(98/100) ≈ −2,02 %. Son carré contribue positivement à la cible.", 14, color=MUTED)
    d.end("La cible est une variance quotidienne réalisée · les carrés utilisent les rendements de t+1 à t+20")

    d.start("Références et modèles", "La complexité doit battre ses références")
    d.table(["Famille", "Rôle", "Réglage utilisé"], [
        ["RV20 / EWMA", "Persistance et mémoire exponentielle", "Fenêtre 20 / décroissance 0,94"],
        ["GARCH(1,1)", "Retour vers un niveau de long terme", "Paramètres recalibrés chaque année"],
        ["VIX converti / recalibré", "Valeur du marché d’options comparée seule", "Conversion / facteur train-only"],
        ["OLS / Ridge", "Effet linéaire et contrôle de la colinéarité", "Alpha Ridge 100 après validation"],
        ["Forêt / boosting", "Interactions non linéaires", "Feuille min. 50 / 3 feuilles max."],
    ], [219, 337, 304], step=51, size=15)
    d.text(50, 441, "Entraînement supervisé sur le logarithme, puis retour au niveau positif de variance.", 16, bold=True)
    d.end("Huit réglages validés avant le pseudo-test · mêmes dates et même QLIKE pour comparer les méthodes")

    d.start("Validation", "Apprendre uniquement sur des résultats déjà mûrs")
    d.line(50, 213, 905, ACCENT, 2)
    for x, date, label, meaning, width in (
        (50,"2016–2018","Initialiser","Construire les entrées, puis accumuler des cibles terminées.",241),
        (346,"2019–2021","Valider","37 origines espacées. Sélection sur QLIKE.",241),
        (637,"2022–2026","Évaluer","61 origines espacées. Mettre à jour les coefficients chaque année.",266),
    ):
        d.text(x, 157, date, 27, bold=True, width=width)
        d.text(x, 236, label, 19, bold=True, width=width)
        d.text(x, 269, meaning, 17, width=width, color=MUTED)
    d.rect(50, 385, 857, 68, PAPER)
    d.text(67, 401, "À chaque coupure, la dernière séance d’une cible d’apprentissage doit être antérieure à la coupure.", 16, width=819)
    d.end("Standardisation et facteur de niveau calculés sur l’apprentissage · 1 212 origines quotidiennes en diagnostic")

    d.start("Résultats", "Les références simples restent difficiles à battre")
    d.table(["Méthode", "QLIKE moyenne ↓", "MAE vol. annualisée ↓"], [
        [label, f"{main_metric[k]['QLIKE']:.4f}", f"{main_metric[k]['ann_MAE_pp']:.2f} pts"]
        for k, label in (("ewma","EWMA"),("garch","GARCH"),("vix_calibrated","VIX recalibré"),
                         ("ridge_h1","Ridge H1 hybride"),("ridge_h1_vix","Ridge H1 + VIX hybride"),
                         ("ridge_direct_h1_vix","Ridge H1 + VIX direct"),("rf_h1_vix","Forêt"),("hgb_h1_vix","Boosting"))
    ], [417, 216, 227], top=128, step=36, size=15)
    d.text(50, 459, "Ridge direct mène en QLIKE. La forêt a la plus petite erreur absolue en points de volatilité.", 15, bold=True)
    d.end(f"Pseudo-test rétrospectif · {main['n_main']} dates · métriques et classement complet dans la galerie")

    d.start("Incertitude", "Le VIX apporte de l’information au Ridge hybride")
    d.visual("06_ecarts_apparies", 50, 132, 605, 340)
    vix, direct = paired["VIX_increment"], paired["Ridge_direct_vs_VIX_calibrated"]
    d.note(675, 145, f"+{vix['mean']:.4f} de QLIKE", f"Gain du VIX dans le Ridge hybride sur {vix['positive']} des {vix['n']} dates.", 225)
    d.note(675, 251, f"+{direct['mean']:.4f} de QLIKE", "Ridge direct devant VIX recalibré en moyenne. L’intervalle traverse zéro.", 225)
    d.text(675, 383, "Les intervalles restent descriptifs.", 14, width=225, color=MUTED)
    d.end("Écarts appariés par date · bootstrap circulaire 4 000 tirages · tailles de blocs 2, 3 et 6")

    d.start("Apport des travaux antérieurs", "Les mémoires à plusieurs échelles restent une piste")
    d.visual("07_memoires", 50, 139, 594, 330)
    h4 = data["h4_corrected"]["mean"]
    d.note(665, 140, "H13 · amplitude et signe", "Les amplitudes aident sur les trois années. Les signes dégradent 2021 face aux amplitudes seules.", 236)
    d.note(665, 268, "H4 · contrôle après audit", f"Combinaison à {h4['h4_fixed']:.3f}. Son Ridge à pénalité fixe est meilleur à {h4['ridge_fixed']:.3f}.", 236)
    d.end("Extension de développement · 37 dates 2019–2021 · audit H4 distinct de l’évaluation principale")

    d.start("Conclusion", "Prévoir la variance apporte une mesure de risque", dark=True)
    for top, heading, body in (
        (133, "Ce qui tient", "H1 + VIX améliore H1 hybride. GARCH améliore EWMA en QLIKE moyenne."),
        (230, "Ce qui reste ouvert", "Ridge direct et VIX recalibré sont trop proches pour trancher ici. Les arbres ne mènent pas en QLIKE."),
        (327, "Conséquence pratique", "Le résultat concerne la taille des mouvements. Un signal de rendement et une règle de décision resteraient à tester."),
    ):
        d.text(50, top, heading, 15, width=220, color=AQUA, bold=True)
        d.text(285, top-3, body, 19, width=603, color=white)
        d.line(50, top+69, 906, color=HexColor("#526779"))
    d.text(50, 451, "Références de méthode : Bollerslev, Corsi, Patton, Duan et Cboe · sources complètes dans le guide", 12, color=AQUA)
    d.end("Projet ML · Résultats rétrospectifs et vérification reproductible avec les empreintes des sources", dark=True)
    d.save()
    print(OUT)


if __name__ == "__main__":
    main()
