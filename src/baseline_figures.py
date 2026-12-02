"""Phase 3 figures (static PNG for the report; the numbers are in results/baseline_metrics.csv).

fig 1  h1 vs h2 (bits/unit, word separator as a symbol) per text, category by colour AND marker
fig 2  word-length distribution: Voynich (EVA, glyph) vs. natural texts (grey context lines)
fig 3  rank-frequency (Zipf) curves, same highlighting
Palette: validated categorical slots 1-3 (dataviz reference palette), text in text inks.
"""
import random
import sys
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import synth  # noqa: E402
import voy_text  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
INK, INK2, GRID, CONTEXT = "#191919", "#666666", "#e6e6e6", "#b3b3b3"
CAT = {"voynich": ("#257de0", "o"), "natural": ("#f47230", "s"), "synthetic": ("#00b894", "^")}

plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2})


def short(name):
    return name.replace("Voynich", "VMS").replace("syn:", "").replace("nat:", "")


def fig_entropy(df):
    fig, ax = plt.subplots(figsize=(8, 5.6))
    for kind, (col, mk) in CAT.items():
        sub = df[df.kind.str.startswith(kind)]
        ax.scatter(sub.h1, sub.h2, s=46, c=col, marker=mk, edgecolors="white", linewidths=1.2,
                   label=kind, zorder=3)
    # one label per cluster of (near-)coincident points, so labels never overprint
    pts = df[["h1", "h2", "text"]].values.tolist()
    used = [False] * len(pts)
    placed = []
    for i, (x, y, _) in enumerate(pts):
        if used[i]:
            continue
        grp = [j for j, (x2, y2, _) in enumerate(pts) if not used[j] and abs(x2 - x) < 0.06 and abs(y2 - y) < 0.06]
        for j in grp:
            used[j] = True
        names = " · ".join(short(pts[j][2]) for j in grp)
        dy = -3
        for (px, py, pdy) in placed:   # crude repel: stack labels that would collide
            if abs(px - x) < 0.35 and abs(py - y) < 0.06:
                dy = min(dy, pdy - 11)
        placed.append((x, y, dy))
        arrow = dict(arrowstyle="-", color=INK2, lw=0.6, shrinkA=0, shrinkB=3) if dy != -3 else None
        ax.annotate(names, (x, y), xytext=(14 if arrow else 6, dy), textcoords="offset points", fontsize=7,
                    color=INK, arrowprops=arrow)
    ax.set_xlabel("h1 – Einzelzeichen-Entropie (bit)")
    ax.set_ylabel("h2 – bedingte Entropie (bit)")
    ax.set_title("Entropie je Text (gleiche Wortzahl; Wortgrenze als Symbol)", color=INK, loc="left")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIG / "fig1_entropy_h1_h2.png", dpi=160)
    plt.close(fig)


def _texts(n):
    rng = random.Random(1)
    out = {"VMS[eva]": voy_text.build("eva"), "VMS[glyph]": voy_text.build("glyph")}
    for lang in sorted(f.stem for f in (ROOT / "data/corpora").glob("*.txt")):
        ws = synth.load_words(lang)[:n]
        out[lang] = synth.reflow([list(w) for w in ws], lang, rng)
    return out


def fig_lengths_zipf(n):
    texts = _texts(n)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.2))
    for name, t in texts.items():
        is_v = name.startswith("VMS")
        col = CAT["voynich"][0] if name == "VMS[eva]" else ("#1757ac" if is_v else CONTEXT)
        lw, z = (2, 3) if is_v else (1.2, 2)
        lens = Counter(len(w) for w in t.words)
        xs = np.arange(1, 16)
        ys = np.array([lens.get(x, 0) for x in xs]) / len(t.words)
        a1.plot(xs, ys, color=col, lw=lw, zorder=z)
        if is_v:
            k = 5 if name == "VMS[eva]" else 3
            a1.annotate(name, (xs[k - 1], ys[k - 1]), xytext=(6, 4), textcoords="offset points", fontsize=8, color=INK)
        f = np.array(sorted(Counter(t.words).values(), reverse=True), float)
        a2.loglog(np.arange(1, len(f) + 1), f / f.sum(), color=col, lw=lw, zorder=z)
        if name == "VMS[eva]":
            a2.annotate("VMS (EVA = Glyphen, gleiche Wortformen)", (1, f[0] / f.sum()), xytext=(6, -14),
                        textcoords="offset points", fontsize=8, color=INK)
    for a in (a1, a2):
        a.plot([], [], color=CONTEXT, lw=1.2, label="natürliche Texte (8 Korpora)")
        a.legend(frameon=False, loc="upper right", fontsize=8)
    a1.set_xlabel("Wortlänge (Einheiten; natürliche Texte: Buchstaben)")
    a1.set_ylabel("Anteil der Tokens")
    a1.set_title("Wortlängen", color=INK, loc="left")
    a2.set_xlabel("Rang")
    a2.set_ylabel("relative Häufigkeit")
    a2.set_title("Rang-Häufigkeit (Zipf)", color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(FIG / "fig2_wordlength_zipf.png", dpi=160)
    plt.close(fig)


def main():
    df = pd.read_csv(ROOT / "results/baseline_metrics.csv")
    df = df[~df.text.str.contains("merged")]
    fig_entropy(df)
    fig_lengths_zipf(int(df[df.kind == "voynich"].tokens.iloc[0]))
    print("figures written")


if __name__ == "__main__":
    main()
