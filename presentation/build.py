"""Generate the course PDF from the archived SPX results."""

import json
from pathlib import Path
import sys
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from course_research.evidence import stability
RESULTS = ROOT / "results"
HISTORY = RESULTS / "historique.json"
PERSISTENCE = RESULTS / "figures" / "historiques" / "02_dependance.png"
OUT = ROOT / "presentation" / "SP500_volatilite_ML.pdf"

W, H = 960, 540
INK, MUTED, ACCENT, CLAY, PAPER, LINE = map(
    HexColor, ("#14283A", "#506678", "#007669", "#9B4423", "#F5F7F6", "#D7E1E3")
)
AQUA = HexColor("#88DAC9")


def decimal(value, digits, *, signed=False):
    """Use a decimal comma and a typographic minus sign in the French deck."""
    sign = "+" if signed else ""
    return f"{value:{sign}.{digits}f}".replace(".", ",").replace("-", "−")


class Deck:
    def __init__(self):
        self.c = Canvas(str(OUT), pagesize=(W, H), invariant=1)
        self.c.setTitle("Prévoir le risque réalisé du S&P 500")
        self.c.setAuthor("Projet collectif de machine learning en finance")
        self.slide = 0

    def text(self, x, top, value, size=17, *, width=820, color=INK, bold=False, right=False):
        style = ParagraphStyle(
            "slide",
            fontName="Helvetica-Bold" if bold else "Helvetica",
            fontSize=size,
            leading=size * 1.21,
            textColor=color,
            alignment=TA_RIGHT if right else TA_LEFT,
        )
        paragraph = Paragraph(escape(value).replace("\n", "<br/>"), style)
        _, height = paragraph.wrap(width, H)
        if top + height > H:
            raise ValueError(f"Texte hors diapositive {self.slide}: {value!r}")
        paragraph.drawOn(self.c, x, H - top - height)
        return top + height

    def line(self, x, top, x2, color=LINE, weight=1, *, bottom=None):
        self.c.setStrokeColor(color)
        self.c.setLineWidth(weight)
        self.c.line(x, H - top, x2, H - (top if bottom is None else bottom))

    def rect(self, x, top, width, height, color):
        self.c.setFillColor(color)
        self.c.rect(x, H - top - height, width, height, fill=1, stroke=0)

    def dot(self, x, top, radius, color):
        self.c.setFillColor(color)
        self.c.circle(x, H - top, radius, stroke=0, fill=1)

    def start(self, theme, title, *, dark=False):
        self.slide += 1
        self.rect(0, 0, W, H, INK if dark else white)
        self.text(50, 29, theme.upper(), 11, bold=True, color=AQUA if dark else ACCENT)
        end = self.text(
            50, 54, title, 36 if self.slide == 1 else 32,
            width=865, bold=True, color=white if dark else INK,
        )
        if end > 100:
            raise ValueError(f"Titre sur plusieurs lignes, diapositive {self.slide}: {title!r}")

    def end(self, scope, *, dark=False):
        tone = AQUA if dark else MUTED
        self.line(50, 499, W - 50, color=tone)
        self.text(50, 511, scope, 10, width=790, color=tone)
        if self.slide > 1:
            self.text(W - 81, 510, f"{self.slide:02d}", 11, width=31, color=tone, right=True)
        self.c.showPage()

    def visual(self, path, x, top, width, height):
        image = ImageReader(str(path))
        iw, ih = image.getSize()
        ratio = min(width / iw, height / ih)
        inset = (width - iw * ratio) / 2
        self.c.drawImage(
            image, x + inset, H - top - ih * ratio,
            width=iw * ratio, height=ih * ratio, mask="auto",
        )

    def note(self, x, top, title, body, width=255):
        offset = self.text(x, top, title, 16, width=width, bold=True, color=ACCENT)
        return self.text(x, offset + 8, body, 16, width=width)

    def table(self, headers, rows, col_widths, *, top=136, step=42, size=16, numeric=False):
        x = 50
        for i, row in enumerate([headers, *rows]):
            y = top + i * step
            if i == 0:
                self.rect(x, y - 6, sum(col_widths), step - 3, PAPER)
            else:
                self.line(x, y - 8, x + sum(col_widths))
            position = x
            for j, (value, width) in enumerate(zip(row, col_widths)):
                end = self.text(
                    position + 11, y, value, size if i else 13,
                    width=width - 22, bold=i == 0, right=numeric and j > 0,
                )
                if end > y + step - 9:
                    raise ValueError(f"Cellule trop haute, diapositive {self.slide}: {value!r}")
                position += width

    def save(self):
        if self.slide != 10:
            raise ValueError(f"Le support doit avoir exactement dix diapositives, pas {self.slide}.")
        self.c.save()


def draw_uncertainty(deck, paired):
    """Plot the two appariements on the same axis using the registered block size."""
    x_left, x_right = 50, 610
    low, high = -.025, .035

    def position(value):
        if not low <= value <= high:
            raise ValueError("Écart archivé hors des bornes du graphique.")
        return x_left + (value - low) / (high - low) * (x_right - x_left)

    keys = (
        ("VIX_increment", "Ridge hybride sans VIX − avec VIX"),
        ("Ridge_direct_vs_VIX_calibrated", "VIX recalibré − Ridge direct avec VIX"),
    )
    for y, (key, label) in zip((216, 328), keys):
        row = paired[key]
        lower, upper = [position(value) for value in row["intervals"]["3"]]
        point = position(row["mean"])
        deck.text(x_left, y - 41, label, 15, width=565, bold=True)
        color = ACCENT if lower > position(0) else MUTED
        deck.line(position(0), y - 16, position(0), MUTED, .8, bottom=y + 12)
        deck.line(lower, y, upper, color, 3)
        deck.dot(point, y, 5, color)
        deck.text(x_left, y + 15, f"Gain moyen {decimal(row['mean'], 5, signed=True)}", 13, width=500, color=color)
    deck.line(x_left, 384, x_right, LINE)
    for value in (-.02, -.01, 0., .01, .02, .03):
        x = position(value)
        deck.line(x, 384, x, MUTED, bottom=390)
        deck.text(x - 20, 398, decimal(value, 2), 11, width=52, color=MUTED)
    deck.text(x_left, 431, "Perte QLIKE de la référence moins celle du modèle comparé", 14, width=565)


def main():
    for path in (HISTORY, PERSISTENCE):
        if not path.is_file():
            raise FileNotFoundError(f"Résultat ou figure requis avant la génération du PDF : {path.relative_to(ROOT)}")

    history = json.loads(HISTORY.read_text(encoding="utf-8"))
    main_metrics = history["main"]["main_metrics"]
    main = history["main"]
    paired = history["paired"]
    dev = history["development"]
    d = Deck()

    d.start("Machine learning en finance", "Prévoir le risque réalisé du S&P 500", dark=True)
    d.text(
        50, 132, "Quelle information améliore la prévision\nde l’amplitude des vingt prochaines séances ?",
        27, width=790, color=white,
    )
    d.line(51, 303, 907, color=AQUA, weight=1.5)
    for step in range(20):
        d.rect(308 + step * 29.3, 299, 8, 8, AQUA)
    for x, title, description in (
        (50, "Passé observé", "Prix et options"),
        (275, "t", "Date de prévision"),
        (647, "t + 20", "Dernière séance de la cible"),
    ):
        d.text(x, 330, title, 17, color=white, bold=True, width=250)
        d.text(x, 359, description, 15, color=AQUA, width=250)
    d.end("Étude sur les clôtures du S&P 500 et les options sur l’indice", dark=True)

    d.start("Données", "SPX relie la cible aux options du VIX")
    d.table(
        ["Série", "Mesure", "Usage"],
        [
            ["S&P 500 chez FRED", "Clôture de l’indice en points", "Rendements de prix hors dividendes"],
            ["VIX chez Cboe", "Volatilité implicite annualisée", "Clôture de la veille de séance"],
            ["VIXCLS chez FRED", "Même VIX redistribué", "Contrôle des clôtures Cboe"],
        ],
        [217, 276, 367], step=54,
    )
    for x, number, label in (
        (50, "2 512", "séances NYSE alignées"),
        (350, "37", "origines de validation"),
        (647, "61", "origines de pseudo-test"),
    ):
        d.text(x, 367, number, 36, bold=True, width=260)
        d.text(x, 416, label, 16, color=MUTED, width=260)
    d.end("Capture du 1/12/2016 au 30/11/2026. Aucune clôture manquante sur les dates communes. Sources FRED et Cboe.")

    d.start("Exploration", "Les grands mouvements se regroupent dans le temps")
    d.visual(PERSISTENCE, 50, 130, 585, 330)
    d.note(656, 148, "Amplitude et direction",
           "L’autocorrélation des carrés motive plusieurs mémoires de prix.")
    d.note(656, 255, "Dépendance de la variance",
           f"ARCH-LM à dix retards donne {decimal(dev['arch_lm']['statistic'], 1)}. Ce test reste indicatif sur une série de marché.")
    d.text(656, 390, "Les chocs extrêmes appellent une lecture prudente des approximations gaussiennes.", 15,
           width=248, color=MUTED)
    d.end("Développement uniquement. 1 200 origines quotidiennes avec cible complète. Source FRED SP500.")

    d.start("Variables", "Une ligne relie le passé aux vingt séances suivantes")
    d.table(
        ["Variable", "Construction", "Hypothèse"],
        [
            ["Amplitude à 5, 20, 60 séances", "Log de la moyenne des carrés", "Niveau récent et persistance"],
            ["Part baissière à 20 séances", "Carrés des baisses / tous les carrés", "Asymétrie après les baisses"],
            ["Mémoire signée", "60 rendements, demi-vie 5, ramenés à l’échelle EWMA", "Direction des mouvements récents"],
            ["VIX retardé", "Log de la variance implicite quotidienne", "Information du marché d’options"],
        ],
        [225, 325, 310], top=127, step=51,
    )
    d.rect(50, 398, 860, 62, PAPER)
    d.text(67, 416, "Cible Y20. Moyenne des vingt carrés de rendements logarithmiques de t + 1 à t + 20.",
           16, width=826, bold=True)
    d.end("Les variables sont construites à partir des informations antérieures à l’horizon prédit.")

    d.start("Modèles", "Comparer la persistance, la régression et les arbres")
    d.table(
        ["Modèle", "Prévision", "Réglage"],
        [
            ["RV20 / EWMA", "Risque récent / lissage exponentiel", "20 séances / décroissance 0,94"],
            ["GARCH(1,1)", "Retour vers une variance de long terme", "Réajusté chaque année"],
            ["VIX seul", "Variance implicite, avec ou sans facteur", "Facteur appris sur le passé"],
            ["OLS / Ridge", "Relation linéaire, coefficients pénalisés pour Ridge", "Pénalité Ridge fixée à 100"],
            ["Forêt / boosting", "Interactions par arbres peu profonds", "Feuille min. 50 / 3 feuilles max."],
        ],
        [204, 349, 307], top=122, step=54,
    )
    d.text(50, 455, "Le Ridge direct prévoit le niveau. Le Ridge hybride apprend un multiplicateur d’EWMA.",
           15, width=861, bold=True)
    d.end("Les modèles supervisés apprennent sur l’échelle logarithmique. Huit réglages comparés en validation.")

    d.start("Évaluation", "Chaque modèle apprend sur des cibles terminées")
    d.line(50, 213, 905, ACCENT, 2)
    for x, dates, title, description, width in (
        (50, "2016–2018", "Former le passé initial", "Construire les entrées puis accumuler des fenêtres futures terminées.", 245),
        (346, "2019–2021", "Choisir les réglages", "37 origines espacées. Sélection sur la perte QLIKE.", 246),
        (641, "2022–2026", "Comparer les modèles", "61 origines espacées. Réajustement des coefficients chaque année.", 265),
    ):
        d.text(x, 166, dates, 27, bold=True, width=width)
        d.text(x, 236, title, 19, bold=True, width=width)
        d.text(x, 275, description, 17, width=width, color=MUTED)
    d.rect(50, 382, 857, 68, PAPER)
    d.text(67, 400, "À chaque mise à jour annuelle, la dernière séance de la cible doit précéder la coupure.", 16, width=818)
    d.end("Normalisation sur l’apprentissage. La grille de vingt séances évite le recouvrement des cibles principales.")

    d.start("Résultats historiques", "Ridge direct mène en QLIKE sur 61 origines")
    method_labels = (
        ("ewma", "EWMA"),
        ("garch", "GARCH(1,1)"),
        ("vix_calibrated", "VIX recalibré seul"),
        ("ridge_h1", "Ridge hybride avec prix seuls"),
        ("ridge_h1_vix", "Ridge hybride avec prix et VIX"),
        ("ridge_direct_h1_vix", "Ridge direct avec prix et VIX"),
        ("rf_h1_vix", "Forêt avec prix et VIX"),
        ("hgb_h1_vix", "Boosting avec prix et VIX"),
    )
    rows = [
        [label, decimal(main_metrics[key]["QLIKE"], 4), f"{decimal(main_metrics[key]['ann_MAE_pp'], 2)} pts"]
        for key, label in method_labels
    ]
    d.table(
        ["Méthode", "QLIKE moyenne ↓", "MAE de volatilité ↓"], rows, [420, 217, 223],
        top=123, step=37, size=16, numeric=True,
    )
    d.text(50, 463, "La forêt mène selon l’erreur absolue en points de volatilité annualisée.", 15, bold=True)
    d.end(f"Pseudo-test rétrospectif 2022–2026. {main['n_main']} dates communes. Source résultats historiques du projet.")

    d.start("Discussion", "L’apport du VIX dépend du modèle de référence")
    draw_uncertainty(d, paired)
    vix = paired["VIX_increment"]
    d.note(655, 150, "Même Ridge, avec VIX",
           f"Le VIX améliore la QLIKE moyenne sur ce pseudo-test et gagne sur {vix['positive']} des {vix['n']} dates.", 245)
    d.note(655, 295, "Face au VIX recalibré",
           "Pour le Ridge direct, l’intervalle du gain comprend zéro. Le classement moyen laisse place à l’incertitude.", 245)
    d.end("Intervalles descriptifs à 95 %, bootstrap circulaire apparié par blocs de trois origines.")

    d.start("Stabilité", "Le gain de la mémoire signée dépend de 2025")
    sensitivity = stability(main, paired["Ridge_direct_vs_VIX_calibrated"]["yearly"])
    d.text(50, 105, "Gain moyen de QLIKE en retirant chaque année à tour de rôle", 16, color=MUTED)
    scenarios = [dict(annee="Aucune", **sensitivity["full"]), *sensitivity["without_year"]]
    d.table(
        ["Année retirée", "Origines restantes", "VIX ajouté", "Mémoire signée", "Direct vs VIX recalibré"],
        [[row["annee"], str(row["n"]),
          *[decimal(row[key], 5, signed=True) for key in ("vix", "signed", "direct")]]
         for row in scenarios],
        [146, 155, 159, 178, 222], top=150, step=36, size=16, numeric=True,
    )
    d.text(50, 418, "L’ajout du VIX au Ridge hybride conserve un gain moyen dans les cinq contrôles.", 16, bold=True)
    d.text(50, 453, "Un gain positif correspond à une QLIKE plus faible pour la variante évaluée.", 15, color=MUTED)
    d.end("Pseudo-test SPX 2022–2026. Moyennes pondérées par le nombre d’origines, à partir de l’archive.")

    d.start("Conclusion", "Ce que l’on peut retenir pour mesurer le risque", dark=True)
    for top, heading, body in (
        (137, "Signal sur SPX", "Le VIX aide le Ridge hybride. GARCH améliore EWMA en QLIKE moyenne."),
        (230, "Référence exigeante", "Le VIX seul, une fois recalibré, reste proche du meilleur score de l’étude."),
        (323, "Question ouverte", "Il reste à tester la courbe sur des données de marché dont l’usage est autorisé."),
    ):
        d.text(50, top, heading, 16, width=220, color=AQUA, bold=True)
        d.text(285, top - 4, body, 19, width=603, color=white)
        d.line(50, top + 69, 906, color=MUTED)
    d.text(50, 446, "La cible mesure l’amplitude des mouvements futurs et peut éclairer le budget de risque.",
           13, width=850, color=AQUA)
    d.end("Sources et méthodes dans le cours du groupe. Références principales Corsi, Bollerslev, Patton et Cboe.", dark=True)
    d.save()
    print(OUT)


if __name__ == "__main__":
    main()
