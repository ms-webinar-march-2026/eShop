"""
Compliance Audit PPTX Generator — eShop
Generates a 12-slide executive presentation + technical appendix.
Run:  python docs/generate_compliance_report.py
Output: docs/eShop_Compliance_Audit_2026-03-19.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from pptx.chart.data import ChartData
from pptx.enum.chart import XL_CHART_TYPE
import copy

# ── Colour palette ────────────────────────────────────────────────────────────
DARK_NAVY   = RGBColor(0x0D, 0x1B, 0x2A)
ACCENT_BLUE = RGBColor(0x00, 0x6E, 0xC7)
LIGHT_BG    = RGBColor(0xF4, 0xF7, 0xFC)
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
CRITICAL    = RGBColor(0xC0, 0x00, 0x00)
HIGH        = RGBColor(0xE3, 0x5B, 0x1E)
MEDIUM      = RGBColor(0xFF, 0xA5, 0x00)
LOW         = RGBColor(0xF5, 0xC5, 0x18)
GOOD        = RGBColor(0x00, 0xB0, 0x50)
GRAY_TEXT   = RGBColor(0x44, 0x44, 0x55)
LIGHT_GRAY  = RGBColor(0xD9, 0xDF, 0xE8)

# ── Helpers ───────────────────────────────────────────────────────────────────

def add_shape(slide, left, top, width, height, fill_color=None, line_color=None):
    from pptx.util import Emu
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(0.75)
    else:
        shape.line.fill.background()
    return shape


def add_text_box(slide, text, left, top, width, height,
                 font_size=12, bold=False, color=None, align=PP_ALIGN.LEFT,
                 wrap=True, italic=False):
    txBox = slide.shapes.add_textbox(
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = color
    return txBox


def header_bar(slide, title, subtitle=None):
    """Dark navy header bar across top of slide."""
    bar = add_shape(slide, 0, 0, 10, 1.15, fill_color=DARK_NAVY)
    add_text_box(slide, title, 0.3, 0.1, 7, 0.6,
                 font_size=22, bold=True, color=WHITE, align=PP_ALIGN.LEFT)
    if subtitle:
        add_text_box(slide, subtitle, 0.3, 0.72, 9.4, 0.38,
                     font_size=11, color=ACCENT_BLUE, align=PP_ALIGN.LEFT)
    # Accent line
    line = add_shape(slide, 0, 1.15, 10, 0.05, fill_color=ACCENT_BLUE)


def score_pill(slide, score, left, top, width=1.3, height=0.7):
    """Colored score badge."""
    if score >= 70:
        color = GOOD
    elif score >= 50:
        color = MEDIUM
    elif score >= 30:
        color = HIGH
    else:
        color = CRITICAL
    pill = add_shape(slide, left, top, width, height, fill_color=color)
    add_text_box(slide, f"{score}/100", left + 0.05, top + 0.07,
                 width - 0.1, height - 0.14,
                 font_size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)


def risk_row(slide, y, label, severity, description, sev_color):
    """Single risk row in a risk table."""
    add_shape(slide, 0.35, y, 1.2, 0.38, fill_color=sev_color)
    add_text_box(slide, severity, 0.35, y + 0.04, 1.2, 0.30,
                 font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, label, 1.65, y, 4.0, 0.38,
                 font_size=10, bold=True, color=DARK_NAVY)
    add_text_box(slide, description, 5.75, y, 3.9, 0.38,
                 font_size=9, color=GRAY_TEXT, wrap=True)


def footer(slide, page_num, total=22):
    add_text_box(slide, f"eShop Compliance Audit · Confidential · March 2026  |  {page_num}/{total}",
                 0.3, 7.2, 9.4, 0.35, font_size=8, color=GRAY_TEXT, align=PP_ALIGN.CENTER)
    add_shape(slide, 0, 7.15, 10, 0.02, fill_color=LIGHT_GRAY)


# ═══════════════════════════════════════════════════════════════════════════════
# Build presentation
# ═══════════════════════════════════════════════════════════════════════════════

prs = Presentation()
prs.slide_width  = Inches(10)
prs.slide_height = Inches(7.5)

blank_layout = prs.slide_layouts[6]  # completely blank

# ══════════════════════════════════════════════════════
# SLIDE 1 — COVER
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)

# Full background
add_shape(slide, 0, 0, 10, 7.5, fill_color=DARK_NAVY)
# Accent stripe
add_shape(slide, 0, 5.5, 10, 0.08, fill_color=ACCENT_BLUE)
# Top blue corner
add_shape(slide, 0, 0, 10, 0.08, fill_color=ACCENT_BLUE)

add_text_box(slide, "CONFIDENTIEL", 0.5, 0.3, 9, 0.5,
             font_size=10, bold=True, color=MEDIUM, align=PP_ALIGN.CENTER)

add_text_box(slide, "eShop — Audit de Conformité", 0.5, 1.2, 9, 0.8,
             font_size=32, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

add_text_box(slide,
             "Sapin II  ·  RGPD  ·  PCI-DSS  ·  Sécurité Applicative",
             0.5, 2.1, 9, 0.6, font_size=16, color=ACCENT_BLUE,
             align=PP_ALIGN.CENTER)

add_text_box(slide,
             "Rapport exécutif destiné au Comité de Direction",
             0.5, 2.85, 9, 0.5, font_size=12, italic=True,
             color=LIGHT_GRAY, align=PP_ALIGN.CENTER)

# Score box
add_shape(slide, 3.8, 3.6, 2.4, 1.15, fill_color=CRITICAL)
add_text_box(slide, "SCORE GLOBAL", 3.8, 3.62, 2.4, 0.38,
             font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text_box(slide, "26 / 100", 3.8, 3.98, 2.4, 0.7,
             font_size=28, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

add_text_box(slide, "Date : 19 mars 2026", 0.5, 5.7, 9, 0.4,
             font_size=10, color=LIGHT_GRAY, align=PP_ALIGN.CENTER)
add_text_box(slide, "Version : 1.0 — Usage interne restreint",
             0.5, 6.1, 9, 0.4, font_size=10, color=LIGHT_GRAY,
             align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════
# SLIDE 2 — TABLE OF CONTENTS
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Sommaire", "Vue d'ensemble du rapport d'audit")
footer(slide, 2)

sections = [
    ("01", "Résumé Exécutif", "Situation, urgence et exposition réglementaire"),
    ("02", "Score Global /100", "Notation par domaine et score composite"),
    ("03", "Carte de Chaleur", "Matrice de conformité — 4 référentiels × 8 domaines"),
    ("04", "Risques CRITIQUES — PCI-DSS", "Données cartes exposées, CVV en base et dans les logs"),
    ("05", "Risques CRITIQUES — Sécurité Applicative", "Clé privée commitée, secrets en dur, OAuth défaillant"),
    ("06", "Risques ÉLEVÉS — RGPD", "Excès de PII dans les JWT, absence de droit à l'effacement"),
    ("07", "Risques ÉLEVÉS — Autorisation & API", "RBAC absent, validation audience JWT désactivée"),
    ("08", "Sapin II — Contrôles anti-corruption", "Piste d'audit insuffisante, absence de workflow d'approbation"),
    ("09", "Plan 30 / 60 / 90 jours", "Roadmap de remédiation priorisée"),
    ("10", "Décisions attendues", "Actions de gouvernance et arbitrages directions"),
    ("11", "Conclusion & Prochaines étapes", "Synthèse et jalons"),
    ("12+", "Annexe Technique", "Registre de risques complet, mapping CVSS, preuves"),
]

y = 1.3
for num, title, desc in sections:
    add_shape(slide, 0.35, y, 0.55, 0.33, fill_color=ACCENT_BLUE)
    add_text_box(slide, num, 0.35, y + 0.02, 0.55, 0.29,
                 font_size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, title, 1.0, y, 3.8, 0.33,
                 font_size=10, bold=True, color=DARK_NAVY)
    add_text_box(slide, desc, 4.9, y, 4.8, 0.33,
                 font_size=9, color=GRAY_TEXT)
    y += 0.42

# ══════════════════════════════════════════════════════
# SLIDE 3 — EXECUTIVE SUMMARY
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Résumé Exécutif",
           "Ce dépôt présente des violations réglementaires graves nécessitant une action immédiate")
footer(slide, 3)

# Left panel
add_shape(slide, 0.3, 1.3, 5.8, 5.6, fill_color=WHITE)
add_text_box(slide, "SITUATION", 0.5, 1.4, 5.5, 0.4,
             font_size=13, bold=True, color=DARK_NAVY)

bullets = [
    ("🔴", "CRITIQUE",  CRITICAL, "4 violations PCI-DSS §3.2.1 / §3.4 directement actionnables en justice"),
    ("🔴", "CRITIQUE",  CRITICAL, "Clé RSA privée (JWT) commitée dans Git — usurpation d'identité possible"),
    ("🔴", "CRITIQUE",  CRITICAL, "CVV stocké en base, propagé dans chaque token JWT et dans les logs"),
    ("🟠", "ÉLEVÉ",     HIGH,     "ValidateAudience=false : tout token est accepté par tous les services"),
    ("🟠", "ÉLEVÉ",     HIGH,     "RequireHttpsMetadata=false : échange de tokens en clair (MITM)"),
    ("🟠", "ÉLEVÉ",     HIGH,     "Aucun endpoint de droit à l'effacement (RGPD Art. 17)"),
    ("🟠", "ÉLEVÉ",     HIGH,     "Ship/Cancel orders accessibles par tout utilisateur authentifié"),
    ("🟡", "MOYEN",     MEDIUM,   "Aucune bannière de consentement cookies (RGPD Art. 7)"),
    ("🟡", "MOYEN",     MEDIUM,   "Aucune politique de rétention des données (ordres, paniers, logs)"),
]
y = 1.9
for icon, sev, col, text in bullets:
    add_shape(slide, 0.4, y, 0.95, 0.3, fill_color=col)
    add_text_box(slide, sev, 0.4, y + 0.03, 0.95, 0.24,
                 font_size=7.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, text, 1.43, y, 4.5, 0.3,
                 font_size=9, color=DARK_NAVY, wrap=True)
    y += 0.38

# Right panel — key metrics
add_shape(slide, 6.3, 1.3, 3.4, 5.6, fill_color=WHITE)
add_text_box(slide, "INDICATEURS CLÉS", 6.45, 1.4, 3.1, 0.4,
             font_size=13, bold=True, color=DARK_NAVY)

metrics = [
    ("18 / 100", "Score PCI-DSS",      CRITICAL),
    ("27 / 100", "Score RGPD",         CRITICAL),
    ("26 / 100", "Score AppSec",       CRITICAL),
    ("40 / 100", "Score Sapin II",     HIGH),
    ("26 / 100", "Score Global",       CRITICAL),
    ("4",        "Risques CRITIQUES",  CRITICAL),
    ("9",        "Risques ÉLEVÉS",     HIGH),
    ("5",        "Risques MOYENS",     MEDIUM),
]
y = 1.9
for val, label, col in metrics:
    add_shape(slide, 6.4, y, 1.3, 0.55, fill_color=col)
    add_text_box(slide, val, 6.4, y + 0.05, 1.3, 0.45,
                 font_size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, label, 7.8, y + 0.1, 1.8, 0.35,
                 font_size=9, color=DARK_NAVY)
    y += 0.65

# ══════════════════════════════════════════════════════
# SLIDE 4 — OVERALL SCORE
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Score Global de Conformité",
           "Notation par domaine — pondération basée sur l'exposition légale et financière")
footer(slide, 4)

# Domain score cards
domains = [
    ("PCI-DSS",         18,  CRITICAL, "CVV stocké, PAN en clair, clé compromise"),
    ("RGPD / CNIL",     27,  CRITICAL, "Pas d'effacement, PII en excès, pas de consentement"),
    ("Sécurité AppSec", 26,  CRITICAL, "Clé commitée, secrets=secret, OAuth 1.0 implicite"),
    ("Sapin II",        40,  HIGH,     "Pas de RBAC admin, pas de workflow approbation"),
]

x_positions = [0.35, 2.75, 5.15, 7.55]
for i, (name, score, col, desc) in enumerate(domains):
    x = x_positions[i]
    add_shape(slide, x, 1.4, 2.2, 3.8, fill_color=WHITE)
    add_shape(slide, x, 1.4, 2.2, 0.45, fill_color=col)
    add_text_box(slide, name, x + 0.05, 1.43, 2.1, 0.38,
                 font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, f"{score}", x + 0.15, 2.0, 1.9, 0.9,
                 font_size=54, bold=True, color=col, align=PP_ALIGN.CENTER)
    add_text_box(slide, "/ 100", x + 0.15, 2.85, 1.9, 0.4,
                 font_size=16, color=GRAY_TEXT, align=PP_ALIGN.CENTER)
    add_text_box(slide, desc, x + 0.1, 3.35, 2.0, 1.7,
                 font_size=8.5, color=GRAY_TEXT, wrap=True, align=PP_ALIGN.CENTER)

# Composite score
add_shape(slide, 3.3, 5.35, 3.4, 1.5, fill_color=CRITICAL)
add_text_box(slide, "SCORE COMPOSITE GLOBAL", 3.3, 5.38, 3.4, 0.45,
             font_size=11, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text_box(slide, "26 / 100", 3.3, 5.8, 3.4, 0.95,
             font_size=36, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Legend
add_text_box(slide,
             "Référentiel de notation :  ≥70 Conforme (vert)  |  50-69 Partiel (orange)  |  "
             "30-49 Insuffisant (rouge clair)  |  <30 Non-conforme critique (rouge)",
             0.35, 6.95, 9.3, 0.4, font_size=8, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════
# SLIDE 5 — COMPLIANCE HEATMAP
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Carte de Chaleur — Conformité Croisée",
           "Rouge foncé = non-conforme critique · Orange = insuffisant · Vert = conforme")
footer(slide, 5)

controls = [
    "Gestion des secrets",
    "Authentification / IAM",
    "Chiffrement données",
    "Journalisation / Audit",
    "Consentement / Droits",
    "Autorisation (RBAC)",
    "Rétention données",
    "Sécurité transport",
]
frameworks = ["PCI-DSS", "RGPD", "Sapin II", "AppSec"]

# Matrix values: (score 0-3, color)
# 0=critical, 1=high, 2=medium, 3=good
matrix = [
    # PCI-DSS, RGPD,  Sapin2, AppSec
    [0, 1, 2, 0],  # Secrets
    [1, 1, 2, 0],  # Auth
    [0, 0, 2, 0],  # Encryption
    [0, 0, 1, 1],  # Logging
    [2, 0, 1, 2],  # Consent/Rights
    [1, 1, 0, 1],  # RBAC
    [2, 1, 1, 2],  # Retention
    [1, 2, 2, 0],  # Transport
]
score_colors = [CRITICAL, HIGH, MEDIUM, GOOD]
score_labels = ["CRITIQUE", "ÉLEVÉ", "MOYEN", "OK"]

# Header row
col_w = 1.55
row_h = 0.45
x0, y0 = 2.7, 1.3

add_shape(slide, 0.35, y0, 2.3, row_h, fill_color=DARK_NAVY)
add_text_box(slide, "Domaine de contrôle", 0.35, y0 + 0.05, 2.3, row_h - 0.1,
             font_size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
for j, fw in enumerate(frameworks):
    add_shape(slide, x0 + j * col_w, y0, col_w - 0.06, row_h, fill_color=DARK_NAVY)
    add_text_box(slide, fw, x0 + j * col_w + 0.03, y0 + 0.05, col_w - 0.12, row_h - 0.1,
                 font_size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

for i, (ctrl, row) in enumerate(zip(controls, matrix)):
    y = y0 + (i + 1) * row_h
    bg = WHITE if i % 2 == 0 else LIGHT_BG
    add_shape(slide, 0.35, y, 2.3, row_h, fill_color=bg)
    add_text_box(slide, ctrl, 0.42, y + 0.05, 2.15, row_h - 0.1,
                 font_size=9, color=DARK_NAVY)
    for j, val in enumerate(row):
        add_shape(slide, x0 + j * col_w + 0.04, y + 0.05,
                  col_w - 0.14, row_h - 0.1, fill_color=score_colors[val])
        add_text_box(slide, score_labels[val],
                     x0 + j * col_w + 0.04, y + 0.08,
                     col_w - 0.14, row_h - 0.16,
                     font_size=7.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

# Legend
y_leg = y0 + (len(controls) + 1) * row_h + 0.1
for idx, (label, col) in enumerate(zip(score_labels, score_colors)):
    add_shape(slide, 1.8 + idx * 1.8, y_leg, 0.35, 0.25, fill_color=col)
    add_text_box(slide, label, 2.2 + idx * 1.8, y_leg + 0.02, 1.3, 0.21,
                 font_size=8, color=GRAY_TEXT)

# ══════════════════════════════════════════════════════
# SLIDE 6 — CRITICAL RISKS — PCI-DSS
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Risques CRITIQUES — PCI-DSS",
           "Violations directes des exigences PCI-DSS v4.0 · Engagement pénal potentiel")
footer(slide, 6)

add_shape(slide, 0.3, 1.3, 9.4, 0.5, fill_color=CRITICAL)
add_text_box(slide,
             "PCI-DSS Score : 18/100 · 4 violations de niveau CRITIQUE · "
             "Pénalités : jusqu'à 100 000 USD/mois + révocation de l'acceptation carte",
             0.4, 1.35, 9.1, 0.38,
             font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

risks_pci = [
    ("CRITIQUE", "CVV stocké en base de données (ApplicationUser)",
     "src/Identity.API/Models/ApplicationUser.cs — SecurityNumber stocké en colonne SQL.\n"
     "PCI DSS §3.2.1 : interdit de stocker le CVV après autorisation, même chiffré.",
     "Supprimer la colonne SecurityNumber. Ne jamais stocker le CVV côté serveur."),
    ("CRITIQUE", "CVV propagé dans chaque token JWT (ProfileService)",
     "src/Identity.API/Services/ProfileService.cs L66 — card_security_number claim injecté.\n"
     "Transit dans navigateur, MAUI, logs OTLP. Violation §3.2.1 + Art. 5 RGPD.",
     "Retirer le claim card_security_number du ProfileService immédiatement."),
    ("CRITIQUE", "Numéro de carte (PAN) en clair en base SQL (PaymentMethod)",
     "src/Ordering.Infrastructure/…/PaymentMethodEntityTypeConfiguration.cs L24 — "
     "CardNumber en VARCHAR(25) sans chiffrement. PCI DSS §3.4 : le PAN doit être "
     "rendu illisible (hash tronqué, chiffrement fort ou tokenisation).",
     "Tokeniser le PAN via un service PCI-certifié (Stripe, Adyen). Supprimer la colonne."),
    ("CRITIQUE", "CVV écrit dans les logs structurés (LoggingBehavior)",
     "src/Ordering.API/Application/Behaviors/LoggingBehavior.cs L9 — {@Command} sérialise "
     "CreateOrderCommand.CardSecurityNumber vers tous les sinks (console, OTLP).\n"
     "PCI DSS §3.2.1 + §10.3.3 : les logs ne doivent pas contenir de données sensibles.",
     "Masquer CardSecurityNumber dans CreateOrderCommand ([LogMasked] ou DTO dédié)."),
]

y = 1.95
for sev, title, evidence, fix in risks_pci:
    add_shape(slide, 0.3, y, 9.4, 1.15, fill_color=WHITE)
    add_shape(slide, 0.3, y, 0.18, 1.15, fill_color=CRITICAL)
    add_text_box(slide, "●", 0.3, y + 0.35, 0.18, 0.45,
                 font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, title, 0.58, y + 0.04, 5.8, 0.35,
                 font_size=10, bold=True, color=CRITICAL)
    add_text_box(slide, evidence, 0.58, y + 0.38, 5.5, 0.65,
                 font_size=8, color=GRAY_TEXT, wrap=True)
    add_shape(slide, 6.2, y + 0.04, 3.4, 1.07, fill_color=RGBColor(0xFF, 0xF0, 0xF0))
    add_text_box(slide, "✅ Action requise :", 6.28, y + 0.06, 3.2, 0.25,
                 font_size=8, bold=True, color=DARK_NAVY)
    add_text_box(slide, fix, 6.28, y + 0.3, 3.2, 0.75,
                 font_size=8, color=DARK_NAVY, wrap=True)
    y += 1.28

# ══════════════════════════════════════════════════════
# SLIDE 7 — CRITICAL RISKS — APPLICATION SECURITY
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Risques CRITIQUES — Sécurité Applicative",
           "OWASP Top 10 · Clé RSA compromise · OAuth défaillant · Score AppSec : 26/100")
footer(slide, 7)

add_shape(slide, 0.3, 1.3, 9.4, 0.5, fill_color=CRITICAL)
add_text_box(slide,
             "OWASP A02 Cryptographic Failures + A07 Identification Failures · "
             "Un attaquant peut forger des tokens admin sans connaître de mot de passe",
             0.4, 1.35, 9.1, 0.38,
             font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

risks_appsec = [
    ("CRITIQUE", "Clé RSA privée commitée dans Git (tempkey.jwk)",
     "src/Identity.API/tempkey.jwk — clé RSA 2048-bit complète (D, P, Q, DP, DQ, QI).\n"
     "Tout accès en lecture au dépôt permet de forger des JWT admin. "
     "KeyManagement.Enabled=false empêche la rotation automatique.",
     "Révoquer & régénérer la clé. Configurer Azure Key Vault. Ajouter tempkey.jwk à .gitignore."),
    ("CRITIQUE", "6 secrets OAuth en dur : ClientSecret = \"secret\"",
     "src/Identity.API/Configuration/Config.cs L52, L82, L118 + WebApp/Extensions L78 "
     "+ WebhookClient/Extensions L54 + ClientApp/Services L15.\n"
     "OWASP A07 : secrets commités = exposition totale à quiconque accède au repo.",
     "Stocker dans Azure Key Vault / Aspire User Secrets. Rotation immédiate."),
    ("CRITIQUE\n+ ÉLEVÉ", "OAuth 2.0 Implicit Grant activé + PKCE désactivé",
     "Config.cs L148 : basketswaggerui, orderingswaggerui, webhooksswaggerui utilisent "
     "GrantTypes.Implicit (supprimé en OAuth 2.1). Config.cs L90 : RequirePkce=false "
     "pour le client webapp. Tokens exposés dans les fragments URL, vulnérables XSS.",
     "Migrer vers Authorization Code + PKCE. Désactiver Implicit Grant."),
    ("ÉLEVÉ", "ValidateAudience=false — cross-service token reuse",
     "src/eShop.ServiceDefaults/AuthenticationExtensions.cs L49.\n"
     "Un token basket est accepté par ordering-api et identity. Élévation de privilèges "
     "possible entre microservices si l'un est compromis.",
     "Activer ValidateAudience=true. Configurer ValidAudiences par service."),
]

y = 1.95
for sev, title, evidence, fix in risks_appsec:
    add_shape(slide, 0.3, y, 9.4, 1.15, fill_color=WHITE)
    add_shape(slide, 0.3, y, 0.18, 1.15, fill_color=CRITICAL)
    add_text_box(slide, title, 0.58, y + 0.04, 5.8, 0.35,
                 font_size=10, bold=True, color=CRITICAL)
    add_text_box(slide, evidence, 0.58, y + 0.38, 5.5, 0.65,
                 font_size=8, color=GRAY_TEXT, wrap=True)
    add_shape(slide, 6.2, y + 0.04, 3.4, 1.07, fill_color=RGBColor(0xFF, 0xF0, 0xF0))
    add_text_box(slide, "✅ Action requise :", 6.28, y + 0.06, 3.2, 0.25,
                 font_size=8, bold=True, color=DARK_NAVY)
    add_text_box(slide, fix, 6.28, y + 0.3, 3.2, 0.75,
                 font_size=8, color=DARK_NAVY, wrap=True)
    y += 1.28

# ══════════════════════════════════════════════════════
# SLIDE 8 — HIGH RISKS — GDPR
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Risques ÉLEVÉS — RGPD / CNIL",
           "Score RGPD : 27/100 · Articles 5, 7, 17, 25 non respectés · "
           "Amende max : 4% CA mondial ou 20M€")
footer(slide, 8)

add_shape(slide, 0.3, 1.3, 9.4, 0.5, fill_color=HIGH)
add_text_box(slide,
             "Risque d'amende CNIL immédiat · Violations structurelles de la minimisation "
             "des données et du droit à l'effacement",
             0.4, 1.35, 9.1, 0.38,
             font_size=10, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

risks_gdpr = [
    ("ÉLEVÉ", "Excès de données personnelles dans les tokens JWT",
     "src/Identity.API/Services/ProfileService.cs L56-104 :\n"
     "Chaque JWT contient adresse complète, n° carte, CVV, téléphone, email.\n"
     "Art. 5(1)(c) RGPD : minimisation — ne collecter que les données strictement nécessaires.\n"
     "Le Basket API n'a besoin que de l'identifiant utilisateur (sub).",
     "Retirer les claims non requis par API. Utiliser des scopes OIDC granulaires."),
    ("ÉLEVÉ", "Absence de droit à l'effacement (Art. 17)",
     "Recherche exhaustive 'gdpr|erasure|DeleteUser|AccountDelete' → 0 résultat.\n"
     "Les données sont réparties sur : Identity DB, Ordering DB (Buyer+PaymentMethod), "
     "Redis (baskets), logs OTLP. Aucune API de suppression orchestrée.",
     "Implémenter un endpoint DELETE /users/{id} qui cascade sur toutes les BDD + Redis."),
    ("MOYEN", "Aucune bannière de consentement cookies",
     "src/WebApp/Components/App.razor — aucun mécanisme de consentement.\n"
     "FooterBar.razor — uniquement '© AdventureWorks'. Program.cs : pas de UseCookiePolicy().\n"
     "Art. 7 RGPD + Directive ePrivacy : consentement préalable requis avant tout cookie non-essentiel.",
     "Intégrer un gestionnaire de consentement (Osano, Cookiebot). Appeler UseCookiePolicy()."),
    ("MOYEN", "Absence de politique de rétention des données",
     "Redis basket : StringSetAsync sans TTL → accumulation infinie.\n"
     "Aucun job de purge pour Order, Buyer, PaymentMethod, Identity.\n"
     "Art. 5(1)(e) : les données ne doivent pas être conservées au-delà de la finalité.",
     "Définir des TTL Redis. Créer des jobs de purge avec rétention configurable par type."),
]

y = 1.95
for sev, title, evidence, fix in risks_gdpr:
    add_shape(slide, 0.3, y, 9.4, 1.1, fill_color=WHITE)
    col = HIGH if sev == "ÉLEVÉ" else MEDIUM
    add_shape(slide, 0.3, y, 0.18, 1.1, fill_color=col)
    add_text_box(slide, title, 0.58, y + 0.04, 5.8, 0.32,
                 font_size=10, bold=True, color=col)
    add_text_box(slide, evidence, 0.58, y + 0.35, 5.5, 0.65,
                 font_size=8, color=GRAY_TEXT, wrap=True)
    add_shape(slide, 6.2, y + 0.04, 3.4, 1.02, fill_color=RGBColor(0xFF, 0xF5, 0xEE))
    add_text_box(slide, "✅ Action requise :", 6.28, y + 0.06, 3.2, 0.25,
                 font_size=8, bold=True, color=DARK_NAVY)
    add_text_box(slide, fix, 6.28, y + 0.29, 3.2, 0.70,
                 font_size=8, color=DARK_NAVY, wrap=True)
    y += 1.23

# ══════════════════════════════════════════════════════
# SLIDE 9 — HIGH RISKS — AUTHORIZATION & API SECURITY
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Risques ÉLEVÉS — Autorisation & Sécurité API",
           "OWASP A01 Broken Access Control · A05 Security Misconfiguration")
footer(slide, 9)

risks_auth = [
    ("ÉLEVÉ", "Ship/Cancel commandes accessibles par tout utilisateur authentifié",
     "src/Ordering.API/Apis/OrdersApi.cs L8-10 :\n"
     "api.MapPut('/cancel', ...) et api.MapPut('/ship', ...) utilisent .RequireAuthorization() "
     "sans vérification de rôle. N'importe quel client peut expédier ou annuler n'importe quelle commande.\n"
     "OWASP A01 : Broken Access Control.",
     "Ajouter RequireAuthorization(\"admin\") ou une policy BasedOrderOwner sur ces endpoints."),
    ("ÉLEVÉ", "RequireHttpsMetadata=false dans tous les services",
     "src/eShop.ServiceDefaults/AuthenticationExtensions.cs L39,\n"
     "src/WebApp/Extensions/Extensions.cs L82, src/WebhookClient/Extensions L58.\n"
     "La découverte OIDC et l'échange de tokens transitent en HTTP → attaque MITM possible "
     "pour injecter une clé de signature malicieuse.",
     "Forcer RequireHttpsMetadata=true dans tous les environnements hors développement local."),
    ("ÉLEVÉ", "Stub de paiement : PaymentSucceeded = true (toujours)",
     "src/PaymentProcessor/appsettings.json L12-14 : PaymentSucceeded: true.\n"
     "Aucune intégration avec un vrai PSP. Toutes les commandes sont marquées payées "
     "sans débit réel. Risque de fraude si déployé en production accidentellement.",
     "Désactiver le stub. Intégrer Stripe/Adyen avec webhook de confirmation de paiement."),
    ("MOYEN", "Absence d'en-têtes de sécurité HTTP sur le WebApp (Blazor)",
     "src/WebApp/Program.cs — aucun middleware CSP, X-Frame-Options, X-Content-Type-Options.\n"
     "src/WebApp/Components/App.razor — pas de meta CSP. Identity.API a ces en-têtes mais "
     "pas le frontend principal.",
     "Ajouter NWebSec ou un middleware custom avec CSP strict, X-Frame-Options: DENY, "
     "X-Content-Type-Options: nosniff, Permissions-Policy."),
]

y = 1.35
for sev, title, evidence, fix in risks_auth:
    add_shape(slide, 0.3, y, 9.4, 1.35, fill_color=WHITE)
    col = HIGH if sev == "ÉLEVÉ" else MEDIUM
    add_shape(slide, 0.3, y, 0.18, 1.35, fill_color=col)
    add_text_box(slide, title, 0.58, y + 0.05, 5.8, 0.35,
                 font_size=10, bold=True, color=col)
    add_text_box(slide, evidence, 0.58, y + 0.38, 5.5, 0.85,
                 font_size=8, color=GRAY_TEXT, wrap=True)
    add_shape(slide, 6.2, y + 0.04, 3.4, 1.27, fill_color=RGBColor(0xFF, 0xF5, 0xEE))
    add_text_box(slide, "✅ Action requise :", 6.28, y + 0.07, 3.2, 0.25,
                 font_size=8, bold=True, color=DARK_NAVY)
    add_text_box(slide, fix, 6.28, y + 0.32, 3.2, 0.90,
                 font_size=8, color=DARK_NAVY, wrap=True)
    y += 1.50

# ══════════════════════════════════════════════════════
# SLIDE 10 — SAPIN II
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Sapin II — Contrôles Anti-Corruption",
           "Score Sapin II : 40/100 · Loi n°2016-1691 · Obligations pour les entreprises > 500 pers. / CA > 100M€")
footer(slide, 10)

# Context box
add_shape(slide, 0.3, 1.35, 9.4, 0.65, fill_color=HIGH)
add_text_box(slide,
             "Sapin II exige : cartographie des risques, procédures d'évaluation des tiers, "
             "code de conduite, formation, piste d'audit financière et dispositif d'alerte.",
             0.45, 1.38, 9.0, 0.58,
             font_size=9.5, color=WHITE, wrap=True, align=PP_ALIGN.LEFT)

# Two columns
add_shape(slide, 0.3, 2.1, 4.6, 4.8, fill_color=WHITE)
add_text_box(slide, "❌  LACUNES IDENTIFIÉES", 0.45, 2.15, 4.35, 0.38,
             font_size=11, bold=True, color=CRITICAL)

gaps = [
    "Ship & Cancel orders : aucun contrôle de rôle (tout utilisateur peut expédier)",
    "Aucun workflow d'approbation pour commandes à valeur élevée",
    "Pas de limite de montant sur les ordres soumis via API",
    "Aucune séparation des responsabilités entre création et validation de commande",
    "Les journaux d'événements domaine ne sont pas persistés en base (uniquement bus)",
    "Aucun canal d'alerte interne (whistleblowing) configuré",
    "Clé JWT compromise = possibilité de créer des commandes fictives au nom de tout utilisateur",
]
y_g = 2.62
for g in gaps:
    add_shape(slide, 0.42, y_g + 0.04, 0.18, 0.22, fill_color=CRITICAL)
    add_text_box(slide, g, 0.68, y_g, 4.1, 0.42,
                 font_size=8.5, color=DARK_NAVY, wrap=True)
    y_g += 0.52

add_shape(slide, 5.1, 2.1, 4.6, 4.8, fill_color=WHITE)
add_text_box(slide, "✅  CONTRÔLES EXISTANTS", 5.25, 2.15, 4.35, 0.38,
             font_size=11, bold=True, color=GOOD)

goods = [
    ("Machine à états commande", "Transitions Submitted→AwaitingValidation→Paid→Shipped "
     "avec événements domaine levés à chaque étape"),
    ("Idempotence des commandes", "IdentifiedCommandHandler empêche la duplication "
     "de commandes (référence financière unique)"),
    ("Masquage du n° de carte", "OrdersApi.cs masque le PAN avant toute utilisation "
     "dans le pipeline (XXXXXXXXXXXX1234)"),
    ("Piste d'audit implicite", "Les events RabbitMQ (OrderStarted, OrderPaid, OrderShipped) "
     "fournissent une traçabilité de flux"),
]
y_g = 2.62
for title_g, desc_g in goods:
    add_shape(slide, 5.22, y_g + 0.04, 0.18, 0.22, fill_color=GOOD)
    add_text_box(slide, title_g, 5.48, y_g, 4.1, 0.25,
                 font_size=8.5, bold=True, color=GOOD)
    add_text_box(slide, desc_g, 5.48, y_g + 0.24, 4.1, 0.45,
                 font_size=8, color=GRAY_TEXT, wrap=True)
    y_g += 0.9

# ══════════════════════════════════════════════════════
# SLIDE 11 — 30 / 60 / 90 DAY PLAN
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Plan de Remédiation 30 / 60 / 90 Jours",
           "Priorisé par exposition légale et financière · Budget estimatif indicatif")
footer(slide, 11)

phases = [
    ("30 JOURS", "Actions immédiates — Stopper l'hémorragie", CRITICAL, 0.3, [
        ("J0-5",  "Révoquer tempkey.jwk — Invalider tous les tokens en circulation"),
        ("J0-5",  "Retirer card_security_number du ProfileService + régénérer les tokens"),
        ("J0-5",  "Remplacer les 6 secrets 'secret' par Azure Key Vault / Aspire secrets"),
        ("J5-15", "Tokeniser le PAN via PSP (Stripe) — supprimer la colonne CardNumber"),
        ("J5-15", "Masquer CardSecurityNumber dans LoggingBehavior + CreateOrderCommand"),
        ("J5-20", "Activer ValidateAudience=true + audiences par microservice"),
        ("J5-20", "RequireHttpsMetadata=true dans tous les environnements non-dev"),
        ("J15-30","Migrer Implicit Grant vers Auth Code + PKCE pour les 3 Swagger UIs"),
    ]),
    ("60 JOURS", "Remédiation structurelle — Réduire la surface d'attaque", HIGH, 3.45, [
        ("J30-40","RBAC sur Ship/Cancel : RequireAuthorization(Roles='admin')"),
        ("J30-40","Activer RequirePkce=true pour le client webapp"),
        ("J30-50","Middleware sécurité WebApp : CSP, X-Frame-Options, HSTS renforcé"),
        ("J40-50","Implémenter endpoint DELETE /api/users/{id} (cascade toutes BDD+Redis)"),
        ("J40-55","Bannière de consentement cookies conforme CNIL (Osano/Cookiebot)"),
        ("J50-60","TTL Redis pour les paniers + job de purge mensuel des ordres archivés"),
        ("J50-60","Activer KeyManagement.Enabled=true dans Duende IdentityServer"),
        ("J50-60","Éliminer les paquets pré-release des projets de production"),
    ]),
    ("90 JOURS", "Conformité durable — Gouvernance & contrôle", MEDIUM, 6.6, [
        ("J60-75","Audit PCI-DSS formel par QSA agréé — obtenir SAQ-D ou rapport ROC"),
        ("J60-75","Cartographie RGPD complète + mise à jour du registre traitements"),
        ("J70-80","Workflow approbation Sapin II pour commandes > seuil (montant à définir)"),
        ("J70-85","Intégration MFA (TOTP/WebAuthn) pour checkout et ops sensibles"),
        ("J75-85","SAST/DAST en CI/CD : OWASP ZAP, Trivy, Semgrep"),
        ("J80-90","Veille réglementaire automatisée + plan de revue trimestrielle"),
    ]),
]

for label, subtitle_p, col, x, items in phases:
    w = 3.1
    add_shape(slide, x, 1.3, w, 0.7, fill_color=col)
    add_text_box(slide, label, x + 0.05, 1.33, w - 0.1, 0.38,
                 font_size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, subtitle_p, x + 0.05, 1.67, w - 0.1, 0.3,
                 font_size=7.5, color=WHITE, italic=True, align=PP_ALIGN.CENTER)
    y = 2.1
    for timing, action in items:
        add_shape(slide, x + 0.05, y + 0.04, 0.7, 0.23, fill_color=col)
        add_text_box(slide, timing, x + 0.05, y + 0.04, 0.7, 0.23,
                     font_size=6.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        add_text_box(slide, action, x + 0.82, y, w - 0.9, 0.34,
                     font_size=8.5, color=DARK_NAVY, wrap=True)
        y += 0.58

# ══════════════════════════════════════════════════════
# SLIDE 12 — DECISIONS EXPECTED
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Décisions Attendues du Comité de Direction",
           "Arbitrages stratégiques nécessaires pour lancer la remédiation")
footer(slide, 12)

decisions = [
    (CRITICAL, "IMMÉDIAT\n(J0-5)", "Autoriser la révocation de la clé JWT de production",
     "La clé tempkey.jwk est compromise. La révocation invalide toutes les sessions actives. "
     "Durée d'interruption estimée : < 30 min. Sans cette action, toute l'infrastructure "
     "d'authentification est compromise."),
    (CRITICAL, "IMMÉDIAT\n(J0-10)", "Allouer une équipe de 3 devs senior pendant 30 jours",
     "8 actions critiques P0 ne peuvent pas être résolues sans ressources dédiées. "
     "Un seul sprint est insuffisant. Recommandation : 1 expert sécurité + 2 devs backend "
     "libérés de toutes autres charges."),
    (HIGH, "J15", "Mandater un QSA PCI-DSS pour audit formal",
     "L'auto-évaluation ne suffit pas pour les niveaux de conformité requis. "
     "Budget estimé : 25-50k€. Prérequis pour accepter des paiements par carte en production."),
    (HIGH, "J30", "Signer un contrat avec un PSP certifié PCI (Stripe ou Adyen)",
     "Le stub PaymentSucceeded=true ne peut pas aller en production. "
     "Migration vers un PSP délègue la conformité PCI-DSS scope et réduit drastiquement "
     "l'exposition (PCI SAQ-A au lieu de SAQ-D)."),
    (MEDIUM, "J45", "Désigner un DPO opérationnel pour piloter la mise en conformité RGPD",
     "Le programme de mise en conformité RGPD (droit à l'effacement, registre, DPO) "
     "requiert une gouvernance dédiée. Budget : selon structure (interne ou externe)."),
    (MEDIUM, "J60", "Valider le budget de mise en conformité globale estimé",
     "Estimation initiale : 80-150k€ (développement + audit QSA + formation + outillage). "
     "À comparer avec les pénalités potentielles : amendes CNIL jusqu'à 20M€ ou "
     "4% CA mondial + pénalités PCI jusqu'à 100k$/mois."),
]

y = 1.35
for col, timing, title_d, desc_d in decisions:
    add_shape(slide, 0.3, y, 9.4, 0.9, fill_color=WHITE)
    add_shape(slide, 0.3, y, 1.0, 0.9, fill_color=col)
    add_text_box(slide, timing, 0.3, y + 0.2, 1.0, 0.5,
                 font_size=8.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, title_d, 1.4, y + 0.05, 4.0, 0.35,
                 font_size=10, bold=True, color=DARK_NAVY)
    add_text_box(slide, desc_d, 1.4, y + 0.4, 8.1, 0.44,
                 font_size=8.5, color=GRAY_TEXT, wrap=True)
    y += 1.01

# ══════════════════════════════════════════════════════
# SLIDE 13 — CONCLUSION
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=DARK_NAVY)
add_shape(slide, 0, 0, 10, 0.08, fill_color=ACCENT_BLUE)
add_shape(slide, 0, 7.42, 10, 0.08, fill_color=ACCENT_BLUE)
footer(slide, 13)

add_text_box(slide, "Conclusion & Prochaines Étapes",
             0.5, 0.6, 9, 0.7,
             font_size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

add_text_box(slide,
             "Ce dépôt présente un niveau de conformité INSUFFISANT pour une mise en production "
             "avec des données de paiement réelles.",
             0.8, 1.5, 8.4, 0.6,
             font_size=13, italic=True, color=RGBColor(0xFF, 0xC8, 0x78),
             align=PP_ALIGN.CENTER, wrap=True)

next_steps = [
    ("☑", "Aujourd'hui", "Communiquer ce rapport aux équipes tech et sponsor executive"),
    ("☑", "Cette semaine", "Décision de révocation de la clé JWT + allocation ressources"),
    ("☑", "Semaine 2", "Sprint de remédiation critique (CVV, secrets, audiences JWT)"),
    ("☑", "Mois 1", "Revue de sécurité hebdomadaire + tableau de bord de conformité"),
    ("☑", "Mois 2", "Audit QSA PCI-DSS + programme RGPD + mise en recette sécurisée"),
    ("☑", "Mois 3", "Validation conformité + autorisation de mise en production"),
]

y = 2.3
for icon, timing, action in next_steps:
    add_shape(slide, 1.5, y, 1.4, 0.38, fill_color=ACCENT_BLUE)
    add_text_box(slide, timing, 1.5, y + 0.04, 1.4, 0.3,
                 font_size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_text_box(slide, action, 3.1, y + 0.04, 6.2, 0.3,
                 font_size=10, color=WHITE)
    y += 0.52

add_text_box(slide,
             "« Chaque jour sans action est un jour d'exposition supplémentaire. »",
             0.5, 5.8, 9, 0.5,
             font_size=11, italic=True, color=RGBColor(0xAA, 0xCC, 0xFF),
             align=PP_ALIGN.CENTER)

add_text_box(slide, "Document préparé par l'équipe Sécurité & Conformité · Mars 2026",
             0.5, 6.3, 9, 0.4, font_size=9, color=GRAY_TEXT,
             align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════════
# APPENDIX TITLE SLIDE
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
add_shape(slide, 0, 0, 10, 3.0, fill_color=DARK_NAVY)
add_shape(slide, 0, 2.95, 10, 0.1, fill_color=ACCENT_BLUE)

add_text_box(slide, "ANNEXE TECHNIQUE", 0.5, 0.9, 9, 0.8,
             font_size=30, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text_box(slide, "Registre de risques complet · Preuves · Mapping réglementaire · "
             "Méthodologie de scoring",
             0.5, 1.8, 9, 0.5, font_size=13, color=ACCENT_BLUE,
             align=PP_ALIGN.CENTER)
add_text_box(slide, "Usage interne — Confidentiel", 0.5, 3.5, 9, 0.5,
             font_size=12, italic=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)
footer(slide, 14)

# ══════════════════════════════════════════════════════
# APPENDIX A — FULL RISK REGISTER
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Annexe A — Registre Complet des Risques",
           "CVSS v3.1 estimé · Règlement / Référence légale · Fichier source")
footer(slide, 15)

headers = ["ID", "Sévérité", "Titre", "Réf. Légale", "Fichier Source", "CVSS"]
col_widths = [0.4, 0.75, 3.2, 1.45, 2.6, 0.6]
x_starts = [0.3]
for cw in col_widths[:-1]:
    x_starts.append(x_starts[-1] + cw + 0.04)

y = 1.35
add_shape(slide, 0.3, y, 9.4, 0.35, fill_color=DARK_NAVY)
for i, (h, x, w) in enumerate(zip(headers, x_starts, col_widths)):
    add_text_box(slide, h, x + 0.04, y + 0.04, w, 0.27,
                 font_size=8.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

risks_register = [
    ("R01","CRITIQUE","CVV en colonne SQL (ApplicationUser)","PCI §3.2.1","Identity.API/Models/ApplicationUser.cs","9.8"),
    ("R02","CRITIQUE","CVV dans claims JWT (ProfileService)","PCI §3.2.1","Identity.API/Services/ProfileService.cs L66","9.6"),
    ("R03","CRITIQUE","PAN en clair en base (PaymentMethod)","PCI §3.4","Ordering.Infrastructure/…/PaymentMethodEntityTypeConfiguration.cs","9.4"),
    ("R04","CRITIQUE","Clé RSA privée dans Git (tempkey.jwk)","OWASP A02","Identity.API/tempkey.jwk","9.9"),
    ("R05","CRITIQUE","ClientSecret='secret' × 6","OWASP A07","Identity.API/Configuration/Config.cs","9.1"),
    ("R06","ÉLEVÉ","CVV dans logs structurés (LoggingBehavior)","PCI §10.3.3","Ordering.API/Application/Behaviors/LoggingBehavior.cs L9","8.5"),
    ("R07","ÉLEVÉ","Implicit Grant (OAuth 2.0 deprecated)","OAuth 2.1","Identity.API/Configuration/Config.cs L148","8.2"),
    ("R08","ÉLEVÉ","PKCE désactivé (RequirePkce=false)","OAuth 2.1","Identity.API/Configuration/Config.cs L90","7.8"),
    ("R09","ÉLEVÉ","ValidateAudience=false","OWASP A07","eShop.ServiceDefaults/AuthenticationExtensions.cs L49","8.0"),
    ("R10","ÉLEVÉ","RequireHttpsMetadata=false","OWASP A02","eShop.ServiceDefaults/AuthenticationExtensions.cs L39","7.5"),
    ("R11","ÉLEVÉ","Ship/Cancel sans contrôle de rôle","OWASP A01","Ordering.API/Apis/OrdersApi.cs L8","8.1"),
    ("R12","ÉLEVÉ","Aucun endpoint droit à l'effacement","RGPD Art.17","Recherche exhaustive → 0 résultat","7.3"),
    ("R13","ÉLEVÉ","Excès PII dans JWT (adresse, carte)","RGPD Art.5(1)(c)","Identity.API/Services/ProfileService.cs L56","7.0"),
    ("R14","ÉLEVÉ","Stub paiement (PaymentSucceeded=true)","Risque business","PaymentProcessor/appsettings.json L12","8.3"),
    ("R15","MOYEN","Pas de bannière consentement cookies","RGPD Art.7","WebApp/Components/App.razor","5.5"),
    ("R16","MOYEN","Pas de politique de rétention","RGPD Art.5(1)(e)","Redis: RedisBasketRepository (no TTL)","5.0"),
    ("R17","MOYEN","Absence de CSP/X-Frame-Options WebApp","OWASP A05","WebApp/Program.cs (aucun middleware)","5.8"),
    ("R18","MOYEN","Absence de workflow approbation Sapin II","Sapin II","N/A","5.2"),
]

sev_map = {"CRITIQUE": CRITICAL, "ÉLEVÉ": HIGH, "MOYEN": MEDIUM, "FAIBLE": LOW}
y = 1.7
for row in risks_register:
    bg = WHITE if risks_register.index(row) % 2 == 0 else LIGHT_BG
    add_shape(slide, 0.3, y, 9.4, 0.28, fill_color=bg)
    for val, x, w in zip(row, x_starts, col_widths):
        col_text = sev_map.get(val, DARK_NAVY)
        bold_flag = val in sev_map
        add_text_box(slide, val, x + 0.02, y + 0.02, w, 0.24,
                     font_size=7.5, color=col_text, bold=bold_flag)
    y += 0.28
    if y > 7.0:
        break  # prevent overflow

# ══════════════════════════════════════════════════════
# APPENDIX B — REGULATORY MAPPING
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Annexe B — Mapping Réglementaire",
           "PCI-DSS v4.0 · RGPD 2016/679 · Sapin II · OWASP Top 10 2021")
footer(slide, 16)

mapping_sections = [
    ("PCI-DSS v4.0", CRITICAL, [
        ("§3.2.1", "Interdiction stockage CVV", "R01, R02, R06 — VIOLATION"),
        ("§3.4",   "PAN lisible → chiffrement/tokenisation requis", "R03 — VIOLATION"),
        ("§6.2.4", "Secure coding (OWASP)", "R07, R08, R09 — INSUFFISANT"),
        ("§8.3",   "MFA pour accès CDE", "Pas de MFA — INSUFFISANT"),
        ("§10.3",  "Sécurité des journaux d'audit", "R06 — VIOLATION"),
        ("§12.3",  "Analyse de risques annuelle", "Non documentée"),
    ]),
    ("RGPD / CNIL", HIGH, [
        ("Art. 5(1)(c)", "Minimisation des données", "R13 — VIOLATION"),
        ("Art. 7",       "Consentement préalable", "R15 — VIOLATION"),
        ("Art. 17",      "Droit à l'effacement", "R12 — VIOLATION"),
        ("Art. 25",      "Protection by design & by default", "Multiple — INSUFFISANT"),
        ("Art. 30",      "Registre des traitements", "Non vérifié — À confirmer"),
        ("Art. 37",      "DPO désigné si nécessaire", "Non confirmé"),
    ]),
    ("Sapin II — Loi 2016-1691", MEDIUM, [
        ("Art. 17 II.2", "Procédures d'évaluation des tiers", "Non implémenté"),
        ("Art. 17 II.4", "Contrôles comptables préventifs", "R11 — INSUFFISANT"),
        ("Art. 17 II.7", "Dispositif d'alerte interne", "Non implémenté"),
        ("Art. 17 II.8", "Dispositif de contrôle et d'évaluation", "Partiel (events domaine)"),
    ]),
    ("OWASP Top 10 2021", ACCENT_BLUE, [
        ("A01", "Broken Access Control", "R11 — Ship/Cancel sans rôle"),
        ("A02", "Cryptographic Failures", "R03, R04, R10 — PAN, clé RSA, HTTP"),
        ("A05", "Security Misconfiguration", "R17 — Pas de CSP"),
        ("A07", "Identification Failures", "R05, R08, R09 — secrets, PKCE, audience"),
    ]),
]

col_x = [0.3, 2.65, 5.0, 7.35]
for idx, (fw_name, col, items) in enumerate(mapping_sections):
    x = col_x[idx]
    add_shape(slide, x, 1.3, 2.28, 0.42, fill_color=col)
    add_text_box(slide, fw_name, x + 0.06, 1.33, 2.15, 0.35,
                 font_size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    y = 1.8
    for ref, obligation, status in items:
        add_shape(slide, x, y, 2.28, 0.78, fill_color=WHITE)
        add_text_box(slide, ref, x + 0.06, y + 0.04, 2.0, 0.24,
                     font_size=8.5, bold=True, color=col)
        add_text_box(slide, obligation, x + 0.06, y + 0.27, 2.0, 0.22,
                     font_size=7.5, color=DARK_NAVY)
        add_text_box(slide, status, x + 0.06, y + 0.48, 2.0, 0.25,
                     font_size=7.5, italic=True, color=GRAY_TEXT)
        y += 0.84

# ══════════════════════════════════════════════════════
# APPENDIX C — SCORING METHODOLOGY
# ══════════════════════════════════════════════════════
slide = prs.slides.add_slide(blank_layout)
add_shape(slide, 0, 0, 10, 7.5, fill_color=LIGHT_BG)
header_bar(slide, "Annexe C — Méthodologie de Notation",
           "Grille d'évaluation · Pondération · Sources de référence")
footer(slide, 17)

# Scoring grid
add_shape(slide, 0.3, 1.3, 9.4, 0.38, fill_color=DARK_NAVY)
cols_s = ["Niveau", "Score", "Critères", "Exemple dans ce dépôt"]
x_s = [0.35, 1.2, 1.85, 5.8]
widths_s = [0.8, 0.6, 3.8, 3.8]
for h, x, w in zip(cols_s, x_s, widths_s):
    add_text_box(slide, h, x + 0.04, 1.33, w, 0.3,
                 font_size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

scoring_rows = [
    ("CRITIQUE 🔴", "0–30",
     "Violation directe d'une obligation légale. Preuve tangible. "
     "Exposition immédiate de données ou accès non autorisé.",
     "CVV en SQL, clé RSA dans Git, secrets hardcodés"),
    ("ÉLEVÉ 🟠", "30–49",
     "Contrôle absent ou insuffisant augmentant significativement le risque. "
     "Exploitation plausible dans le contexte actuel.",
     "ValidateAudience=false, Ship sans RBAC, PKCE désactivé"),
    ("MOYEN 🟡", "50–69",
     "Contrôle partiel. Risque réel mais nécessitant des conditions particulières "
     "ou une combinaison de failles pour être exploité.",
     "Pas de CSP, pas de consentement cookies, pas de rétention"),
    ("FAIBLE 🟢", "70–89",
     "Bonne pratique absente mais impact limité. Recommandation de conformité.",
     "Paquets pré-release, politique de mot de passe par défaut"),
    ("CONFORME ✅", "90–100",
     "Contrôle implémenté, testé, documenté et maintenu.",
     "FluentValidation, AntiforgeryToken, masquage PAN, HSTS"),
]
y = 1.72
for sev_l, score_l, criteria, example in scoring_rows:
    col_bg = WHITE if scoring_rows.index((sev_l, score_l, criteria, example)) % 2 == 0 else LIGHT_BG
    add_shape(slide, 0.3, y, 9.4, 0.6, fill_color=col_bg)
    add_text_box(slide, sev_l, x_s[0] + 0.04, y + 0.08, widths_s[0] - 0.08, 0.44,
                 font_size=8, bold=True, color=DARK_NAVY)
    add_text_box(slide, score_l, x_s[1] + 0.04, y + 0.14, widths_s[1] - 0.08, 0.32,
                 font_size=10, bold=True, color=DARK_NAVY, align=PP_ALIGN.CENTER)
    add_text_box(slide, criteria, x_s[2] + 0.04, y + 0.04, widths_s[2] - 0.08, 0.52,
                 font_size=8, color=GRAY_TEXT, wrap=True)
    add_text_box(slide, example, x_s[3] + 0.04, y + 0.04, widths_s[3] - 0.08, 0.52,
                 font_size=8, color=DARK_NAVY, italic=True, wrap=True)
    y += 0.64

# Weighting table
add_shape(slide, 0.3, 5.35, 9.4, 0.35, fill_color=DARK_NAVY)
add_text_box(slide, "Pondération par domaine dans le score composite",
             0.3, 5.38, 9.4, 0.28,
             font_size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
weights = [
    ("PCI-DSS", "35%", "Exposition financière directe — pénalités, révocation carte"),
    ("RGPD", "30%", "Amende jusqu'à 20M€ ou 4% CA mondial"),
    ("AppSec", "25%", "Surface d'attaque technique — vecteur d'exploitation primaire"),
    ("Sapin II", "10%", "Obligation légale si seuils dépassés"),
]
x_w = [0.35, 1.6, 2.3]
y = 5.75
for dom, w, rationale in weights:
    add_shape(slide, 0.3, y, 9.4, 0.32, fill_color=WHITE if weights.index((dom, w, rationale)) % 2 == 0 else LIGHT_BG)
    add_text_box(slide, dom, 0.5, y + 0.04, 1.2, 0.24, font_size=9, bold=True, color=DARK_NAVY)
    add_text_box(slide, w, 1.8, y + 0.04, 0.6, 0.24, font_size=9, bold=True, color=ACCENT_BLUE, align=PP_ALIGN.CENTER)
    add_text_box(slide, rationale, 2.5, y + 0.04, 7.1, 0.24, font_size=8.5, color=GRAY_TEXT)
    y += 0.34

# ══════════════════════════════════════════════════════
# SAVE
# ══════════════════════════════════════════════════════
import os
out_dir = os.path.dirname(os.path.abspath(__file__))
out_path = os.path.join(out_dir, "eShop_Compliance_Audit_2026-03-19.pptx")
prs.save(out_path)
print(f"✅  Presentation saved to: {out_path}")
print(f"   Slides: {len(prs.slides)}")
