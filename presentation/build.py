"""Compose the course PDF using the archived SPX results and calendar evidence."""

from datetime import date
from io import BytesIO
import json
from pathlib import Path
import sys
from xml.sax.saxutils import escape

from matplotlib.mathtext import math_to_image
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from run import archived_keys, archived_risk_budget
from course_research.evidence import stability
from course_research.reporting import MODEL_LABELS, PAIRED_MODELS, subtraction_label
RESULTS = ROOT / "results"
HISTORY = RESULTS / "historique.json"
KEYS = RESULTS / "cles_historiques.json"
BUDGET = RESULTS / "budget_risque_spx.json"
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


def session(iso_date):
    return date.fromisoformat(iso_date).strftime("%d/%m/%Y")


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

    def equation(self, x, top, expression, *, width, height):
        image = BytesIO()
        math_to_image(expression, image, format="png", dpi=300, color="#14283A")
        image.seek(0)
        reader = ImageReader(image)
        natural_width, natural_height = reader.getSize()
        scale = min(width / natural_width, height / natural_height)
        self.c.drawImage(reader, x, H - top - scale * natural_height,
                         scale * natural_width, scale * natural_height, mask="auto")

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


def draw_uncertainty(deck, paired, block):
    """Plot the two appariements on the same axis using the registered block size."""
    x_left, x_right = 50, 610
    low, high = -.025, .035

    def position(value):
        if not low <= value <= high:
            raise ValueError("Écart archivé hors des bornes du graphique.")
        return x_left + (value - low) / (high - low) * (x_right - x_left)

    keys = ("VIX_increment", "Ridge_direct_vs_VIX_calibrated")
    for y, key in zip((216, 328), keys):
        row = paired[key]
        lower, upper = [position(value) for value in row["intervals"][str(block)]]
        point = position(row["mean"])
        label = subtraction_label(*PAIRED_MODELS[key])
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


def draw_autocorrelations(deck, autocorrelations):
    """Draw the archived ACF in vector form, with a common signed axis."""
    x_left, x_right, top, bottom = 93, 616, 169, 414
    low, high = -.3, .7
    returns = autocorrelations["return"]
    squares = autocorrelations["squared"]
    if len(returns) != len(squares) or len(returns) < 2:
        raise ValueError("Séries d’autocorrélation mal appariées.")

    def ordinate(value):
        if not low <= value <= high:
            raise ValueError("Autocorrélation hors des bornes du graphique.")
        return top + (high - value) / (high - low) * (bottom - top)

    deck.text(50, 124, "Autocorrélation", 14, width=200, bold=True)
    for level in (-.2, 0., .2, .4, .6):
        y = ordinate(level)
        deck.text(50, y - 7, decimal(level, 1), 11, width=36, color=MUTED, right=True)
        deck.line(x_left, y, x_right, MUTED if level == 0 else LINE)
    x_step = (x_right - x_left) / len(returns)
    zero = ordinate(0)
    for i, (ret, square) in enumerate(zip(returns, squares), 1):
        x = x_left + (i - .5) * x_step
        for value, shift, color in ((ret, -8, MUTED), (square, 1, ACCENT)):
            end = ordinate(value)
            deck.rect(x + shift, min(zero, end), 7, abs(end - zero), color)
        if i in (1, 5, 10, 15, len(returns)):
            deck.text(x - 9, 425, str(i), 11, width=27, color=MUTED)
    deck.text(x_left, 451, "Retard en séances", 13, width=180, color=MUTED)
    for x, label, color in ((265, "Rendements", MUTED), (403, "Rendements au carré", ACCENT)):
        deck.rect(x, 129, 13, 9, color)
        deck.text(x + 19, 124, label, 13, width=195)


def draw_benchmarks(deck, metrics):
    """Rank the selected methods by QLIKE and display their annualized MAE."""
    methods = ("ewma", "garch", "vix_calibrated", "ridge_h1", "ridge_h1_vix",
               "ridge_direct_h1_vix", "ols_h1_vix", "rf_h1_vix", "hgb_h1_vix")
    keys = sorted(methods, key=lambda key: metrics[key]["QLIKE"])
    x_left, x_right, high = 322, 701, .32
    deck.text(50, 119, "Méthode", 14, width=235, bold=True)
    deck.text(x_left, 119, "QLIKE moyenne", 14, width=290, bold=True)
    deck.text(759, 119, "MAE annualisée", 14, width=150, bold=True, right=True)
    for tick in (0., .1, .2, .3):
        x = x_left + tick / high * (x_right - x_left)
        deck.line(x, 157, x, LINE, bottom=430)
        deck.text(x - 12, 432, decimal(tick, 1), 11, width=30, color=MUTED)
    for i, key in enumerate(keys):
        y = 153 + i * 31
        value = metrics[key]["QLIKE"]
        if not 0 <= value <= high:
            raise ValueError("QLIKE archivée hors des bornes du graphique.")
        emphasis = key in ("ridge_h1", "ridge_h1_vix")
        benchmark = key in ("vix_calibrated", "garch")
        deck.text(50, y, MODEL_LABELS[key], 15, width=265, bold=emphasis or benchmark)
        end = x_left + value / high * (x_right - x_left)
        color = ACCENT if emphasis else INK if benchmark else MUTED
        deck.rect(x_left, y + 6, end - x_left, 9, color)
        deck.text(end + 9, y + 1, decimal(value, 4), 13, width=71, color=color, bold=emphasis)
        deck.text(774, y, f"{decimal(metrics[key]['ann_MAE_pp'], 2)} pts", 15,
                  width=135, right=True, bold=key == "rf_h1_vix")


def draw_regimes(deck, regimes):
    """Compare descriptive means using the training-defined annual stress flag."""
    x_left, x_right, low, high = 642, 908, -.026, .046

    def position(value):
        if not low <= value <= high:
            raise ValueError("Résultat par régime hors des bornes du graphique.")
        return x_left + (value - low) / (high - low) * (x_right - x_left)

    zero = position(0)
    deck.text(x_left, 127, "Gain moyen par niveau de risque", 15, width=266, bold=True)
    for group, label, top in (("False", "Autres dates", 171), ("True", "Risque élevé", 289)):
        row = regimes[group]
        deck.text(x_left, top, f"{label} (n = {row['dates']})", 14, width=266, bold=True)
        deck.line(zero, top + 32, zero, MUTED, .7, bottom=top + 92)
        for name, y, color in (
            ("primary_vix", top + 42, ACCENT),
            ("signed_on_downside", top + 72, CLAY),
        ):
            gain = row[name]
            x = position(gain)
            deck.rect(min(x, zero), y + 3, abs(x - zero), 8, color)
            deck.text(x + 5 if gain >= 0 else x - 56, y - 3, decimal(gain, 4, signed=True),
                      11, width=50, color=color, right=gain < 0)
    for x, label, color in ((642, "VIX ajouté", ACCENT), (757, "Mémoire signée", CLAY)):
        deck.rect(x, 407, 11, 8, color)
        deck.text(x + 16, 402, label, 12, width=138)
    deck.text(x_left, 434, "Risque élevé si EWMA dépasse le 75e percentile de l’apprentissage annuel.",
              12, width=266, color=MUTED)


def main():
    for path in (HISTORY, KEYS, BUDGET):
        if not path.is_file():
            raise FileNotFoundError(f"Archive requise pour le PDF : {path.relative_to(ROOT)}")

    history = json.loads(HISTORY.read_text(encoding="utf-8"))
    main_metrics = history["main"]["main_metrics"]
    main = history["main"]
    paired = history["paired"]
    dev = history["development"]
    calendar = json.loads(KEYS.read_text(encoding="utf-8"))["exemple_calendrier"]
    audit = history["input_audit"]
    budget_archive = archived_risk_budget(history, archived_keys(history))
    if budget_archive is None:
        raise ValueError("Le PDF nécessite la preuve du diagnostic de budget SPX.")
    budget = budget_archive["risk_budget"]
    gain_budget = decimal(budget["primary"]["mean_gain_pp"], 3)
    if budget["n"] != main["n_main"]:
        raise ValueError("Origines d’allocation incompatibles avec la grille historique.")
    if calendar["origin"] != main["main_start"]:
        raise ValueError("La date de l’exemple ne correspond pas à la première origine archivée.")
    d = Deck()

    d.start("Machine learning en finance", "Prévoir le risque du S&P 500 à vingt séances", dark=True)
    d.text(
        50, 183, "Les prix passés suffisent-ils à prévoir\nl’amplitude des fluctuations futures ?",
        28, width=790, color=white,
    )
    d.text(50, 296, "Nous mesurons ce que les options apportent à cette prévision.", 19, width=800, color=AQUA)
    d.end("Projet collectif de Master 2, décembre 2026", dark=True)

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
        (50, f"{audit['sessions']:,}".replace(",", " "), "séances NYSE alignées"),
        (350, str(history["validation"]["ridge"][0]["validation_dates"]), "origines de validation"),
        (647, str(main["n_main"]), "origines de pseudo-test"),
    ):
        d.text(x, 367, number, 36, bold=True, width=260)
        d.text(x, 416, label, 16, color=MUTED, width=260)
    d.end(f"Capture du {session(audit['start'])} au {session(audit['end'])}. Clôtures complètes sur XNYS. Sources FRED et Cboe.")

    d.start("Exploration", "Les grands mouvements se regroupent dans le temps")
    draw_autocorrelations(d, dev["autocorrelation"])
    d.note(656, 148, "Amplitude et direction",
           "Les carrés restent corrélés à plusieurs retards. Les rendements signés changent plus souvent de signe d’autocorrélation.")
    d.note(656, 272, "Dépendance de la variance",
           f"À dix retards, la statistique ARCH-LM vaut {decimal(dev['arch_lm']['statistic'], 1)}. Ce diagnostic motive des variables de risque passé.")
    d.text(656, 399, f"L’excès de kurtosis de {decimal(dev['excess_kurtosis'], 1)} signale des extrêmes. "
           "La prévision de leur direction reste une autre question.", 15,
           width=248, color=MUTED)
    d.end(f"Développement uniquement. {dev['n']:,} origines quotidiennes avec cible complète. Source FRED SP500.".replace(",", " ", 1))

    d.start("Variables", "Du passé observé à la cible Y20")
    d.table(
        ["Variable", "Construction", "Hypothèse"],
        [
            ["Amplitude à 5, 20, 60 séances", "Log de la moyenne des carrés", "Niveau récent et persistance"],
            ["Part baissière à 20 séances", "Carrés des baisses / tous les carrés", "Asymétrie après les baisses"],
            ["Mémoire signée", "60 rendements, poids divisés par deux tous les 5 retards, échelle EWMA", "Trajectoire récente des prix"],
            ["VIX retardé", "Log de la variance implicite quotidienne", "Information du marché d’options"],
        ],
        [245, 359, 256], top=112, step=42, size=13.5,
    )
    window_start, _, window_end = calendar["retours_20"].partition(" → ")
    d.text(50, 328, f"Vingt rendements passés du {session(window_start)} au {session(window_end)}",
           15, width=860, bold=True)
    d.line(50, 379, 343, MUTED, 1.5)
    d.line(343, 379, 909, ACCENT, 1.5)
    for x, title, value, color in (
        (50, "VIX retenu", calendar["vix_observe"], MUTED),
        (343, "Origine de prévision", calendar["origin"], INK),
        (909, "Fin de la fenêtre Y20", calendar["cible_fin"], ACCENT),
    ):
        d.dot(x, 379, 4, color)
        right = x == 909
        label_x = x - 264 if right else x
        d.text(label_x, 390, title, 13, color=color, width=264, bold=True, right=right)
        d.text(label_x, 412, session(value), 16, color=INK, width=264, right=right)
    d.equation(50, 437, r"$Y_{20,t}=\frac{1}{20}\sum_{h=1}^{20}r_{t+h}^{,2}$", width=290, height=48)
    d.text(337, 448, f"Vingt rendements, du {session(calendar['cible_debut'])} au "
           f"{session(calendar['cible_fin'])}.", 15, width=555)
    d.end("Source : attestation des clés historiques. Les dates indiquent des séances et documentent la chronologie du calcul.")

    d.start("Modèles", "Ce qu’apprennent OLS, Ridge et les arbres")
    for x, heading, target, formula in (
        (50, "Ridge direct", "Apprend le logarithme de Y20", r"$\widehat{Y}_t=c\,\exp(g_t)$"),
        (493, "Ridge hybride", "Apprend le logarithme du ratio Y20 / EWMA",
         r"$\widehat{Y}_t=v_{\mathrm{EWMA},t}\,c\,\exp(g_t)$"),
    ):
        d.rect(x, 114, 416, 155, PAPER)
        d.text(x + 16, 131, heading, 18, width=384, bold=True)
        d.text(x + 16, 169, target, 17, width=384)
        d.equation(x + 16, 204, formula, width=370, height=44)
    d.text(50, 287, "g est la sortie du modèle et c corrige le retour à l’échelle de variance.", 16, width=861)
    d.line(50, 323, 910)
    for x, title, body in (
        (50, "OLS", "Ajuste une combinaison linéaire des variables en minimisant les carrés des erreurs."),
        (348, "Ridge", f"Freine les grands coefficients. La validation retient une pénalité de {history['selected']['ridge']}."),
        (646, "Forêt et boosting", "La forêt moyenne des arbres. Le boosting ajoute des arbres qui corrigent la prévision."),
    ):
        d.note(x, 344, title, body, width=264)
    d.end("Même correction de niveau sur l’apprentissage seul. Autres modèles et réglages détaillés dans le notebook.")

    d.start("Évaluation", "Chaque modèle apprend sur des cibles terminées")
    d.line(50, 213, 905, ACCENT, 2)
    for x, dates, title, description, width in (
        (50, "2016-2018", "Former le passé initial", "Construire les entrées puis accumuler des fenêtres futures terminées.", 245),
        (346, "2019-2021", "Choisir les réglages", f"{history['validation']['ridge'][0]['validation_dates']} origines espacées. Sélection sur la perte QLIKE.", 246),
        (641, "2022-2026", "Comparer les modèles", f"{main['n_main']} origines espacées. Réajustement des coefficients chaque année.", 265),
    ):
        d.text(x, 166, dates, 27, bold=True, width=width)
        d.text(x, 236, title, 19, bold=True, width=width)
        d.text(x, 275, description, 17, width=width, color=MUTED)
    d.rect(50, 382, 857, 68, PAPER)
    d.text(67, 394, f"Pour l’ajustement du {session(calendar['coupure_annuelle'])}, la dernière cible admise finit "
           f"le {session(calendar['derniere_maturite_train'])}.", 16, width=818)
    d.text(67, 422, "Une cible qui se termine à la date de coupure ou après attend le prochain ajustement.",
           13, width=818, color=MUTED)
    d.end("Normalisation sur l’apprentissage. La grille de vingt séances évite le recouvrement des cibles principales.")

    d.start("Résultats historiques", "Le VIX recalibré reste proche du Ridge direct")
    draw_benchmarks(d, main_metrics)
    d.text(50, 468, "Une valeur plus basse est favorable. La forêt minimise l’erreur absolue annualisée.", 14, bold=True)
    d.end(f"Pseudo-test 2022-2026, {main['n_main']} dates communes. Neuf des quinze méthodes de l’archive du projet.")

    d.start("Discussion", "Le VIX aide le Ridge hybride sur 61 origines")
    block = history["forecast_design"]["bootstrap_block"]
    draw_uncertainty(d, paired, block)
    vix = paired["VIX_increment"]
    d.note(655, 150, "Comparaison principale",
           f"Le VIX améliore la QLIKE moyenne sur ce pseudo-test et gagne sur {vix['positive']} des {vix['n']} dates.", 245)
    d.note(655, 295, "Face au VIX recalibré",
           "Pour le Ridge direct, l’intervalle du gain comprend zéro. Le classement moyen laisse place à l’incertitude.", 245)
    d.end(f"Intervalles descriptifs à 95 %, bootstrap circulaire apparié par blocs de {block} origines.")

    d.start("Stabilité", "Le gain de la mémoire signée dépend de 2025")
    sensitivity = stability(main, paired["Ridge_direct_vs_VIX_calibrated"]["yearly"])
    d.text(50, 127, "Gain moyen après retrait d’une année", 15, width=555, bold=True)
    scenarios = [dict(annee="Aucune", **sensitivity["full"]), *sensitivity["without_year"]]
    without_2025 = next(i for i, row in enumerate(scenarios, start=1) if row["annee"] == "2025")
    d.rect(50, 163 + 36 * without_2025 - 8, 556, 36, PAPER)
    d.table(
        ["Année ôtée", "Dates", "VIX ajouté", "Mémoire signée", "Direct vs VIX recalib."],
        [[row["annee"], str(row["n"]),
          *[decimal(row[key], 5, signed=True) for key in ("vix", "signed", "direct")]]
         for row in scenarios],
        [110, 63, 107, 125, 151], top=163, step=36, size=14, numeric=True,
    )
    draw_regimes(d, main["primary_by_regime"])
    d.text(50, 439, "Sans 2025, le gain de la mémoire signée devient négatif.", 14, width=557, bold=True)
    d.text(50, 467, "Gain positif : QLIKE plus faible pour le modèle comparé.", 12, width=557, color=MUTED)
    d.end("Pseudo-test SPX 2022-2026. Diagnostic descriptif issu des moyennes appariées archivées.")

    d.start("Conclusion", "De la prévision à la décision de portefeuille")
    d.equation(50, 113, r"$w_t=\operatorname{clip}\!\left(\frac{\sigma^*}{\sqrt{252\widehat Y_t}},0,1\right)$",
               width=390, height=55)
    d.equation(498, 113, r"$\min_{w\in\mathcal{W}}\;w^{\mathsf{T}}\Sigma_t w$",
               width=380, height=55)
    d.text(50, 180, "SPY–cash : ajuster l’exposition à une cible de 10 %.", 15, width=416)
    d.text(498, 180, "SPY–BND–GLD : minimiser la variance sous bornes.", 15, width=416)
    d.line(50, 215, 910)
    valuation_path = RESULTS / "portefeuilles_20261205.json"
    if valuation_path.is_file():
        valuation = json.loads(valuation_path.read_text())
        cash = valuation["spy_cash"]["result"]["primary"]
        multi = valuation["multi_asset"]["result"]
        primary = multi["economic"]["primary"]
        rows = [
            ("SPY–cash", cash["ce_difference_bps"], [10000 * v for v in cash["interval_descriptive"]]),
            ("SPY–BND–GLD", primary["ce_gain_bps"], primary["interval_descriptive_bps"]),
        ]
        d.text(50, 230, "Équivalent certain net annualisé, Ridge direct moins VIX recalibré (pb)", 16, bold=True)
        left, right = min(a[0] for _, _, a in rows), max(a[1] for _, _, a in rows)
        position = lambda v: 250 + (v - left) / (right - left) * 517
        d.line(position(0), 275, position(0), MUTED, bottom=377)
        for i, (name, gain, (lower, upper)) in enumerate(rows):
            y = 302 + 60 * i
            tone = ACCENT if gain >= 0 else CLAY
            d.text(50, y - 11, name, 16, width=180)
            d.line(position(lower), y, position(upper), tone, 2.5)
            d.dot(position(gain), y, 4, tone)
            for bound in (lower, upper):
                d.text(position(bound) - 25, y + 9, decimal(bound, 1, signed=True),
                       10, width=50, color=MUTED, right=False)
            d.text(790, y - 11, decimal(gain, 2, signed=True), 16, width=112, color=tone, right=True)
        d.text(position(0) - 6, 384, "0", 11, width=30, color=MUTED)
        d.text(50, 407, f"Les poids changent sur {multi['decision']['n_changed']} décisions sur {main['n_main']}. "
               "Les deux intervalles économiques couvrent zéro.", 15, width=860)
        footer = "Deux backtests locaux sur 61 blocs. Frais de 5 pb. Résultats agrégés du 5 décembre 2026."
    else:
        d.note(50, 236, "Sur les 61 blocs SPX",
               f"Le Ridge direct réduit de {gain_budget} point l’erreur face au VIX recalibré. "
               "L’intervalle descriptif couvre zéro.", 399)
        d.note(498, 236, "Deux applications en portefeuille",
               "Les backtests locaux comparent la richesse, le risque et les frais sous les mêmes règles. "
               "Leurs résultats détaillés accompagnent le dossier local.", 403)
        footer = "Contrôle SPX public et deux backtests locaux distincts. Détail des conventions dans le cours."
    d.text(50, 463, "Décision : garder le VIX recalibré comme référence d’allocation.", 15, bold=True)
    d.end(footer)
    d.save()
    print(OUT)


if __name__ == "__main__":
    main()
