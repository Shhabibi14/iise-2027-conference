from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "iise-2027-presentation.pptx"
FIGURE = ROOT / "code" / "results" / "figure_cost_vs_incorrect_reuse.png"

NAVY = RGBColor(18, 45, 68)
TEAL = RGBColor(24, 140, 140)
BLUE = RGBColor(67, 129, 177)
ORANGE = RGBColor(238, 145, 54)
GREEN = RGBColor(71, 145, 100)
RED = RGBColor(196, 82, 82)
LIGHT = RGBColor(246, 248, 250)
MID = RGBColor(220, 228, 234)
DARK = RGBColor(38, 48, 56)
WHITE = RGBColor(255, 255, 255)
GRAY = RGBColor(105, 115, 123)


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def add_box(slide, x, y, w, h, fill, radius=True, line=None):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape


def add_text(slide, text, x, y, w, h, size=20, color=DARK, bold=False,
             align=PP_ALIGN.LEFT, font="Aptos", valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.margin_left = Inches(0)
    tf.margin_right = Inches(0)
    tf.margin_top = Inches(0)
    tf.margin_bottom = Inches(0)
    tf.vertical_anchor = valign
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    return box


def add_rich_text(slide, lines, x, y, w, h, size=18, color=DARK,
                  bullet=True, spacing=8):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0)
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Aptos"
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(spacing)
        p.level = 0
        if bullet:
            p.text = "•  " + p.text
    return box


def add_title(slide, title, subtitle=None, number=None):
    add_text(slide, title, 0.65, 0.38, 11.7, 0.55, size=28, color=NAVY, bold=True)
    add_box(slide, 0.65, 1.02, 0.75, 0.055, TEAL, radius=False)
    if subtitle:
        add_text(slide, subtitle, 1.55, 0.95, 10.8, 0.32, size=12, color=GRAY)
    if number is not None:
        add_text(slide, f"{number:02d}", 12.25, 0.45, 0.45, 0.3, size=10,
                 color=GRAY, align=PP_ALIGN.RIGHT)


def add_footer(slide):
    add_text(slide, "IISE Annual Conference & Expo 2027", 0.65, 7.12, 5.5, 0.18,
             size=8, color=GRAY)


def new_slide():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = WHITE
    return slide


def takeaway(slide, text):
    add_box(slide, 0.65, 6.62, 12.03, 0.38, NAVY, radius=True)
    add_text(slide, text, 0.87, 6.69, 11.58, 0.22, size=12,
             color=WHITE, bold=True, valign=MSO_ANCHOR.MIDDLE)


# 1 — Title
slide = new_slide()
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = NAVY
add_box(slide, 0, 0, 13.333, 0.12, TEAL, radius=False)
add_text(slide, "Risk-Aware and Cost-Effective Validation", 0.75, 1.45, 11.8, 0.75,
         size=34, color=WHITE, bold=True)
add_text(slide, "of Manufacturing Knowledge Across\nChanging Production Systems",
         0.75, 2.25, 11.6, 1.25, size=30, color=WHITE, bold=True)
add_text(slide, "IISE Annual Conference & Expo 2027", 0.75, 4.45, 8.0, 0.38,
         size=17, color=RGBColor(195, 220, 224), bold=True)
add_text(slide, "Author names and affiliations", 0.75, 5.05, 6.5, 0.32,
         size=15, color=WHITE)
add_text(slide, "Louisville, Kentucky • May 22–25, 2027", 0.75, 5.48, 7.0, 0.32,
         size=13, color=RGBColor(195, 220, 224))

# 2 — Problem
slide = new_slide()
add_title(slide, "The post-change knowledge problem", "When inherited facts meet a new system", 2)
add_text(slide, "A production line accumulates operational knowledge.", 0.75, 1.38, 11.8, 0.45,
         size=22, color=DARK, bold=True)
for x, title, body, color in [
    (0.75, "Upgrade", "New robots,\ncontrols or sensors", BLUE),
    (3.25, "Reconfigure", "Changed layout,\nsequence or staffing", TEAL),
    (5.75, "Relocate", "New facility,\nsupplier or climate", ORANGE),
]:
    add_box(slide, x, 2.05, 2.18, 1.7, LIGHT, radius=True)
    add_box(slide, x, 2.05, 2.18, 0.12, color, radius=False)
    add_text(slide, title, x + 0.18, 2.35, 1.82, 0.35, size=18, color=NAVY, bold=True)
    add_text(slide, body, x + 0.18, 2.82, 1.82, 0.72, size=15, color=DARK)

add_text(slide, "Then a decision-maker must choose:", 8.55, 1.98, 4.1, 0.38,
         size=18, color=DARK, bold=True)
add_box(slide, 8.55, 2.48, 3.72, 0.72, RGBColor(232, 247, 244), radius=True)
add_text(slide, "Reuse automatically", 8.78, 2.70, 3.25, 0.25, size=16, color=GREEN, bold=True)
add_box(slide, 8.55, 3.35, 3.72, 0.72, RGBColor(249, 237, 223), radius=True)
add_text(slide, "Validate every item", 8.78, 3.57, 3.25, 0.25, size=16, color=ORANGE, bold=True)
add_box(slide, 8.55, 4.22, 3.72, 0.72, RGBColor(235, 241, 246), radius=True)
add_text(slide, "Selectively verify", 8.78, 4.44, 3.25, 0.25, size=16, color=BLUE, bold=True)
add_rich_text(slide, [
    "Wrong reuse creates production risk",
    "Blanket revalidation consumes ramp-up time",
    "Item-level uncertainty is coupled by operating conditions",
], 0.75, 4.55, 7.3, 1.55, size=16)
takeaway(slide, "Core need: decide what to reuse, verify, discard, or escalate—under a strict ramp-up budget.")
add_footer(slide)

# 3 — Research question
slide = new_slide()
add_title(slide, "Research question and contribution", "An integrated, item-level decision framework", 3)
add_box(slide, 0.75, 1.45, 12.0, 1.05, LIGHT, radius=True)
add_text(slide,
         "Which knowledge items should remain trusted, and which verification activity\nis worth the next unit of time and budget?",
         1.05, 1.70, 11.4, 0.62, size=21, color=NAVY, bold=True, align=PP_ALIGN.CENTER)

contributions = [
    ("1", "Change characterization", "Normalized factor differences"),
    ("2", "Knowledge coupling", "Bipartite item–factor graph"),
    ("3", "Binary trust model", "Noisy-OR Bayesian posterior"),
    ("4", "Cost-aware agent", "Risk reduction per verification cost"),
]
for i, (num, title, body) in enumerate(contributions):
    x = 0.75 + i * 3.05
    add_box(slide, x, 3.05, 2.72, 2.15, WHITE, radius=True, line=MID)
    add_box(slide, x + 0.18, 3.25, 0.52, 0.52, TEAL, radius=True)
    add_text(slide, num, x + 0.18, 3.34, 0.52, 0.22, size=15,
             color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, title, x + 0.18, 3.95, 2.36, 0.35, size=16, color=NAVY, bold=True)
    add_text(slide, body, x + 0.18, 4.42, 2.36, 0.50, size=13, color=GRAY)
takeaway(slide, "Contribution: one framework links evidence sharing, heterogeneous verification, and asymmetric production risk.")
add_footer(slide)

# 4 — Framework pipeline
slide = new_slide()
add_title(slide, "Integrated framework", "From production change to a ramp-up handoff", 4)
steps = [
    ("1", "Characterize", "Source vs. target factors"),
    ("2", "Map", "Knowledge items to conditions"),
    ("3", "Infer", "Update graph-coupled trust"),
    ("4", "Act", "Choose verification by value"),
    ("5", "Decide", "Reuse, discard, or escalate"),
]
for i, (num, title, body) in enumerate(steps):
    x = 0.65 + i * 2.52
    color = [BLUE, TEAL, ORANGE, GREEN, NAVY][i]
    add_box(slide, x, 2.25, 2.10, 2.25, LIGHT, radius=True)
    add_box(slide, x + 0.68, 1.92, 0.74, 0.74, color, radius=True)
    add_text(slide, num, x + 0.68, 2.11, 0.74, 0.22, size=16,
             color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, title, x + 0.13, 3.15, 1.84, 0.35, size=17,
             color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, body, x + 0.13, 3.72, 1.84, 0.58, size=13,
             color=GRAY, align=PP_ALIGN.CENTER)
    if i < 4:
        add_text(slide, "›", x + 2.14, 3.13, 0.30, 0.40, size=24,
                 color=GRAY, bold=True, align=PP_ALIGN.CENTER)
takeaway(slide, "The policy operates sequentially while the 10-day ramp-up horizon and 500-CU budget remain.")
add_footer(slide)

# 5 — Change characterization
slide = new_slide()
add_title(slide, "Step 1: characterize the change", "Operating factors convert differences into uncertainty", 5)
add_box(slide, 0.75, 1.42, 4.2, 4.75, LIGHT, radius=True)
add_text(slide, "Normalized difference", 1.05, 1.75, 3.6, 0.35, size=17, color=NAVY, bold=True)
add_text(slide, "δ₟ = min(1, |target − source| / scale₟)", 1.05, 2.25, 3.6, 0.55,
         size=18, color=TEAL, bold=True)
add_text(slide, "Examples", 1.05, 3.15, 3.6, 0.30, size=15, color=GRAY, bold=True)
add_rich_text(slide, [
    "Robot cycle time: 0.70",
    "Crew experience: 1.00",
    "Supplier grade: 0.00",
    "Humidity: 0.38",
], 1.05, 3.58, 3.4, 1.55, size=15)

add_text(slide, "Illustrative change profile", 5.35, 1.42, 6.8, 0.35, size=17, color=NAVY, bold=True)
headers = ["Factor", "Source", "Target", "Scale", "δ"]
rows = [
    ["Robot cycle time", "4.1 s", "3.4 s", "1.0 s", "0.70"],
    ["Crew experience", "7.2 y", "2.1 y", "5.0 y", "1.00"],
    ["Supplier grade", "A", "A", "2", "0.00"],
    ["Humidity", "45%", "60%", "40 pts", "0.38"],
]
col_x = [5.35, 7.65, 9.05, 10.45, 11.65]
col_w = [2.15, 1.25, 1.25, 1.05, 0.95]
for j, h in enumerate(headers):
    add_box(slide, col_x[j], 2.05, col_w[j], 0.46, NAVY, radius=False)
    add_text(slide, h, col_x[j] + 0.05, 2.17, col_w[j] - 0.10, 0.20,
             size=11, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
for i, row in enumerate(rows):
    y = 2.51 + i * 0.68
    fill = LIGHT if i % 2 == 0 else WHITE
    for j, value in enumerate(row):
        add_box(slide, col_x[j], y, col_w[j], 0.68, fill, radius=False, line=MID)
        add_text(slide, value, col_x[j] + 0.05, y + 0.21, col_w[j] - 0.10, 0.22,
                 size=12, color=DARK, align=PP_ALIGN.CENTER)
takeaway(slide, "A simple, auditable change score becomes the prior uncertainty for each operating factor.")
add_footer(slide)

# 6 — Graph and trust model
slide = new_slide()
add_title(slide, "Steps 2–3: couple evidence through the knowledge graph", "One trial can update several related items", 6)
add_box(slide, 0.75, 1.45, 5.25, 4.85, RGBColor(248, 250, 252), radius=True)
factor_names = ["Robot\nspeed", "Crew\nexperience", "Supplier\ngrade", "Maintenance\nquality", "Humidity"]
item_names = ["I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8"]
for i, name in enumerate(factor_names):
    y = 1.78 + i * 0.82
    add_box(slide, 1.05, y, 1.30, 0.50, NAVY, radius=True)
    add_text(slide, name, 1.10, y + 0.10, 1.20, 0.30, size=10,
             color=WHITE, bold=True, align=PP_ALIGN.CENTER)
for i, name in enumerate(item_names):
    x = 3.15 + (i % 4) * 0.60
    y = 1.90 + (i // 4) * 1.65
    add_box(slide, x, y, 0.42, 0.42, TEAL, radius=True)
    add_text(slide, name, x, y + 0.11, 0.42, 0.16, size=9,
             color=WHITE, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, "5 factors", 1.05, 5.85, 1.30, 0.24, size=11, color=GRAY, align=PP_ALIGN.CENTER)
add_text(slide, "8 knowledge items", 3.15, 5.85, 2.40, 0.24, size=11, color=GRAY, align=PP_ALIGN.CENTER)

add_box(slide, 6.35, 1.45, 6.45, 1.15, RGBColor(235, 244, 248), radius=True)
add_text(slide, "Factor prior", 6.68, 1.70, 1.45, 0.28, size=14, color=NAVY, bold=True)
add_text(slide, "Pr(Z₍f₎ = 1) = 1 − δ₍f₎", 8.15, 1.70, 4.25, 0.28,
         size=18, color=TEAL, bold=True)
add_box(slide, 6.35, 2.82, 6.45, 1.15, RGBColor(241, 247, 244), radius=True)
add_text(slide, "Item validity", 6.68, 3.07, 1.45, 0.28, size=14, color=NAVY, bold=True)
add_text(slide, "Pr(Vₖ = 1 | Z) = ∏(1 − wₖ₍f₎(1 − Z₍f₎))", 8.15, 3.07, 4.25, 0.28,
         size=15, color=GREEN, bold=True)
add_box(slide, 6.35, 4.19, 6.45, 1.15, RGBColor(253, 246, 237), radius=True)
add_text(slide, "Evidence update", 6.68, 4.44, 1.65, 0.28, size=14, color=NAVY, bold=True)
add_text(slide, "Bayes update + factor-credit back-propagation", 8.15, 4.44, 4.25, 0.28,
         size=15, color=ORANGE, bold=True)
takeaway(slide, "Graph coupling makes evidence transferable: one test reshapes trust in every item sharing the affected factors.")
add_footer(slide)

# 7 — Verification menu
slide = new_slide()
add_title(slide, "Heterogeneous verification menu", "Not every verification activity is a measurement", 7)
activities = [
    ("Trial run", "100 CU", "1 item", "8 h", BLUE),
    ("Shadow mode", "20 CU", "All pending", "24 h", TEAL),
    ("Formula re-derivation", "2 CU", "1 item", "0.25 h", ORANGE),
    ("Expert judgment", "10 CU/item", "Up to 3 items", "0.5 h/item", GREEN),
]
for i, (title, cost, coverage, latency, color) in enumerate(activities):
    x = 0.75 + (i % 2) * 6.05
    y = 1.48 + (i // 2) * 2.25
    add_box(slide, x, y, 5.62, 1.85, LIGHT, radius=True)
    add_box(slide, x, y, 0.12, 1.85, color, radius=False)
    add_text(slide, title, x + 0.34, y + 0.27, 3.20, 0.32,
             size=17, color=NAVY, bold=True)
    add_text(slide, cost, x + 3.75, y + 0.27, 1.45, 0.32,
             size=17, color=color, bold=True, align=PP_ALIGN.RIGHT)
    add_text(slide, f"Coverage  {coverage}", x + 0.34, y + 0.88, 2.45, 0.28,
             size=12, color=DARK)
    add_text(slide, f"Latency  {latency}", x + 2.92, y + 0.88, 2.28, 0.28,
             size=12, color=DARK)
    add_text(slide,
             "Pass likelihood" if i != 2 else "Factor-level Gaussian fuse",
             x + 0.34, y + 1.32, 4.86, 0.24, size=11, color=GRAY)
takeaway(slide, "The agent compares heterogeneous evidence sources—not only homogeneous sensors.")
add_footer(slide)

# 8 — Decision agent
slide = new_slide()
add_title(slide, "Step 4: choose the next verification", "Maximize expected risk reduction per unit cost", 8)
add_box(slide, 0.75, 1.55, 5.15, 1.12, RGBColor(235, 243, 248), radius=True)
add_text(slide, "Per-item decision risk", 1.05, 1.76, 2.20, 0.28, size=15, color=NAVY, bold=True)
add_text(slide, "r(k) = min[(1−pₖ)cWU, pₖcWD, cE]", 1.05, 2.16, 4.55, 0.32,
         size=16, color=BLUE, bold=True)
add_box(slide, 6.30, 1.55, 6.50, 1.12, RGBColor(241, 248, 246), radius=True)
add_text(slide, "Activity selection", 6.62, 1.76, 2.20, 0.28, size=15, color=NAVY, bold=True)
add_text(slide, "a* = argmax  [Rₜₒₜ − E(Rₜₒₜ | e)] / cₐ", 6.62, 2.16, 5.78, 0.32,
         size=16, color=TEAL, bold=True)

cost_cards = [
    ("100", "Wrong reuse", "cWU", RED),
    ("25", "Wrong discard", "cWD", ORANGE),
    ("15", "Escalation", "cE", GREEN),
]
for i, (value, label, symbol, color) in enumerate(cost_cards):
    x = 0.75 + i * 2.30
    add_box(slide, x, 3.25, 2.05, 1.45, LIGHT, radius=True)
    add_text(slide, value, x + 0.15, 3.50, 0.65, 0.42, size=24, color=color, bold=True)
    add_text(slide, "CU", x + 0.82, 3.59, 0.55, 0.22, size=11, color=GRAY)
    add_text(slide, label, x + 0.15, 4.08, 1.70, 0.28, size=13, color=NAVY, bold=True)
    add_text(slide, symbol, x + 1.55, 3.50, 0.34, 0.22, size=11, color=GRAY, align=PP_ALIGN.RIGHT)

add_box(slide, 7.75, 3.25, 5.05, 1.45, NAVY, radius=True)
add_text(slide, "Commitment thresholds", 8.05, 3.50, 4.45, 0.30,
         size=15, color=WHITE, bold=True)
add_text(slide, "Escalate  if  0.20 < pₖ < 0.85", 8.05, 4.03, 4.45, 0.28,
         size=16, color=WHITE)
takeaway(slide, "Asymmetric costs make uncertainty valuable: avoiding wrong reuse dominates when the horizon expires.")
add_footer(slide)

# 9 — Testbed
slide = new_slide()
add_title(slide, "Experimental testbed", "Five-station serial line; oracle-truth comparison", 9)
add_text(slide, "S1: equipment upgrade", 0.75, 1.42, 4.4, 0.38, size=20, color=NAVY, bold=True)

stations = [("S1", "1.8"), ("S2", "2.4"), ("S3", "1.9"), ("S4", "2.5"), ("S5", "1.7")]
for i, (name, time) in enumerate(stations):
    x = 0.75 + i * 2.20
    add_box(slide, x, 2.05, 1.55, 1.15, LIGHT, radius=True)
    add_text(slide, name, x + 0.15, 2.25, 1.25, 0.28, size=18, color=NAVY, bold=True,
             align=PP_ALIGN.CENTER)
    add_text(slide, f"{time} min", x + 0.15, 2.72, 1.25, 0.22, size=12,
             color=GRAY, align=PP_ALIGN.CENTER)
    if i < 4:
        add_text(slide, "→", x + 1.58, 2.38, 0.50, 0.28, size=20,
                 color=GRAY, bold=True, align=PP_ALIGN.CENTER)

add_box(slide, 0.75, 3.75, 5.55, 1.92, RGBColor(247, 249, 251), radius=True)
add_text(slide, "Ground truth", 1.05, 4.02, 2.0, 0.28, size=15, color=NAVY, bold=True)
add_rich_text(slide, [
    "70% retained oracle edges",
    "30% structural mismatch",
    "Two hidden factors unseen by the method",
], 1.05, 4.45, 4.75, 1.08, size=13)

add_box(slide, 6.75, 1.42, 6.05, 4.25, NAVY, radius=True)
add_text(slide, "Evaluation design", 7.08, 1.78, 5.4, 0.35, size=17, color=WHITE, bold=True)
metrics = [
    ("50", "change instances"),
    ("10", "replications"),
    ("500", "runs per policy"),
    ("500 CU", "equal budget"),
]
for i, (value, label) in enumerate(metrics):
    y = 2.38 + i * 0.72
    add_text(slide, value, 7.08, y, 1.20, 0.30, size=18, color=RGBColor(133, 205, 199), bold=True)
    add_text(slide, label, 8.42, y + 0.03, 3.75, 0.28, size=14, color=WHITE)
takeaway(slide, "The method is tested against an independent noisy-OR oracle—not against its own graph.")
add_footer(slide)

# 10 — Results
slide = new_slide()
add_title(slide, "Results: cost–risk frontier", "500 runs per policy at equal budget", 10)
slide.shapes.add_picture(str(FIGURE), Inches(0.65), Inches(1.35), width=Inches(7.85), height=Inches(5.15))
add_box(slide, 8.65, 1.45, 4.12, 1.22, RGBColor(235, 244, 248), radius=True)
add_text(slide, "33% lower total cost", 8.95, 1.72, 3.52, 0.32,
         size=20, color=BLUE, bold=True)
add_text(slide, "vs. Full revalidation", 8.95, 2.14, 3.52, 0.24, size=12, color=GRAY)
add_box(slide, 8.65, 2.88, 4.12, 1.22, RGBColor(241, 248, 246), radius=True)
add_text(slide, "3.8× lower incorrect reuse", 8.95, 3.15, 3.52, 0.32,
         size=19, color=TEAL, bold=True)
add_text(slide, "vs. Max uncertainty", 8.95, 3.57, 3.52, 0.24, size=12, color=GRAY)
add_box(slide, 8.65, 4.31, 4.12, 1.22, RGBColor(253, 246, 237), radius=True)
add_text(slide, "6× higher escalation", 8.95, 4.58, 3.52, 0.32,
         size=20, color=ORANGE, bold=True)
add_text(slide, "vs. No-sharing ablation", 8.95, 5.00, 3.52, 0.24, size=12, color=GRAY)
takeaway(slide, "The proposed policy occupies the safer end of the verification frontier.")
add_footer(slide)

# 11 — Detailed comparison
slide = new_slide()
add_title(slide, "Policy comparison", "Mean outcomes under S1", 11)
headers = ["Policy", "Total cost", "Incorrect reuse", "Escalation"]
rows = [
    ("Proposed", "406.8", "0.016", "0.522"),
    ("Full revalidation", "604.5", "0.030", "0.639"),
    ("No sharing", "247.6", "0.016", "0.089"),
    ("Random", "591.8", "0.028", "0.694"),
    ("Max uncertainty", "251.3", "0.061", "0.631"),
]
col_x = [0.75, 5.20, 7.55, 10.20]
col_w = [4.25, 2.15, 2.45, 2.35]
for j, h in enumerate(headers):
    add_box(slide, col_x[j], 1.55, col_w[j], 0.50, NAVY, radius=False)
    add_text(slide, h, col_x[j] + 0.08, 1.68, col_w[j] - 0.16, 0.20,
             size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
for i, row in enumerate(rows):
    y = 2.05 + i * 0.72
    fill = RGBColor(235, 244, 248) if i == 0 else (LIGHT if i % 2 else WHITE)
    for j, value in enumerate(row):
        add_box(slide, col_x[j], y, col_w[j], 0.72, fill, radius=False, line=MID)
        add_text(slide, value, col_x[j] + 0.08, y + 0.23, col_w[j] - 0.16, 0.22,
                 size=13, color=NAVY if i == 0 else DARK,
                 bold=(i == 0 or j == 0), align=PP_ALIGN.CENTER)

add_box(slide, 0.75, 5.82, 11.80, 0.58, RGBColor(253, 246, 237), radius=True)
add_text(slide, "Graph sharing trades 159 CU of additional cost for a 0.433 higher escalation rate—safer handoffs.",
         1.02, 5.99, 11.25, 0.24, size=13, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
takeaway(slide, "The 0.016 incorrect-reuse rate is tied: sharing spends more budget to resolve uncertainty rather than commit.")
add_footer(slide)

# 12 — Conclusion
slide = new_slide()
add_title(slide, "Conclusion and future work", "Safer transfer decisions for changing production systems", 12)
add_box(slide, 0.75, 1.50, 7.45, 4.35, LIGHT, radius=True)
add_text(slide, "What we showed", 1.05, 1.82, 2.50, 0.32, size=18, color=NAVY, bold=True)
add_rich_text(slide, [
    "The framework supports item-level reuse and verification decisions",
    "Graph coupling improves conservative handoffs",
    "The cost-aware agent reduces total cost versus full revalidation",
    "Shared-factor evidence improves safety beyond cheap, isolated checks",
], 1.05, 2.35, 6.75, 2.08, size=16)

add_box(slide, 8.55, 1.50, 4.25, 2.05, NAVY, radius=True)
add_text(slide, "Next", 8.88, 1.82, 3.60, 0.32, size=18, color=WHITE, bold=True)
add_rich_text(slide, [
    "Facility relocation",
    "Nonmyopic planning",
    "Corrupted-graph robustness",
], 8.88, 2.30, 3.45, 1.05, size=14, color=WHITE)

add_box(slide, 8.55, 3.78, 4.25, 2.07, RGBColor(235, 244, 248), radius=True)
add_text(slide, "Key takeaway", 8.88, 4.10, 3.60, 0.32, size=18, color=NAVY, bold=True)
add_text(slide, "Pay for evidence that\nreduces the costliest risk.",
         8.88, 4.65, 3.45, 0.75, size=20, color=TEAL, bold=True)
takeaway(slide, "Thank you • Questions")
add_footer(slide)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(OUT)
