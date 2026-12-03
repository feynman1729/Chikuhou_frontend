"""C3記事用の図（勾配の定義・指標のまとめ・フロー図）を作る。

使い方: python make_figures.py
出力: このファイルの1つ上のフォルダに PNG を保存する。
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parent.parent

# 日本語フォント：入っているものを順に探す
for name in ["IPAPGothic", "Yu Gothic", "Meiryo", "Hiragino Sans", "Noto Sans CJK JP"]:
    if any(f.name == name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = name
        break
plt.rcParams["mathtext.fontset"] = "cm"

TEXT = "#191919"
SUB = "#666666"
BLUE = "#257de0"
ORANGE = "#f47230"
LIGHT = "#eaf2fc"
GRID = "#d9d9d9"


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# 1. 勾配の定義 -------------------------------------------------------------
def gradient_definition():
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.set_xlim(-0.6, 10.8)
    ax.set_ylim(-0.9, 4.4)
    ax.axis("off")

    # 見やすさのため縦方向を強調して描く
    A, B, C = (0, 0), (8, 0), (8, 3)
    ax.add_patch(Polygon([A, B, C], closed=True, facecolor=LIGHT, edgecolor="none"))
    ax.plot([A[0], C[0]], [A[1], C[1]], color=BLUE, lw=3, solid_capstyle="round")
    ax.plot([A[0], B[0]], [A[1], B[1]], color=SUB, lw=1.5)
    ax.plot([B[0], C[0]], [B[1], C[1]], color=SUB, lw=1.5)
    ax.plot([7.7, 7.7, 8], [0, 0.3, 0.3], color=SUB, lw=1)  # 直角の印

    ax.text(4, -0.45, r"水平距離 $d_i$", ha="center", va="top", fontsize=14, color=TEXT)
    ax.text(8.25, 1.5, r"標高差 $\Delta h_i$", ha="left", va="center", fontsize=14, color=TEXT)
    ax.text(3.6, 1.75, r"区間 $i$", ha="center", va="bottom", fontsize=14, color=BLUE, rotation=20)

    ax.text(5.2, 3.9, r"$g_i = \dfrac{\Delta h_i}{d_i} \times 100\ [\%]$",
            ha="center", va="center", fontsize=18, color=TEXT)
    save(fig, "fig_gradient.png")


# 2. 指標のまとめ -----------------------------------------------------------
def metrics_summary():
    header = ["指標", "式", "分かること", "弱点"]
    rows = [
        ["平均勾配", r"$\bar{g} = \dfrac{\sum_i |\Delta h_i|}{D} \times 100$",
         "ルート全体の\n坂の傾向", "短い急坂が\n埋もれる"],
        ["最大勾配", r"$g_{\max} = \max_i |g_i|$",
         "最も急な区間\n（通れるかの判定）", "1点の標高誤差で\n大きく変わる"],
        ["累積標高上昇", r"$A^{+} = \sum_i \max(0,\ \Delta h_i)$",
         "上った高さの合計", "急な坂と緩い坂を\n区別しない"],
    ]
    widths = [2.0, 3.6, 2.6, 2.6]
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)
    row_h, head_h = 1.2, 0.7
    total_h = head_h + row_h * len(rows)

    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.set_xlim(0, xs[-1])
    ax.set_ylim(0, total_h)
    ax.axis("off")

    ax.add_patch(plt.Rectangle((0, total_h - head_h), xs[-1], head_h, facecolor=BLUE, edgecolor="none"))
    for j, h in enumerate(header):
        ax.text((xs[j] + xs[j + 1]) / 2, total_h - head_h / 2, h,
                ha="center", va="center", fontsize=13, color="white", fontweight="bold")

    for i, row in enumerate(rows):
        y0 = total_h - head_h - row_h * (i + 1)
        if i % 2 == 1:
            ax.add_patch(plt.Rectangle((0, y0), xs[-1], row_h, facecolor="#f5f5f5", edgecolor="none"))
        ax.plot([0, xs[-1]], [y0, y0], color=GRID, lw=1)
        for j, cell in enumerate(row):
            ax.text((xs[j] + xs[j + 1]) / 2, y0 + row_h / 2, cell,
                    ha="center", va="center", fontsize=15 if j == 1 else 12,
                    color=TEXT, fontweight="bold" if j == 0 else "normal", linespacing=1.4)
    save(fig, "fig_metrics.png")


# 3. フロー図 ---------------------------------------------------------------
def flow():
    steps = [
        ("① 複数ルートを取得", "Routes API"),
        ("② 各ルートの標高を取得", "Elevation API"),
        ("③ 勾配を計算", "区間ごとの $g_i$"),
        ("④ スコアリング", "$A^{+}$ や $S$ で比較"),
    ]
    fig, ax = plt.subplots(figsize=(12, 3))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 3)
    ax.axis("off")

    w, h, gap, y = 2.65, 1.5, 0.4, 0.75
    x0 = (12 - (w * 4 + gap * 3)) / 2
    for k, (title, sub) in enumerate(steps):
        x = x0 + k * (w + gap)
        api = k < 2
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.15",
                                    facecolor=LIGHT if api else "white",
                                    edgecolor=BLUE if api else ORANGE, lw=2))
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center", fontsize=12, color=TEXT)
        ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", fontsize=11, color=SUB)
        if k < 3:
            ax.add_patch(FancyArrowPatch((x + w + 0.05, y + h / 2), (x + w + gap - 0.05, y + h / 2),
                                         arrowstyle="-|>", mutation_scale=16, color=SUB, lw=1.5))

    ax.text(x0, y + h + 0.35, "出発地・目的地", ha="left", va="center", fontsize=11, color=SUB)
    ax.text(x0 + 4 * w + 3 * gap, y + h + 0.35, "最もなだらかなルート", ha="right", va="center",
            fontsize=11, color=SUB)
    # 凡例
    ax.add_patch(FancyBboxPatch((x0, 0.2), 0.3, 0.22, boxstyle="round,pad=0,rounding_size=0.05",
                                facecolor=LIGHT, edgecolor=BLUE, lw=1.5))
    ax.text(x0 + 0.4, 0.31, "API を呼び出す処理", va="center", fontsize=10, color=SUB)
    ax.add_patch(FancyBboxPatch((x0 + 2.6, 0.2), 0.3, 0.22, boxstyle="round,pad=0,rounding_size=0.05",
                                facecolor="white", edgecolor=ORANGE, lw=1.5))
    ax.text(x0 + 3.0, 0.31, "自前で計算する処理", va="center", fontsize=10, color=SUB)
    save(fig, "fig_flow.png")


if __name__ == "__main__":
    gradient_definition()
    metrics_summary()
    flow()
    print("saved to", OUT)


# 4. 累積標高上昇の説明 -----------------------------------------------------
def ascent_explained(annotate=True, name="fig_ascent.png"):
    xs = [0, 100, 200, 300, 400, 500]
    hs = [10, 14, 11, 17, 15, 18]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ups = []
    for i in range(len(xs) - 1):
        x0, x1, h0, h1 = xs[i], xs[i + 1], hs[i], hs[i + 1]
        up = h1 > h0
        if not annotate:
            ax.plot([x0, x1], [h0, h1], color=BLUE, lw=3, solid_capstyle="round", zorder=3)
            continue
        ax.plot([x0, x1], [h0, h1], color=BLUE if up else GRID, lw=3.5 if up else 2.5,
                solid_capstyle="round", zorder=3)
        if up:
            ups.append(h1 - h0)
            ax.annotate("", xy=(x1 + 12, h1), xytext=(x1 + 12, h0),
                        arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))
            ax.plot([x0, x1 + 12], [h0, h0], color=ORANGE, lw=1, ls=":", zorder=2)
            ax.text(x1 + 20, (h0 + h1) / 2, f"+{h1 - h0} m", va="center", fontsize=13, color=TEXT)
        else:
            ax.text((x0 + x1) / 2 + 8, (h0 + h1) / 2 + 0.6, "下りは 0", ha="left", fontsize=11, color=SUB)
    ax.scatter(xs, hs, s=36, color="white", edgecolor=TEXT, zorder=4)

    total = " + ".join(str(u) for u in ups)
    if annotate:
        ax.text(250, 21.2, rf"$A^{{+}}$ = {total} = {sum(ups)} m", ha="center", fontsize=16, color=TEXT)

    ax.set_xlim(-20, 560)
    ax.set_ylim(8, 22.5)
    ax.set_xlabel("出発地からの距離 (m)", color=SUB, fontsize=11)
    ax.set_ylabel("標高 (m)", color=SUB, fontsize=11, rotation=0, ha="right", va="center")
    ax.yaxis.set_label_coords(-0.02, 0.5)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    for s in ["left", "bottom"]:
        ax.spines[s].set_color(GRID)
    save(fig, name)


ascent_explained(annotate=False, name="fig_ascent_profile.png")
ascent_explained()
