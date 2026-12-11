"""Figures for the journal manuscript. All numbers are copied from the
manuscript tables (Table 6 and Table 7 of the 2026-12-10 draft); nothing
is simulated here."""
import sys, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, "main")
os.makedirs(MAIN, exist_ok=True)


def save(fig, folder, name):
    """Write one figure as 600-dpi PNG (manuscript), vector PDF and 600-dpi LZW TIFF (upload)."""
    os.makedirs(folder, exist_ok=True)
    base = os.path.join(folder, name)
    fig.savefig(base + ".png", bbox_inches="tight", dpi=600)
    fig.savefig(base + ".pdf", bbox_inches="tight")
    fig.savefig(base + ".tif", bbox_inches="tight", dpi=600,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)

TEXT = "#191919"; TEXT2 = "#666666"; GRID = "#e6e6e6"
S = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TEXT2,
    "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "savefig.dpi": 600, "pdf.fonttype": 42, "legend.frameon": False,
})

# ---------- Figure 1: architecture ----------
fig, ax = plt.subplots(figsize=(7.2, 2.6))
ax.set_xlim(0, 100); ax.set_ylim(0, 36); ax.axis("off")
def box(x, y, w, h, txt, accent=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                 fc="#eef4fc" if accent else "#f5f5f5", ec=S[0] if accent else TEXT2, lw=1))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=8.2, color=TEXT)
def arrow(x1, y1, x2, y2, rad=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=TEXT2, lw=1,
                                connectionstyle=f"arc3,rad={rad}"))
box(1, 23, 19, 9, "Historical archive\n(contexts, validity,\nevidence)")
box(1, 5, 19, 9, "Target context\n+ dependency\ngraph G")
box(27, 14, 20, 9, "Context-weighted\nlatent-pattern\nvalidity model", True)
box(54, 14, 19, 9, "Local shift\nwarnings +\nconservative screen", True)
box(80, 14, 19, 9, "Evidence planner\n(two-step\nlookahead)", True)
box(80, 0.5, 19, 8, "Reuse  |  refer\nto engineers")
arrow(20.5, 27.5, 26.5, 20.5); arrow(20.5, 9.5, 26.5, 16.5)
arrow(47.5, 18.5, 53.5, 18.5); arrow(73.5, 18.5, 79.5, 18.5)
arrow(89.5, 13.5, 89.5, 9.2)
arrow(84, 23.6, 37, 23.6, rad=0.25)
ax.text(60.5, 31.2, "observed evidence updates the posterior", ha="center",
        fontsize=7.5, color=TEXT2, style="italic")
save(fig, MAIN, "Fig1_architecture")

# ---------- Figure 2: guard study (Table 6) ----------
conds = ["Equipment", "Relocation", "Combined", "Crew/\nsupplier", "Extreme\nequipment"]
data = {
    "Unguarded online": [13.550, 7.862, 14.600, 44.112, 7.263],
    "Global guard":     [13.550, 11.238, 14.600, 15.700, 36.400],
    "Local guard":      [13.475, 9.512, 14.613, 15.625, 21.587],
    "Validate all":     [26.925, 28.725, 37.500, 26.700, 26.525],
}
fig, ax = plt.subplots(figsize=(7.2, 3.0))
w = 0.19
for k, (name, vals) in enumerate(data.items()):
    xs = [i + (k - 1.5) * (w + 0.012) for i in range(len(conds))]
    ax.bar(xs, vals, width=w, color=S[k], label=name, edgecolor="white", linewidth=0.6)
ax.set_xticks(range(len(conds))); ax.set_xticklabels(conds)
ax.set_ylabel("Mean cost per episode (scenario units)")
ax.grid(axis="x", visible=False)
ax.annotate("unguarded fails\nunder unfamiliar shift", xy=(3 - 1.5 * (w + .012), 44.1),
            xytext=(0.9, 42.5), fontsize=7.5, color=TEXT2,
            arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.7))
ax.annotate("global guard\nover-refers", xy=(4 - 0.5 * (w + .012), 36.4),
            xytext=(4.05, 41), fontsize=7.5, color=TEXT2, ha="center",
            arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.7))
ax.set_ylim(0, 48)
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.14), fontsize=8)
save(fig, MAIN, "Fig2_guard_study")

# ---------- Figure 3: integrated evaluation, cost vs correct reuse (Table 7) ----------
# (cost, correct, wrong)
T = {
 "HERMLE (n = 4)":  {"Fixed graph": (14.50, 0.75), "Independent 2-step": (6.00, 1.00),
                     "Global guard 1-step": (6.00, 1.00), "Unified 2-step": (6.00, 1.00),
                     "Hybrid 2-step*": (8.50, 3.75), "Validate all": (13.50, 2.50)},
 "Line (n = 48)":   {"Fixed graph": (32.42, 4.52), "Independent 2-step": (17.42, 15.06),
                     "Global guard 1-step": (17.56, 14.19), "Unified 2-step": (16.67, 14.98),
                     "Hybrid 2-step*": (17.44, 15.04), "Validate all": (30.00, 15.79)},
 "MiniFab (n = 48)": {"Fixed graph": (28.82, 2.40), "Independent 2-step": (30.17, 5.50),
                     "Global guard 1-step": (30.58, 4.81), "Unified 2-step": (30.48, 5.46),
                     "Hybrid 2-step*": (35.18, 10.23), "Validate all": (37.08, 5.27)},
 "Spinner (n = 9)": {"Fixed graph": (14.89, 0.89), "Independent 2-step": (6.89, 1.44),
                     "Global guard 1-step": (6.89, 1.44), "Unified 2-step": (6.89, 1.44),
                     "Hybrid 2-step*": (9.33, 1.89), "Validate all": (19.33, 1.44)},
}
methods = list(next(iter(T.values())).keys())
marks = ["s", "o", "D", "^", "P", "X"]
fig, axs = plt.subplots(1, 4, figsize=(7.4, 2.5))
for ax, (env, d) in zip(axs, T.items()):
    seen = {}
    for k, m in enumerate(methods):
        c, r = d[m]
        key = (c, r)
        jitter = 0.0 if key not in seen else 0.0
        seen.setdefault(key, []).append(m)
        ax.scatter(c, r, s=34, marker=marks[k], color=S[k], edgecolor="white",
                   linewidth=0.8, zorder=3 + (3 if m == "Unified 2-step" else 0),
                   label=m)
    for key, ms in seen.items():
        if len(ms) > 1:
            ax.annotate(f"{len(ms)} learned\npolicies\ncoincide", xy=key,
                        xytext=(6, -4), textcoords="offset points", fontsize=6.5,
                        color=TEXT2, va="top")
    if env.startswith("Line") or env.startswith("MiniFab"):
        ax.annotate("learned\npolicies\ncluster", xy=d["Unified 2-step"], xytext=(10, -26), textcoords="offset points", fontsize=6.5, color=TEXT2, va="top", arrowprops=dict(arrowstyle="-", color=TEXT2, lw=0.6))
    ax.set_title(env, fontsize=8.5, color=TEXT)
    ax.set_xlabel("Mean cost", fontsize=8)
    ax.tick_params(labelsize=7)
    xs = [v[0] for v in d.values()]; ys = [v[1] for v in d.values()]
    ax.set_xlim(min(xs) - 0.12 * (max(xs) - min(xs)) - 0.5, max(xs) + 0.18 * (max(xs) - min(xs)) + 0.5)
    ax.set_ylim(0, max(ys) * 1.18 + 0.2)
axs[0].set_ylabel("Mean correct reuse (items)", fontsize=8)
h, l = axs[1].get_legend_handles_labels()
fig.legend(h, l, ncol=6, loc="upper center", bbox_to_anchor=(0.5, 1.1), fontsize=7,
           handletextpad=0.2, columnspacing=0.9)
fig.tight_layout()
save(fig, MAIN, "Fig3_cost_recovery")
print("ok")


# ---------- Graphical abstract (Elsevier: >= 1328 x 531 px, readable at 13 x 5 cm) ----------
from matplotlib.patches import FancyArrowPatch
GA = os.path.join(HERE, "graphical-abstract")
fig = plt.figure(figsize=(13 / 2.54 * 2, 5 / 2.54 * 2))   # 2x the print size, so text halves cleanly
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 130); ax.set_ylim(0, 50); ax.axis("off")
ax.grid(False)
BLUE, GREY, LIGHT = S[0], "#8a8a8a", "#eef4fc"

def panel_title(x, txt):
    ax.text(x, 46.5, txt, fontsize=13, fontweight="bold", color=TEXT, va="center")

# 1. Problem
panel_title(2, "After a system change")
chips = [("Changeover 18–22 min", "?"), ("Scrap rate ≤ 2%", "?"), ("Flow conservation", "✓")]
for k, (txt, mark) in enumerate(chips):
    y = 35 - k * 8.2
    ax.add_patch(FancyBboxPatch((2, y), 33, 6, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc="#f5f5f5", ec=GREY, lw=1))
    ax.text(4, y + 3, txt, fontsize=10.5, va="center", color=TEXT)
    ax.text(32.5, y + 3, mark, fontsize=13, va="center", ha="center",
            color=TEXT if mark == "?" else S[5], fontweight="bold")
ax.text(2, 7.5, "Reuse all: risky", fontsize=10.5, color=TEXT2)
ax.text(2, 3.0, "Revalidate all: slow", fontsize=10.5, color=TEXT2)

ax.add_patch(FancyArrowPatch((38, 25), (44, 25), arrowstyle="-|>", mutation_scale=18, color=GREY, lw=1.5))

# 2. Approach
panel_title(46, "Item-level validation policy")
steps = ["Context-dependency graph", "Validity model from past changes",
         "Local shift warnings", "Two-step evidence planner"]
for k, txt in enumerate(steps):
    y = 36 - k * 7.6
    ax.add_patch(FancyBboxPatch((46, y), 36, 5.6, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc=LIGHT, ec=BLUE, lw=1.1))
    ax.text(64, y + 2.8, txt, fontsize=10.5, ha="center", va="center", color=TEXT)
ax.text(64, 4.2, "→  reuse · test · refer to engineers", fontsize=10.5, ha="center",
        color=TEXT, fontweight="bold")

ax.add_patch(FancyArrowPatch((85, 25), (91, 25), arrowstyle="-|>", mutation_scale=18, color=GREY, lw=1.5))

# 3. Findings (line study, Table 11)
panel_title(93, "Findings (5-station line)")
bars = [("Cost", 32.42, 16.67, 35), ("Correct reuse", 4.52, 14.98, 35)]
for k, (lab, fixed, learned, vmax) in enumerate(bars):
    y0 = 35 - k * 13
    ax.text(93, y0 + 4.6, lab, fontsize=10.5, color=TEXT, fontweight="bold")
    for j, (name, v, col) in enumerate([("Fixed graph", fixed, GREY), ("Learned", learned, BLUE)]):
        y = y0 - j * 4.2
        w = 22 * v / vmax
        ax.add_patch(plt.Rectangle((105, y), w, 3.2, color=col, lw=0))
        ax.text(104, y + 1.6, name, fontsize=9, ha="right", va="center", color=TEXT2)
        ax.text(105 + w + 0.8, y + 1.6, f"{v:.2f}", fontsize=9, va="center", color=TEXT)
ax.text(93, 7.6, "Local shift warnings: clearest gain", fontsize=10, color=TEXT)
ax.text(93, 3.2, "Learned cross-item links: small gain", fontsize=10, color=TEXT)
save(fig, GA, "graphical_abstract")
print("graphical abstract ok")


# ---------- Supplementary figures ----------
SUP = os.path.join(HERE, "supplementary")

# Fig. S2: controlled study (manuscript Table 9)
conds9 = ["Independent", "Weak", "Mixed", "Strong", "Wrong links"]
t9 = {"Fixed graph": [20.916, 20.128, 18.216, 15.592, 19.020],
      "Independent": [17.332, 17.652, 17.528, 17.248, 17.536],
      "Adaptive": [17.876, 17.796, 16.992, 16.308, 18.044]}
fig, ax = plt.subplots(figsize=(6.0, 2.8))
for k, (name, vals) in enumerate(t9.items()):
    ax.scatter(vals, range(len(conds9)), s=40, marker=["s", "o", "D"][k], color=S[k],
               edgecolor="white", linewidth=0.8, label=name, zorder=3)
ax.set_yticks(range(len(conds9))); ax.set_yticklabels(conds9); ax.invert_yaxis()
ax.set_xlabel("Mean cost per episode (budget 8)"); ax.set_ylabel("True dependency")
ax.grid(axis="y", visible=False)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.2), fontsize=8)
save(fig, SUP, "FigS2_controlled_study")

# Fig. S1: incorrect reuse and episode failure rate (manuscript Table 11)
envs = ["HERMLE", "Line", "MiniFab", "Spinner"]
pol = ["Fixed graph", "Independent 2-step", "Global guard 1-step", "Unified 2-step", "Hybrid 2-step*", "Validate all"]
ir = {"HERMLE": [0.00, 0.00, 0.00, 0.00, 0.00, 0.25], "Line": [0.15, 0.17, 0.17, 0.17, 0.19, 0.46],
      "MiniFab": [0.77, 1.69, 1.60, 1.71, 1.62, 2.02], "Spinner": [0.44, 0.56, 0.56, 0.56, 0.56, 1.00]}
aw = {"HERMLE": [0.0, 0.0, 0.0, 0.0, 0.0, 25.0], "Line": [12.5, 16.7, 16.7, 16.7, 16.7, 33.3],
      "MiniFab": [60.4, 77.1, 68.8, 77.1, 72.9, 81.2], "Spinner": [44.4, 33.3, 33.3, 33.3, 33.3, 77.8]}
fig, axs = plt.subplots(1, 2, figsize=(7.4, 2.9))
w = 0.13
for a, data, lab in ((axs[0], ir, "Mean incorrect reuse (items)"), (axs[1], aw, "Episodes with any incorrect reuse (%)")):
    for k, p in enumerate(pol):
        xs = [i + (k - 2.5) * (w + 0.008) for i in range(len(envs))]
        a.bar(xs, [data[e][k] for e in envs], width=w, color=S[k], label=p, edgecolor="white", linewidth=0.4)
    a.set_xticks(range(len(envs))); a.set_xticklabels(envs); a.set_ylabel(lab, fontsize=8)
    a.grid(axis="x", visible=False); a.tick_params(labelsize=7.5)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, ncol=6, loc="upper center", bbox_to_anchor=(0.5, 1.08), fontsize=7, handletextpad=0.3, columnspacing=0.8)
fig.tight_layout()
save(fig, SUP, "FigS1_incorrect_reuse")

# Fig. S3: CNC transferability of numerical vs relational items (Supplementary Section S5)
dirs = ["HERMLE → Spinner", "Spinner → HERMLE"]
num, rel = [7.8, 25.6], [91.7, 96.2]
fig, ax = plt.subplots(figsize=(5.0, 2.7))
for k, (name, vals) in enumerate([("Numerical ranges (6 items)", num), ("Directional contrasts (2 items)", rel)]):
    xs = [i + (k - 0.5) * 0.36 for i in range(2)]
    ax.bar(xs, vals, width=0.34, color=S[k], label=name, edgecolor="white", linewidth=0.6)
    for x, v in zip(xs, vals):
        ax.text(x, v + 1.5, f"{v:.1f}%", ha="center", fontsize=8, color=TEXT)
ax.set_xticks(range(2)); ax.set_xticklabels(dirs); ax.set_ylim(0, 110)
ax.set_ylabel("Mean held-out validity (%)"); ax.grid(axis="x", visible=False)
ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.17), fontsize=7.5)
save(fig, SUP, "FigS3_cnc_transferability")
print("supplementary ok")
