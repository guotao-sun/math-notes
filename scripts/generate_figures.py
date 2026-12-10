#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量生成数学二笔记配图（PNG）

用法：
    python3 scripts/generate_figures.py

说明：
    1. 读取同目录下的 generate_figures_config.txt
    2. 若配置文件不存在，自动生成默认模板并退出，提示用户修改后再运行
    3. 每张图的开关、尺寸、分辨率都在配置文件里，脚本不硬编码
"""

import os
import sys
import importlib.util

# 脚本所在目录与仓库根目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
CONFIG_PATH = os.path.join(SCRIPT_DIR, "generate_figures_config.txt")

# 检查依赖
try:
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch, Circle, Ellipse
except ImportError as e:
    print(f"ERROR: missing dependency: {e}")
    print("Install with: pip install numpy matplotlib")
    sys.exit(1)


# ============ 全局样式 ============
C_MAIN = "#2E5E8C"      # 主色：蓝
C_ACCENT = "#C0504D"    # 强调：红
C_AUX = "#7F7F7F"       # 辅助：灰
C_FILL = "#DCE6F1"      # 浅蓝填充
C_GRID = "#DDDDDD"

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "Noto Sans SC",
                                   "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _new_axes(figsize):
    """创建统一风格的坐标轴"""
    fig, ax = plt.subplots(figsize=figsize)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#999999")
    ax.spines["bottom"].set_color("#999999")
    ax.tick_params(colors="#555555", labelsize=9)
    ax.set_facecolor("white")
    fig.patch.set_facecolor("white")
    return fig, ax


# ============ 高等数学 ============

def fig_limit_epsilon_delta(figsize):
    """极限的 ε-δ 定义：横向 ε 带与纵向 δ 邻域"""
    fig, ax = _new_axes(figsize)
    x = np.linspace(-1, 3, 400)
    y = 2 + (x - 1) ** 2 / 4 + 0.1 * np.sin(6 * x)

    ax.plot(x, y, color=C_MAIN, lw=2, label="y = f(x)")
    ax.axhline(2, color=C_ACCENT, lw=1.2, ls="--")
    ax.axvline(1, color=C_AUX, lw=1, ls=":")

    # ε 带
    ax.axhspan(2 - 0.3, 2 + 0.3, color=C_FILL, alpha=0.55, zorder=0)
    ax.text(2.92, 2 + 0.32, r"$A+\varepsilon$", color=C_ACCENT, fontsize=10, ha="right")
    ax.text(2.92, 2 - 0.36, r"$A-\varepsilon$", color=C_ACCENT, fontsize=10, ha="right")
    ax.text(2.92, 2.05, r"$A$", color=C_ACCENT, fontsize=11, ha="right")

    # δ 区间
    ax.axvspan(0.62, 1.38, color="#FFF2CC", alpha=0.8, zorder=0)
    ax.annotate("", xy=(1.38, 2.75), xytext=(0.62, 2.75),
                arrowprops=dict(arrowstyle="<|-|>", color="#B8860B", lw=1.2))
    ax.text(1.0, 2.83, r"$\delta$", color="#B8860B", fontsize=12, ha="center")
    ax.text(0.72, -0.30, r"$x_0$", color=C_AUX, fontsize=11, ha="right")

    ax.set_xlim(-0.5, 3.0)
    ax.set_ylim(-0.6, 3.0)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("极限的 ε-δ：先给误差带，再找足够小的邻域", fontsize=12, color="#333333")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    return fig


def fig_limit_one_sided(figsize):
    """左右极限不等 → 极限不存在（跳跃间断）"""
    fig, ax = _new_axes(figsize)
    xl = np.linspace(-2, 0, 200, endpoint=False)
    xr = np.linspace(0, 2, 200)
    ax.plot(xl, 1 + xl ** 2, color=C_MAIN, lw=2)
    ax.plot(xr, 3 - 0.8 * xr, color=C_MAIN, lw=2, label="y = f(x)")

    ax.plot(0, 1, "o", color=C_ACCENT, ms=7, zorder=5)
    ax.plot(0, 3, "o", color=C_ACCENT, ms=7, mfc="white", zorder=5)
    ax.annotate(r"左极限 $=1$", xy=(0, 1), xytext=(-1.85, 0.35),
                color=C_ACCENT, fontsize=10,
                arrowprops=dict(arrowstyle="->", color=C_ACCENT, lw=1))
    ax.annotate(r"右极限 $=3$", xy=(0, 3), xytext=(0.55, 3.55),
                color=C_ACCENT, fontsize=10,
                arrowprops=dict(arrowstyle="->", color=C_ACCENT, lw=1))
    ax.text(0.02, 1.95, "跳跃间断", color=C_AUX, fontsize=10, rotation=90, va="center")

    ax.set_xlim(-2, 2)
    ax.set_ylim(-0.2, 4)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("左右极限不相等，整体极限就不存在", fontsize=12, color="#333333")
    ax.legend(loc="upper right", fontsize=9, frameon=False)
    return fig


def fig_derivative_secant(figsize):
    """割线趋近切线：Δx → 0"""
    fig, ax = _new_axes(figsize)
    f = lambda t: 0.5 * t ** 2 + 0.5
    x0 = 1.0
    xs = np.linspace(-0.5, 3, 300)
    ax.plot(xs, f(xs), color=C_MAIN, lw=2, label="y = f(x)")

    for h, alpha in [(1.6, 0.35), (0.9, 0.5), (0.4, 0.7)]:
        k = (f(x0 + h) - f(x0)) / h
        xl = np.linspace(-0.3, 3, 50)
        ax.plot(xl, f(x0) + k * (xl - x0), color=C_ACCENT, lw=1, alpha=alpha)

    k_tan = x0
    xl = np.linspace(0.1, 2.6, 50)
    ax.plot(xl, f(x0) + k_tan * (xl - x0), color="#B8860B", lw=2.2, label="切线（极限位置）")

    ax.plot([x0, x0 + 1.6], [f(x0), f(x0)], color=C_AUX, lw=1, ls=":")
    ax.plot([x0 + 1.6, x0 + 1.6], [f(x0), f(x0 + 1.6)], color=C_AUX, lw=1, ls=":")
    ax.text(x0 + 0.8, f(x0) + 0.08, r"$\Delta x$", color=C_AUX, fontsize=10, ha="center")
    ax.text(x0 + 1.66, (f(x0) + f(x0 + 1.6)) / 2, r"$\Delta y$", color=C_AUX, fontsize=10)

    ax.text(0.45, f(1.0 - 0.15), r"$x_0$", color="#333333", fontsize=10, ha="right")
    ax.set_xlim(-0.4, 3.0)
    ax.set_ylim(0, 5.2)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("导数 = 割线斜率在 Δx→0 时的极限", fontsize=12, color="#333333")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    return fig


def fig_derivative_rate(figsize):
    """导数的两种读法：切线斜率 / 极值点处导数为零"""
    fig, ax = _new_axes(figsize)
    x = np.linspace(-2.2, 2.2, 400)
    y = -x ** 3 / 3 + x
    ax.plot(x, y, color=C_MAIN, lw=2, label="y = f(x)")

    for xv, label in [(-1, "极大值点 f′=0"), (1, "极小值点 f′=0")]:
        ax.plot(xv, -xv ** 3 / 3 + xv, "o", color=C_ACCENT, ms=7, zorder=5)
        ax.axhline(-xv ** 3 / 3 + xv, xmin=0, xmax=1, color=C_ACCENT, lw=1, ls="--", alpha=0.7)
        ax.annotate(label, xy=(xv, -xv ** 3 / 3 + xv), xytext=(xv + 0.15, -xv ** 3 / 3 + xv + 0.75),
                    color=C_ACCENT, fontsize=9,
                    arrowprops=dict(arrowstyle="->", color=C_ACCENT, lw=0.9))

    ax.text(-2.05, 1.6, "f′ > 0\n函数上升", color="#3B7D3B", fontsize=9)
    ax.text(1.45, -0.75, "f′ < 0\n函数下降", color="#3B7D3B", fontsize=9)

    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-1.4, 2.2)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("导数的符号决定单调性，零点候选极值", fontsize=12, color="#333333")
    ax.legend(loc="lower left", fontsize=9, frameon=False)
    return fig


def fig_mvt_lagrange(figsize):
    """拉格朗日中值定理：割线与平行切线"""
    fig, ax = _new_axes(figsize)
    a, b = 0.2, 2.8
    f = lambda t: 0.45 * t ** 3 - 2.1 * t ** 2 + 3.1 * t + 0.6
    x = np.linspace(0, 3.1, 300)
    ax.plot(x, f(x), color=C_MAIN, lw=2, label="y = f(x)")

    k = (f(b) - f(a)) / (b - a)
    ax.plot([a, b], [f(a), f(b)], color=C_ACCENT, lw=1.6, label="割线 AB")
    ax.plot(a, f(a), "o", color=C_ACCENT, ms=6)
    ax.plot(b, f(b), "o", color=C_ACCENT, ms=6)
    ax.text(a - 0.03, f(a) - 0.35, "A", color=C_ACCENT, fontsize=11, ha="center")
    ax.text(b + 0.05, f(b) - 0.35, "B", color=C_ACCENT, fontsize=11, ha="center")

    xi = 1.0
    kxi = 1.35 * xi ** 2 - 4.2 * xi + 3.1
    xl = np.linspace(-0.1, 2.4, 50)
    ax.plot(xl, f(xi) + kxi * (xl - xi), color="#B8860B", lw=2, label="平行切线")
    ax.plot(xi, f(xi), "o", color="#B8860B", ms=6)
    ax.text(xi + 0.06, f(xi) + 0.35, r"$\xi$", color="#B8860B", fontsize=12)

    ax.set_xlim(-0.1, 3.2)
    ax.set_ylim(-0.2, 4.2)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("拉格朗日：存在一点，切线平行于两端连线", fontsize=12, color="#333333")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    return fig


def fig_monotone_extremum(figsize):
    """一阶导数符号与单调区间 / 极值"""
    fig, axs = plt.subplots(2, 1, figsize=figsize, sharex=True,
                            gridspec_kw={"height_ratios": [2.2, 1]})
    ax, ax2 = axs
    x = np.linspace(-2.4, 2.4, 500)
    y = 0.1 * x ** 4 - 0.6 * x ** 2 + 1.2
    ax.plot(x, y, color=C_MAIN, lw=2)
    for xv in (-np.sqrt(3), np.sqrt(3)):
        ax.plot(xv, 0.1 * xv ** 4 - 0.6 * xv ** 2 + 1.2, "o", color=C_ACCENT, ms=6)
        ax.axvline(xv, color=C_AUX, lw=0.9, ls=":")
    ax.plot(0, 1.2, "o", mfc="white", mec=C_AUX, ms=6)

    for x0, x1, sign, lbl in [(-2.4, -np.sqrt(3), "−", "递减"), (-np.sqrt(3), 0, "+", "递增"),
                              (0, np.sqrt(3), "−", "递减"), (np.sqrt(3), 2.4, "+", "递增")]:
        ax.text((x0 + x1) / 2, 2.55, sign, color="#3B7D3B" if sign == "+" else C_ACCENT,
                fontsize=14, ha="center")
        ax.text((x0 + x1) / 2, 2.28, lbl, color="#666666", fontsize=8, ha="center")
    ax.set_ylim(0, 2.8)
    ax.set_ylabel("y")
    ax.set_title("单调性与极值：看 f′ 的符号变化", fontsize=12, color="#333333")
    ax.spines["top"].set_visible(False)

    ax2.axhline(0, color="#555555", lw=1)
    xs = np.linspace(-2.4, 2.4, 400)
    d = 0.4 * xs ** 3 - 1.2 * xs
    ax2.plot(xs, d, color=C_ACCENT, lw=1.6)
    ax2.fill_between(xs, 0, d, where=d > 0, color="#DFF0D8", alpha=0.9)
    ax2.fill_between(xs, 0, d, where=d < 0, color="#FBE4E4", alpha=0.9)
    ax.set_ylim(-2.4, 2.4)
    ax2.set_xlabel("x")
    ax2.set_ylabel("f′(x)", fontsize=9)
    ax2.set_yticks([])
    ax2.spines["top"].set_visible(False)
    plt.subplots_adjust(hspace=0.12)
    return fig


def fig_riemann_sum(figsize):
    """黎曼和：矩形逼近曲边梯形"""
    fig, axs = plt.subplots(1, 2, figsize=figsize, sharey=True)
    f = lambda t: 0.28 * t ** 3 - 1.4 * t ** 2 + 2.2 * t + 0.7
    a, b = 0.2, 3.0
    for ax, n, title in [(axs[0], 4, "n = 4，误差大"), (axs[1], 16, "n = 16，误差小")]:
        xs = np.linspace(a - 0.1, b + 0.2, 300)
        ax.plot(xs, f(xs), color=C_MAIN, lw=2)
        ax.fill_between(xs, 0, f(xs), where=(xs >= a) & (xs <= b), color=C_FILL, alpha=0.6)
        edges = np.linspace(a, b, n + 1)
        for i in range(n):
            w = edges[i + 1] - edges[i]
            h = f(edges[i])
            ax.add_patch(Rectangle((edges[i], 0), w, h, facecolor="none",
                                   edgecolor=C_ACCENT, lw=1.2))
        ax.set_title(title, fontsize=11, color="#333333")
        ax.set_xlim(a - 0.2, b + 0.3)
        ax.set_ylim(0, 3.4)
        ax.set_xlabel("x")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    axs[0].set_ylabel("y")
    plt.subplots_adjust(wspace=0.2)
    return fig


def fig_definite_area(figsize):
    """定积分的几何意义：x 轴上下面积相抵消"""
    fig, ax = _new_axes(figsize)
    x = np.linspace(0, 2 * np.pi, 400)
    y = np.sin(x)
    ax.plot(x, y, color=C_MAIN, lw=2, label="y = sin x")
    ax.fill_between(x, 0, y, where=y > 0, color="#DFF0D8", alpha=0.9)
    ax.fill_between(x, 0, y, where=y < 0, color="#FBE4E4", alpha=0.9)
    ax.axhline(0, color="#555555", lw=1)

    ax.text(np.pi / 2, 0.45, "正面积 +", color="#3B7D3B", fontsize=11, ha="center")
    ax.text(3 * np.pi / 2, -0.55, "负面积 −", color=C_ACCENT, fontsize=11, ha="center")
    ax.text(np.pi, 1.25, r"$\int_0^{2\pi}\sin x\,dx=0$：上下恰好抵消",
            color="#333333", fontsize=11, ha="center",
            bbox=dict(boxstyle="round,pad=0.35", fc="#F7F7F7", ec="#CCCCCC"))

    ax.set_xlim(0, 2 * np.pi)
    ax.set_ylim(-1.4, 1.6)
    ax.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi])
    ax.set_xticklabels(["0", "π/2", "π", "3π/2", "2π"])
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("定积分是「有向面积」的代数和", fontsize=12, color="#333333")
    ax.legend(loc="lower left", fontsize=9, frameon=False)
    return fig


def fig_antiderivative_family(figsize):
    """不定积分：原函数族 = 一族垂直平移的曲线"""
    fig, ax = _new_axes(figsize)
    x = np.linspace(-1.8, 2.2, 400)
    F = x ** 3 / 3 - x ** 2 + 2
    for C, alpha in [(-2, 0.5), (0, 1.0), (2, 0.5)]:
        ax.plot(x, F + C, color=C_MAIN, lw=1.8, alpha=alpha)
        ax.text(2.25, F[-1] + C, f"C={C:+d}", color=C_MAIN, fontsize=9, va="center", alpha=alpha)

    x0 = 0.9
    ax.plot([x0, x0], [F[-1] - 3, F[-1] + 4], color=C_ACCENT, lw=1.2, ls="--")
    ax.text(x0 + 0.05, F[-1] + 3.4, "同一 x 处\n斜率都是 f(x)", color=C_ACCENT, fontsize=9)

    ax.annotate("", xy=(x0, F[0] - 0.3), xytext=(x0, F[0] + 1.6),
                arrowprops=dict(arrowstyle="<->", color="#B8860B", lw=1.4))
    ax.text(x0 - 0.62, F[0] + 0.6, "差一个常数 C", color="#B8860B", fontsize=9)

    ax.set_xlim(-1.9, 2.6)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("不定积分 = 一条曲线的所有垂直平移", fontsize=12, color="#333333")
    return fig


def fig_improper_integral(figsize):
    """反常积分：p 取值决定收敛性"""
    fig, axs = plt.subplots(1, 2, figsize=figsize, sharey=True)
    x = np.linspace(1, 10, 500)
    for ax, p, title in [(axs[0], 2.0, r"$p=2>1$：收敛"),
                         (axs[1], 0.5, r"$p=0.5<1$：发散")]:
        y = 1 / x ** p
        ax.plot(x, y, color=C_MAIN, lw=2)
        ax.fill_between(x, 0, y, color=C_FILL, alpha=0.7)
        ax.set_xlim(1, 10)
        ax.set_ylim(0, 3)
        ax.set_xlabel("x")
        ax.set_title(r"$\int_1^{+\infty}\frac{1}{x^p}dx$  " + title, fontsize=11, color="#333333")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        if p > 1:
            ax.text(4.2, 0.75, "尾部面积有限，可求和", color="#3B7D3B", fontsize=9)
        else:
            ax.text(4.2, 1.6, "尾部面积无限，发散", color=C_ACCENT, fontsize=9)
    axs[0].set_ylabel("y")
    plt.subplots_adjust(wspace=0.18)
    return fig


def fig_multivar_partial(figsize):
    """偏导数：固定一个变量，看另一个方向的切线"""
    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111, projection="3d")
    u = np.linspace(-2, 2, 60)
    v = np.linspace(-2, 2, 60)
    U, V = np.meshgrid(u, v)
    Z = 0.3 * U ** 2 + 0.18 * V ** 2
    ax.plot_surface(U, V, Z, cmap="Blues", alpha=0.55, linewidth=0, antialiased=True)

    # 固定 y=1 的切平面切线（x 方向偏导）
    xs = np.linspace(-2, 2, 40)
    ax.plot(xs, np.ones_like(xs), 0.3 * xs ** 2 + 0.18, color=C_ACCENT, lw=2.2)
    ax.plot([0.9], [1], [0.3 * 0.81 + 0.18], "o", color=C_ACCENT, ms=5)
    ax.text(1.2, 1.0, 1.6, "∂z/∂x", color=C_ACCENT, fontsize=10)

    ax.set_xlabel("x", fontsize=9)
    ax.set_ylabel("y", fontsize=9)
    ax.set_zlabel("z", fontsize=9)
    ax.view_init(elev=26, azim=-58)
    ax.set_title("偏导数：沿坐标轴方向切一刀，看曲线斜率", fontsize=11, color="#333333")
    return fig


def fig_multivar_extremum(figsize):
    """二元极值：极小点 vs 鞍点"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    u = np.linspace(-1.8, 1.8, 200)
    v = np.linspace(-1.8, 1.8, 200)
    U, V = np.meshgrid(u, v)

    for ax, Z, title, note in [
            (axs[0], U ** 2 + V ** 2, "极小值：四面都升高", "AC−B²>0"),
            (axs[1], U ** 2 - V ** 2, "鞍点：一升一降", "AC−B²<0")]:
        cs = ax.contour(U, V, Z, levels=10, colors=C_MAIN, linewidths=0.8, alpha=0.75)
        ax.contourf(U, V, Z, levels=10, cmap="Blues", alpha=0.12)
        ax.plot(0, 0, "o", color=C_ACCENT, ms=7)
        ax.set_title(title, fontsize=11, color="#333333")
        ax.text(0.1, -2.05, note, color=C_AUX, fontsize=9, ha="left")
        ax.set_xlim(-2, 2)
        ax.set_ylim(-2, 2)
        ax.set_xlabel("x")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    axs[0].set_ylabel("y")
    plt.subplots_adjust(wspace=0.2)
    return fig


def fig_double_integral_region(figsize):
    """二重积分：区域 + 累次积分的竖条"""
    fig, ax = _new_axes(figsize)
    t = np.linspace(0, 1, 200)
    # 区域 D：由 y=x^2 与 y=2x 围成（0≤x≤2）
    xx = np.linspace(0, 2, 200)
    ax.fill_between(xx, xx ** 2, 2 * xx, color=C_FILL, alpha=0.85, label="积分区域 D")
    ax.plot(xx, xx ** 2, color=C_MAIN, lw=2, label=r"$y=x^2$（下界）")
    ax.plot(xx, 2 * xx, color=C_ACCENT, lw=2, label=r"$y=2x$（上界）")
    ax.plot(0, 0, "o", color="#333333", ms=5)
    ax.plot(2, 4, "o", color="#333333", ms=5)
    ax.text(-0.1, -0.25, "O", fontsize=11)

    x0 = 1.25
    ax.plot([x0, x0], [x0 ** 2, 2 * x0], color="#B8860B", lw=2.2)
    ax.annotate("", xy=(x0, 2 * x0), xytext=(x0, x0 ** 2),
                arrowprops=dict(arrowstyle="<->", color="#B8860B", lw=1.4))
    ax.text(x0 + 0.1, 1.9, "先 y 后 x：", color="#B8860B", fontsize=9)
    ax.text(x0 + 0.1, 1.6, r"$x\in[0,2]$", color="#B8860B", fontsize=9)
    ax.text(x0 + 0.1, 1.3, r"$x^2\leq y\leq 2x$", color="#B8860B", fontsize=9)

    ax.set_xlim(-0.2, 2.4)
    ax.set_ylim(-0.4, 4.6)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("二重积分化为累次积分：先穿一条竖线", fontsize=12, color="#333333")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    return fig


def fig_double_integral_polar(figsize):
    """极坐标下的二重积分：扇形小格"""
    fig, ax = _new_axes(figsize)
    theta = np.linspace(0, np.pi / 2, 200)
    r_out = 2.0
    ax.fill_between(2 * np.cos(theta) * 0 + np.linspace(0, 1, 200), 0, np.linspace(0, 1, 200),
                    color="white")
    tt = np.linspace(0, np.pi / 2, 200)
    ax.plot(r_out * np.cos(tt), r_out * np.sin(tt), color=C_MAIN, lw=2)

    for r0, r1 in [(0.4, 0.9), (0.9, 1.4), (1.4, 1.9)]:
        th0, th1 = 0.15, 0.75
        ts = np.linspace(th0, th1, 30)
        ax.fill_between(r1 * np.cos(ts), r1 * np.sin(ts), r0 * np.sin(ts), color=C_FILL, alpha=0.5)
        ax.plot(r0 * np.cos(ts), r0 * np.sin(ts), color="#999999", lw=0.8)
        ax.plot(r1 * np.cos(ts), r1 * np.sin(ts), color="#999999", lw=0.8)

    ax.annotate("", xy=(1.9 * np.cos(0.15), 1.9 * np.sin(0.15)),
                xytext=(0.4 * np.cos(0.15), 0.4 * np.sin(0.15)),
                arrowprops=dict(arrowstyle="<->", color="#B8860B", lw=1.2))
    ax.text(1.55, 0.42, r"$dr$", color="#B8860B", fontsize=10)
    ax.text(0.95, 1.75, r"$r\,d\theta$", color="#B8860B", fontsize=10)
    ax.text(0.1, 2.15, r"$d\sigma = r\,dr\,d\theta$（面积元多一个 r）",
            color="#333333", fontsize=10, ha="left")

    ax.set_xlim(-0.2, 2.4)
    ax.set_ylim(-0.2, 2.5)
    ax.set_aspect("equal")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("极坐标换元：面积元从 dr dθ 变成 r dr dθ", fontsize=12, color="#333333")
    return fig


def fig_ode_direction_field(figsize):
    """一阶微分方程的方向场与解曲线"""
    fig, ax = _new_axes(figsize)
    x = np.linspace(-2, 2, 200)
    y = np.linspace(-2, 2, 200)
    X, Y = np.meshgrid(x[::9], y[::9])
    U = np.ones_like(X)
    V = X - Y          # y' = x - y
    N = np.sqrt(U ** 2 + V ** 2)
    ax.quiver(X, Y, U / N, V / N, color="#9EB9D4", scale=22, width=0.002)

    xs = np.linspace(-2, 2, 300)
    for C, col in [(-2.0, "#B8860B"), (0.0, C_ACCENT), (2.0, "#3B7D3B")]:
        ys = xs - 1 + C * np.exp(-xs)
        ax.plot(xs, ys, color=col, lw=1.8, label=f"C = {C:+.0f}")

    ax.set_xlim(-2, 2)
    ax.set_ylim(-2, 2)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(r"$y'=x-y$ 的方向场与一族解曲线", fontsize=12, color="#333333")
    ax.legend(loc="upper right", fontsize=9, frameon=False, title="初值不同，曲线平移")
    return fig


def fig_ode_second_order(figsize):
    """二阶常系数齐次方程：三种特征根对应的解形态"""
    fig, ax = _new_axes(figsize)
    t = np.linspace(0, 8, 400)
    ax.plot(t, 2 * np.exp(-0.2 * t), color="#3B7D3B", lw=1.8,
            label="两实根：单调衰减（不过零）")
    ax.plot(t, 3 * np.exp(-0.5 * t) * np.cos(2 * t), color=C_ACCENT, lw=1.8,
            label="共轭复根：振荡衰减")
    ax.plot(t, 0.6 * t * np.exp(-0.4 * t), color="#B8860B", lw=1.8,
            label="重根：(C1+C2t)e^(λt)")
    ax.axhline(0, color="#999999", lw=0.8)
    ax.set_xlim(0, 8)
    ax.set_ylim(-1.6, 2.4)
    ax.set_xlabel("t")
    ax.set_ylabel("y")
    ax.set_title("二阶常系数齐次：特征根决定解的形状", fontsize=12, color="#333333")
    ax.legend(loc="upper right", fontsize=9, frameon=False)
    return fig


# ============ 线性代数 ============

def fig_det_area(figsize):
    """行列式的有向面积意义（2×2）"""
    fig, ax = _new_axes(figsize)
    e1 = np.array([2.0, 0.5])
    e2 = np.array([0.6, 1.8])
    O = np.array([0, 0])

    poly = Polygon([O, e1, e1 + e2, e2], closed=True,
                   facecolor=C_FILL, edgecolor=C_MAIN, alpha=0.85, lw=1.8)
    ax.add_patch(poly)
    for v, c, lbl in [(e1, C_ACCENT, r"$\mathbf{a}=(2,\ 0.5)$"), (e2, "#B8860B", r"$\mathbf{b}=(0.6,\ 1.8)$")]:
        ax.annotate("", xy=v, xytext=O,
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=2))
        ax.text(v[0] + 0.08, v[1] + (0.12 if c == C_ACCENT else -0.3), lbl, color=c, fontsize=10)

    det = np.linalg.det(np.array([e1, e2]))
    ax.text(1.0, -0.75, f"det = 2×1.8 − 0.6×0.5 = {det:.1f}\n即平行四边形面积",
            color="#333333", fontsize=11, ha="center",
            bbox=dict(boxstyle="round,pad=0.35", fc="#F7F7F7", ec="#CCCCCC"))

    ax.set_xlim(-0.5, 3.4)
    ax.set_ylim(-1.3, 3.0)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("2×2 行列式 = 两个向量张成的有向面积", fontsize=12, color="#333333")
    return fig


def fig_det_expand(figsize):
    """按行展开：余子式的结构"""
    fig, ax = _new_axes(figsize)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def grid(x0, y0, cells, edge="", show_expand=False):
        for i, row in enumerate(cells):
            for j, val in enumerate(row):
                ax.add_patch(Rectangle((x0 + j * 0.75, y0 - i * 0.75), 0.75, 0.75,
                                       fc="#F7F9FC" if not show_expand else "white",
                                       ec="#999999", lw=1))
                ax.text(x0 + j * 0.75 + 0.375, y0 - i * 0.75 + 0.375, val,
                        ha="center", va="center", fontsize=11)
        ax.add_patch(Rectangle((x0, y0 - 2 * 0.75), 2.25, 2.25, fill=False,
                               ec=C_ACCENT, lw=2, ls="--"))

    grid(0.6, 4.6, [["$a_{11}$", "$a_{12}$", "$a_{13}$"], ["$a_{21}$", "$a_{22}$", "$a_{23}$"], ["$a_{31}$", "$a_{32}$", "$a_{33}$"]])
    ax.text(0.6, 5.35, "3×3 行列式 D（虚线框选中第一行）", fontsize=10, color="#333333")
    ax.text(2.0, 3.55, "沿第一行展开", fontsize=11, color=C_ACCENT, ha="center")

    ax.annotate("", xy=(3.35, 4.0), xytext=(2.95, 4.0),
                arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=1.6))

    # 余子式 M11
    ax.text(3.6, 4.9, r"$M_{11}$", fontsize=11, color=C_MAIN)
    for i, row in enumerate([["$a_{22}$", "$a_{23}$"], ["$a_{32}$", "$a_{33}$"]]):
        for j, val in enumerate(row):
            ax.add_patch(Rectangle((3.6 + j * 0.8, 4.55 - i * 0.8), 0.8, 0.8,
                                   fc="#EAF1F8", ec="#999999"))
            ax.text(3.6 + j * 0.8 + 0.4, 4.55 - i * 0.8 + 0.4, val, ha="center", va="center", fontsize=10)

    ax.text(5.4, 4.35, "同理 M₁₂、M₁₃\n（每次划掉一行一列）", fontsize=9, color="#666666")

    ax.text(0.6, 1.95, r"$D = a_{11}M_{11} - a_{12}M_{12} + a_{13}M_{13}$",
            fontsize=13, color="#333333")
    ax.text(0.6, 1.15, "符号 (−1)^{i+j} 交替，这就是「代数余子式」",
            fontsize=9.5, color="#666666")
    return fig


def fig_matrix_transform(figsize):
    """矩阵 = 线性变换：正方形网格被拉伸/旋转"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    A = np.array([[1.4, 0.6], [0.2, 1.2]])

    for ax, M, title in [(axs[0], np.eye(2), "变换前：单位网格"),
                         (axs[1], A, "变换后：A 作用的结果")]:
        for gx in np.arange(-1, 2):
            for gy in np.arange(-1, 2):
                pts = np.array([[gx, gy], [gx + 1, gy], [gx + 1, gy + 1], [gx, gy + 1]])
                pts2 = pts @ M.T
                ax.add_patch(Polygon(pts2, closed=True, fill=False, ec="#9EB9D4", lw=0.8))
        ax.annotate("", xy=M @ np.array([1, 0]), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=1.8))
        ax.annotate("", xy=M @ np.array([0, 1]), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color="#B8860B", lw=1.8))
        ax.set_xlim(-2.6, 2.6)
        ax.set_ylim(-2.6, 2.6)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_title(title, fontsize=10.5, color="#333333")
    axs[0].text(0.2, -2.45, "基向量 e₁, e₂", fontsize=8.5, color="#666666")
    axs[1].text(0.2, -2.45, "像向量 Ae₁, Ae₂", fontsize=8.5, color="#666666")
    plt.subplots_adjust(wspace=0.15)
    return fig


def fig_row_reduce(figsize):
    """高斯消元：阶梯形"""
    fig, ax = _new_axes(figsize)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    mats = [
        ("原矩阵", [["2", "4", "−2"], ["1", "3", "1"], ["3", "5", "−3"]], 0.5),
        ("第 1 步：主元消元", [["2", "4", "−2"], ["0", "1", "2"], ["0", "−1", "0"]], 3.6),
        ("第 2 步：阶梯形", [["2", "4", "−2"], ["0", "1", "2"], ["0", "0", "2"]], 6.7),
    ]
    for title, cells, x0 in mats:
        ax.text(x0, 4.45, title, fontsize=9.5, color="#333333")
        for i, row in enumerate(cells):
            for j, val in enumerate(row):
                fc = "#EAF1F8" if (j == i or (j > i and cells[i][j] == "0")) else "white"
                ax.add_patch(Rectangle((x0 + j * 0.85, 3.5 - i * 0.85), 0.85, 0.85, fc=fc, ec="#999999"))
                ax.text(x0 + j * 0.85 + 0.42, 3.5 - i * 0.85 + 0.42, val,
                        ha="center", va="center", fontsize=10)
        ax.add_patch(Rectangle((x0, 1.8), 2.55, 2.55, fill=False, ec="#BBBBBB", lw=1.2))

    for x in (3.15, 6.25):
        ax.annotate("", xy=(x + 0.3, 2.9), xytext=(x, 2.9),
                    arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=1.6))

    ax.text(0.5, 1.1, "阶梯形的非零行数 = 秩 r(A)；主元所在列 = 主元列",
            fontsize=10, color=C_ACCENT)
    ax.text(0.5, 0.55, "下面要数的「自由未知量」= 未知数个数 − 秩",
            fontsize=9.5, color="#666666")
    return fig


def fig_rank_nullity(figsize):
    """秩-零化度：映射把平面压成直线"""
    fig, ax = _new_axes(figsize)
    A = np.array([[1.0, 0.8], [0.6, 0.48]])   # rank 1
    for gx in np.arange(-2, 2):
        for gy in np.arange(-2, 2):
            pts = np.array([[gx, gy], [gx + 1, gy], [gx + 1, gy + 1], [gx, gy + 1]])
            ax.add_patch(Polygon(pts @ A.T, closed=True, fill=False, ec="#CFD8E3", lw=0.8))

    # 像空间：一条直线
    d = np.array([1.0, 0.6]) / np.linalg.norm([1.0, 0.6])
    ax.plot([-3 * d[0], 3 * d[0]], [-3 * d[1], 3 * d[1]], color=C_ACCENT, lw=2.2)
    ax.text(2.0, 1.5, "像空间 Im(A)\n维数 = r(A) = 1", color=C_ACCENT, fontsize=9.5)

    # 零空间方向
    n = np.array([-0.8, 1.0]) / np.linalg.norm([-0.8, 1.0])
    ax.annotate("", xy=1.6 * n, xytext=-1.6 * n,
                arrowprops=dict(arrowstyle="<|-|>", color="#3B7D3B", lw=1.8, ls="--"))
    ax.text(-2.55, 1.75, "零空间 N(A)\n维数 = 2 − r(A) = 1", color="#3B7D3B", fontsize=9.5)

    ax.plot(0, 0, "o", color="#333333", ms=5)
    ax.set_xlim(-2.8, 3.2)
    ax.set_ylim(-2.2, 2.6)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("秩-零化度定理：r(A) + dim N(A) = n", fontsize=11.5, color="#333333")
    return fig


def fig_solution_structure(figsize):
    """方程组解的结构：齐次解平面 + 特解平移"""
    fig, ax = _new_axes(figsize)
    # 齐次解是一条过原点的直线（n-r=1）
    t = np.linspace(-2.4, 2.4, 50)
    d = np.array([1.0, 0.55]) / np.linalg.norm([1.0, 0.55])
    ax.plot(d[0] * t, d[1] * t, color=C_MAIN, lw=2, label="齐次解 N(A)：过原点")
    ax.plot(0, 0, "o", color=C_MAIN, ms=6)

    p = np.array([1.6, 0.2])
    ax.plot(p[0] + d[0] * t, p[1] + d[1] * t, color=C_ACCENT, lw=2, label="非齐次通解：η + 特解")
    ax.plot(p[0], p[1], "o", color=C_ACCENT, ms=6)
    ax.annotate("", xy=p, xytext=(0, 0),
                arrowprops=dict(arrowstyle="-|>", color="#B8860B", lw=1.6))
    ax.text(0.55, 0.42, "特解 η*", color="#B8860B", fontsize=10)
    ax.text(p[0] + 0.1, p[1] - 0.35, "平行移动", color=C_ACCENT, fontsize=9)

    ax.set_xlim(-2.6, 4.2)
    ax.set_ylim(-1.6, 2.0)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("非齐次解 = 特解 + 齐次解（整族平移）", fontsize=11.5, color="#333333")
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    return fig


def fig_eigen_direction(figsize):
    """特征向量：被 A 作用后方向不变，只按 λ 缩放"""
    fig, ax = _new_axes(figsize)
    A = np.array([[1.8, 0.6], [0.6, 1.2]])
    vals, vecs = np.linalg.eigh(A)          # 升序：lambda1 < lambda2

    for i, (lam, v) in enumerate(zip(vals, vecs)):
        col = [C_ACCENT, "#3B7D3B"][i]
        if v[1] < 0:                        # 统一指向上半平面，箭头不会被裁掉
            v = -v
        # 特征方向（虚线延长），强调"整条直线上的向量都被压/拉"
        ax.plot([-1.9 * v[0], 1.9 * v[0]], [-1.9 * v[1], 1.9 * v[1]],
                color=col, lw=0.8, ls=":", alpha=0.55, zorder=0)
        # 原特征向量 v（实线箭头，单位长）
        ax.annotate("", xy=v, xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=2.4))
        # A v = lambda v（虚线箭头，长度就是 lambda）
        ax.annotate("", xy=lam * v, xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=1.6, alpha=0.75, ls="--"))
        # 标签位置手工排布（两个方向固定，避免互相压字）
        v_pos = [(-0.66, 0.62, "right"), (0.62, 0.66, "left")][i]
        lam_pos = [(-0.80, 1.02, "right"), (1.32, 1.62, "left")][i]
        ax.text(v_pos[0], v_pos[1], rf"$v_{i + 1}$", color=col, fontsize=10.5, ha=v_pos[2])
        ax.text(lam_pos[0], lam_pos[1],
                rf"$Av_{i + 1}=\lambda_{i + 1}v_{i + 1}$" + "\n" + rf"$\lambda_{i + 1}={lam:.2f}$",
                color=col, fontsize=8.5, va="bottom", ha=lam_pos[2])

    ax.axhline(0, color="#EEEEEE", lw=0.8, zorder=0)
    ax.axvline(0, color="#EEEEEE", lw=0.8, zorder=0)
    ax.plot(0, 0, "o", color="#333333", ms=4)
    ax.set_xlim(-1.9, 2.4)
    ax.set_ylim(-0.05, 2.45)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("特征向量的定义：Av = λv，方向不转，只伸缩", fontsize=11.5, color="#333333")
    return fig


def fig_eigen_lambda_cases(figsize):
    """同一个特征方向上 λ 的五种取值：拉长/缩短/不变/压扁/反向"""
    lam_list = [2.0, 0.5, 1.0, 0.0, -2.0]
    tags = ["拉长 2 倍", "缩到一半", "完全不变", "压成零向量", "反向、放大 2 倍"]
    fig, axes = plt.subplots(1, 5, figsize=figsize)
    v = np.array([0.809, 0.588])            # 与水平约 36°，避免和坐标轴重合

    for ax, lam, tg in zip(axes, lam_list, tags):
        ax.set_facecolor("white")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)

        # 特征方向所在的整条直线（强调"直线不变"）
        ax.plot([-1.3 * v[0], 1.3 * v[0]], [-1.3 * v[1], 1.3 * v[1]],
                color="#C8C8C8", lw=0.9, ls=":", zorder=0)

        # 变换后：Av = λv（蓝色实线箭头）
        col = C_ACCENT if lam == 0 else C_MAIN
        if lam == 0:
            ax.plot(0, 0, "o", color=C_ACCENT, ms=8, zorder=5)
            ax.text(0.14, -0.34, r"$Av=0$", color=C_ACCENT, fontsize=9)
        else:
            ax.annotate("", xy=lam * v, xytext=(0, 0),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2), zorder=3)
            ax.text(lam * v[0] * 0.55 + 0.06, lam * v[1] * 0.55 - 0.30,
                    r"$Av$", color=col, fontsize=9, zorder=8,
                    bbox=dict(fc="white", ec="none", pad=1.2))

        # 原向量 v（含灰虚线箭头 + 单位长度空心圆标记）
        ax.annotate("", xy=v, xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color="#AAAAAA", lw=1.2,
                                    ls=(0, (4, 3))), zorder=2)
        ax.plot(v[0], v[1], "o", mfc="white", mec="#999999", mew=1.2, ms=8, zorder=7)
        ax.text(v[0] - 0.30, v[1] + 0.10, r"$v$", color="#777777", fontsize=9, zorder=8,
                bbox=dict(fc="white", ec="none", pad=1.2))

        ax.plot(0, 0, "o", color="#333333", ms=3.5, zorder=6)
        ax.set_xlim(-1.72, 1.72)
        ax.set_ylim(-1.28, 1.28)
        ax.set_aspect("equal")
        ax.set_title(rf"$\lambda={lam:g}$" + "\n" + tg, fontsize=9.5, color="#333333")

    fig.suptitle("同一个特征方向上的五种 λ：只改长度与朝向，不改这条直线",
                 fontsize=11.5, color="#333333", y=1.0)
    fig.tight_layout()
    return fig


def fig_eigen_rotation_domain(figsize):
    """旋转 90°：实平面里没有实特征向量，复数域上特征值为 ±i"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize)

    def _clean(ax):
        ax.set_facecolor("white")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.tick_params(left=False, bottom=False, labelleft=False, labelbottom=False)

    # ---- 左：实平面 ----
    _clean(ax1)
    ax1.annotate("", xy=(1.30, 0), xytext=(-1.20, 0),
                 arrowprops=dict(arrowstyle="-|>", color="#BBBBBB", lw=0.9,
                                 ls=(0, (2, 3))))
    ax1.annotate("", xy=(1, 0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1.8,
                                 ls=(0, (4, 3))))
    ax1.annotate("", xy=(0, 1), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=C_MAIN, lw=2.2))
    ax1.annotate("", xy=(0.58, 0.58), xytext=(0.58, 0),
                 arrowprops=dict(arrowstyle="-|>", color=C_AUX, lw=1.0,
                                 connectionstyle="arc3,rad=0.35"))
    ax1.text(0.70, 0.04, "转 90°", color=C_AUX, fontsize=8.5,
             bbox=dict(fc="white", ec="none", pad=1.0))
    ax1.text(0.46, -0.26, r"$x=(1,0)$", color="#777777", fontsize=9)
    ax1.text(-0.14, 1.06, r"$Ax=(0,1)$", color=C_MAIN, fontsize=9)
    ax1.text(-1.16, 0.10, "原来那条直线", color="#999999", fontsize=8)
    ax1.plot(0, 0, "o", color="#333333", ms=3.5, zorder=5)
    ax1.set_xlim(-1.22, 1.36)
    ax1.set_ylim(-0.48, 1.34)
    ax1.set_aspect("equal")
    ax1.set_title("实平面：向量被转走，回不到原直线", fontsize=9.5, color="#333333")

    # ---- 右：复平面 ----
    _clean(ax2)
    th = np.linspace(0, 2 * np.pi, 400)
    ax2.plot(np.cos(th), np.sin(th), color="#DDDDDD", lw=0.9, ls="--", zorder=0)
    ax2.annotate("", xy=(1.35, 0), xytext=(-1.35, 0),
                 arrowprops=dict(arrowstyle="-|>", color="#BBBBBB", lw=0.9))
    ax2.annotate("", xy=(0, 1.35), xytext=(0, -1.35),
                 arrowprops=dict(arrowstyle="-|>", color="#BBBBBB", lw=0.9))
    ax2.plot([0, 0], [1, -1], "o", color=C_ACCENT, ms=8, zorder=4)
    ax2.text(0.10, 1.02, r"$\lambda_1=i$", color=C_ACCENT, fontsize=9.5)
    ax2.text(0.10, -1.16, r"$\lambda_2=-i$", color=C_ACCENT, fontsize=9.5)
    ax2.text(1.16, -0.16, "实轴", color="#888888", fontsize=8.5)
    ax2.text(0.08, 1.18, "虚轴", color="#888888", fontsize=8.5)
    ax2.set_xlim(-1.45, 1.45)
    ax2.set_ylim(-1.45, 1.45)
    ax2.set_aspect("equal")
    ax2.set_title("复数域：两个特征值落在虚轴上", fontsize=9.5, color="#333333")

    fig.tight_layout()
    return fig


def fig_eigen_spectrum(figsize):
    """特征值的代数重数与几何重数（对角化条件）"""
    fig, ax = _new_axes(figsize)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis("off")

    ax.text(0.4, 4.6, "可对角化 ⇔ 每个特征值的几何重数 = 代数重数", fontsize=11, color=C_ACCENT)

    rows = [("λ = 2", "代数重数 2", "几何重数 2", "可对角化", "#3B7D3B"),
            ("λ = 1", "代数重数 2", "几何重数 1", "不可对角化", C_ACCENT)]
    for i, (lam, alg, geo, ok, col) in enumerate(rows):
        y = 3.5 - i * 1.5
        ax.add_patch(Rectangle((0.4, y), 9.2, 1.15, fc="#F7F9FC", ec="#DDDDDD"))
        ax.text(0.7, y + 0.42, lam, fontsize=11, color=C_MAIN)
        ax.text(2.5, y + 0.42, alg, fontsize=10)
        ax.text(4.8, y + 0.42, geo, fontsize=10)
        ax.text(7.0, y + 0.42, ok, fontsize=10, color=col)

    ax.text(0.4, 0.5, "几何重数 = n − r(λE − A)，永远 ≥ 1 且 ≤ 代数重数",
            fontsize=9.5, color="#666666")
    return fig


def fig_gaoshu_map(figsize):
    """高数九章知识地图：一元主线 + 横向拓展"""
    from matplotlib.patches import FancyBboxPatch

    fig, ax = _new_axes(figsize)
    ax.set_xlim(0, 9.6)
    ax.set_ylim(1.15, 8.0)
    ax.axis("off")

    def node(x, y, text, w=2.55, h=0.72, fc=C_FILL, ec=C_MAIN, fs=9.5, sub=None):
        box = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                             boxstyle="round,pad=0.03,rounding_size=0.15",
                             fc=fc, ec=ec, lw=1.3, zorder=3)
        ax.add_patch(box)
        if sub:
            ax.text(x, y + 0.14, text, ha="center", va="center", fontsize=fs, color="#1F3550", zorder=4)
            ax.text(x, y - 0.16, sub, ha="center", va="center", fontsize=7, color="#8A8A8A", zorder=4)
        else:
            ax.text(x, y, text, ha="center", va="center", fontsize=fs, color="#1F3550", zorder=4)

    # 节点：左列一元主线
    node(2.5, 7.1, "函数、极限与连续")
    node(2.5, 5.9, "导数与微分")
    node(2.5, 4.7, "不定积分")
    node(2.5, 3.5, "定积分及其应用", fc="#CFE0EF")
    node(2.5, 2.3, "反常积分", fc="white", ec="#9EB9D4")

    # 右列横向拓展
    node(6.5, 5.9, "中值定理与导数应用", fc="#E8EEF5")
    node(6.5, 4.7, "多元函数微分学", fc="#E8EEF5", h=0.92, sub="以极限与一元微分为基础")
    node(6.5, 3.5, "二重积分", fc="#E8EEF5")
    node(6.5, 2.3, "常微分方程", fc="#E8EEF5")

    # 左侧层级标签
    for y, label in [(7.1, "基础"), (5.9, "一元微分"), (4.1, "一元积分")]:
        if label:
            ax.text(0.45, y, label, fontsize=8.5, color="#8A8A8A", rotation=90, va="center")

    # 竖向箭头（主线）
    for y0, y1 in [(6.74, 6.28), (5.54, 5.08), (4.34, 3.88), (3.14, 2.68)]:
        ax.annotate("", xy=(2.5, y1), xytext=(2.5, y0),
                    arrowprops=dict(arrowstyle="-|>", color=C_MAIN, lw=1.5))

    # 横向箭头
    ax.annotate("", xy=(5.15, 5.9), xytext=(3.82, 5.9),
                arrowprops=dict(arrowstyle="-|>", color=C_AUX, lw=1.2))
    ax.annotate("", xy=(6.5, 5.52), xytext=(6.5, 5.2),
                arrowprops=dict(arrowstyle="-|>", color=C_AUX, lw=1.2))
    ax.annotate("", xy=(6.5, 4.2), xytext=(6.5, 3.88),
                arrowprops=dict(arrowstyle="-|>", color=C_AUX, lw=1.2))

    # 定积分 -> 常微分方程（走右下空白，避开方框）
    ax.annotate("", xy=(5.15, 2.42), xytext=(3.82, 3.42),
                arrowprops=dict(arrowstyle="-|>", color=C_AUX, lw=1.2,
                                connectionstyle="arc3,rad=0.16"))

    # 导数 <-> 不定积分：互逆
    ax.annotate("", xy=(2.5, 5.02), xytext=(2.5, 5.56),
                arrowprops=dict(arrowstyle="<|-|>", color=C_ACCENT, lw=1.2, ls="--"))
    ax.text(1.02, 5.29, "互逆", fontsize=7.5, color=C_ACCENT, ha="center")

    # 角标说明
    ax.text(9.4, 7.85, "约 116 分", fontsize=9, color=C_ACCENT, ha="right")
    ax.text(0.55, 1.45, "蓝实线：主干推导顺序\n灰箭头：横向依赖",
            fontsize=7.5, color="#8A8A8A", va="center")
    ax.set_title("高等数学知识地图：先立一元，再铺多元", fontsize=12, color="#333333", pad=6)
    return fig


def fig_implicit_function(figsize):
    """隐函数：左半流程图，右半圆的隐式表达（F_y≠0 vs 竖直切线）"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1.15, 1]})

    # 左：流程
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10)
    ax1.axis("off")
    steps = [
        ("方程 F(x, y) = 0", C_FILL, C_MAIN),
        ("检查 F_y ≠ 0（局部能解出 y）", "white", "#9EB9D4"),
        ("两边对 x 求导，把 y 看成 y(x)", C_FILL, C_MAIN),
        ("解出 y′ = −F_x / F_y", "#FBE4E4", C_ACCENT),
        ("再求导得 y″；用于切线、极值、凹凸", "white", "#9EB9D4"),
    ]
    for i, (txt, fc, ec) in enumerate(steps):
        y = 8.3 - i * 1.72
        box = FancyBboxPatch((0.5, y - 0.62), 9.0, 1.24,
                             boxstyle="round,pad=0.04,rounding_size=0.2",
                             fc=fc, ec=ec, lw=1.2, zorder=3)
        ax1.add_patch(box)
        ax1.text(5.0, y, txt, ha="center", va="center", fontsize=9, color="#1F3550", zorder=4)
        if i < len(steps) - 1:
            ax1.annotate("", xy=(5.0, y - 1.14), xytext=(5.0, y - 0.68),
                         arrowprops=dict(arrowstyle="-|>", color=C_MAIN, lw=1.3))
    ax1.set_title("不解出 y，直接在方程上操作", fontsize=11, color="#333333")

    # 右：圆 x²+y²=25 的局部弧（含 P、Q 两点）
    th = np.linspace(np.deg2rad(-42), np.deg2rad(62), 400)
    ax2.plot(5 * np.cos(th), 5 * np.sin(th), color=C_MAIN, lw=2.4)
    ax2.set_aspect("equal")
    ax2.set_xlim(-0.3, 8.6)
    ax2.set_ylim(-4.0, 6.4)
    ax2.set_xticks([])
    ax2.set_yticks([])
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    ax2.spines["left"].set_color("#BBBBBB")
    ax2.spines["bottom"].set_color("#BBBBBB")

    # P(3,4)：正常切点
    ax2.plot([0, 3], [0, 4], color="#AAAAAA", lw=1, ls="--")
    ax2.plot(3, 4, "o", color=C_ACCENT, ms=7, zorder=5)
    xs = np.linspace(0.6, 5.6, 50)
    ax2.plot(xs, 4 - 0.75 * (xs - 3), color=C_ACCENT, lw=1.8)
    ax2.text(3.42, 4.9, "P(3,4)：F_y=8≠0\ny′=−x/y=−3/4", fontsize=8.5, color=C_ACCENT,
             bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.75))
    ax2.text(0.05, 1.15, "半径斜率 4/3\n切线与之垂直", fontsize=7.5, color="#8A8A8A")

    # Q(5,0)：竖直切线
    ax2.plot(5, 0, "o", color="#B8860B", ms=7, zorder=5)
    ax2.plot([5, 5], [-2.4, 2.4], color="#B8860B", lw=1.8)
    ax2.annotate("Q(5,0)：F_y=0\n切线竖直，y′不存在", xy=(5.05, -0.05), xytext=(5.55, -3.6),
                 fontsize=8.5, color="#B8860B",
                 arrowprops=dict(arrowstyle="->", color="#B8860B", lw=0.9))
    ax2.text(5.2, 2.35, "此点交换角色：\nx 可写成 x(y)", fontsize=7.5, color="#B8860B",
             bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.7))

    ax2.set_title("同一个圆，两个点的处境不同", fontsize=11, color="#333333")
    plt.subplots_adjust(wspace=0.08)
    return fig


def fig_trig_rational(figsize):
    """三角有理式：万能代换的几何来源 + sin^m cos^n 的分情况处理"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1, 1.2]})

    # 左：半角关系
    th = np.linspace(0, 2 * np.pi, 400)
    ax1.plot(np.cos(th), np.sin(th), color=C_MAIN, lw=1.8)
    a = 0.95
    ax1.plot([0, np.cos(a)], [0, np.sin(a)], color=C_ACCENT, lw=2)
    ax1.plot([np.cos(a), np.cos(a)], [0, np.sin(a)], color="#B0B0B0", lw=1, ls=":")
    ax1.plot([0, 1], [0, 0], color="#B0B0B0", lw=1)
    arc = np.linspace(0, a, 80)
    ax1.plot(0.3 * np.cos(arc), 0.3 * np.sin(arc), color="#B8860B", lw=1.6)
    ax1.text(0.36, 0.20, r"$\frac{x}{2}$", color="#B8860B", fontsize=10)
    ax1.plot(1, 0, "o", color="#777777", ms=4)
    ax1.text(1.02, -0.16, "1", color="#777777", fontsize=9)

    ax1.text(-1.9, 1.22, r"令 $t=\tan\frac{x}{2}$", fontsize=11, color=C_ACCENT)
    ax1.text(-1.9, -1.28,
             r"$\sin x=\dfrac{2t}{1+t^2}$" + "\n" + r"$\cos x=\dfrac{1-t^2}{1+t^2}$" + "\n" + r"$dx=\dfrac{2\,dt}{1+t^2}$",
             fontsize=9, color="#1F3550")
    ax1.set_xlim(-1.95, 1.35)
    ax1.set_ylim(-1.45, 1.45)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("半角一换，三角就变有理", fontsize=10.5, color="#333333")

    # 右：分情况
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.text(0.2, 9.5, r"$\int \sin^m x\cos^n x\,dx$  怎么拆", fontsize=10.5, color=C_MAIN)
    rows = [
        ("m 为奇数", "拆一个 sin x，凑 $d(\\cos x)$", "余下全化 cos", C_FILL),
        ("n 为奇数", "拆一个 cos x，凑 $d(\\sin x)$", "余下全化 sin", C_FILL),
        ("m、n 都为偶数", "降幂：$\\sin^2=\\frac{1-\\cos 2x}{2}$", "降到一次为止", "#FBE4E4"),
    ]
    for i, (cond, how, note, fc) in enumerate(rows):
        y = 7.9 - i * 2.55
        box = FancyBboxPatch((0.15, y - 1.0), 9.6, 1.95,
                             boxstyle="round,pad=0.04,rounding_size=0.18",
                             fc=fc, ec=(C_ACCENT if fc == "#FBE4E4" else C_MAIN), lw=1.1)
        ax2.add_patch(box)
        ax2.text(0.45, y + 0.52, cond, fontsize=9.5, color="#1F3550")
        ax2.text(0.45, y - 0.05, how, fontsize=9, color="#1F3550")
        ax2.text(0.45, y - 0.62, note, fontsize=7.5, color="#8A8A8A")
    return fig


def fig_function_graph(figsize):
    """函数作图：五步流程 + 一个带斜渐近线的例子"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1.1, 1]})

    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 10.4)
    ax1.axis("off")
    steps = [
        "① 定义域、奇偶性、周期性",
        "② 求 f′：单调区间与极值",
        "③ 求 f″：凹凸区间与拐点",
        "④ 求渐近线（水平 / 垂直 / 斜）",
        "⑤ 描关键点，按趋势连线",
    ]
    for i, txt in enumerate(steps):
        y = 9.4 - i * 1.9
        box = FancyBboxPatch((0.15, y - 0.62), 9.5, 1.24,
                             boxstyle="round,pad=0.04,rounding_size=0.18",
                             fc=C_FILL if i % 2 == 0 else "white",
                             ec=C_MAIN if i % 2 == 0 else "#9EB9D4", lw=1.1)
        ax1.add_patch(box)
        ax1.text(4.9, y, txt, ha="center", va="center", fontsize=9.2, color="#1F3550")
        if i < len(steps) - 1:
            ax1.annotate("", xy=(4.9, y - 1.32), xytext=(4.9, y - 0.72),
                         arrowprops=dict(arrowstyle="-|>", color=C_MAIN, lw=1.3))
    ax1.set_title("作图不是描点，是按信息定形", fontsize=10.5, color="#333333")

    # 右：y = x + 1/x
    for seg in (np.linspace(-4.5, -0.32, 400), np.linspace(0.32, 4.5, 400)):
        ax2.plot(seg, seg + 1 / seg, color=C_MAIN, lw=2)
    xg = np.linspace(-4.4, 4.4, 50)
    ax2.plot(xg, xg, color=C_ACCENT, lw=1, ls="--")
    ax2.axvline(0, color="#BBBBBB", lw=1, ls=":")
    ax2.plot([1, -1], [2, -2], "o", color="#B8860B", ms=6)
    ax2.annotate("(1,2)", xy=(1, 2), xytext=(1.7, 2.55), fontsize=8, color="#B8860B",
                 arrowprops=dict(arrowstyle="->", color="#B8860B", lw=0.8))
    ax2.annotate("(−1,−2)", xy=(-1, -2), xytext=(-2.4, -3.2), fontsize=8, color="#B8860B",
                 arrowprops=dict(arrowstyle="->", color="#B8860B", lw=0.8))
    ax2.text(3.1, 2.55, "斜渐近线 y=x", fontsize=8, color=C_ACCENT)
    ax2.text(-0.42, 3.9, "垂直渐近线 x=0", fontsize=8, color="#8A8A8A", rotation=90,
             ha="right", va="top")
    ax2.set_xlim(-4.6, 4.6)
    ax2.set_ylim(-4.6, 4.6)
    ax2.set_xticks([-4, -2, 0, 2, 4])
    ax2.set_yticks([-4, -2, 0, 2, 4])
    ax2.set_xlabel("x")
    ax2.set_ylabel("y")
    ax2.set_title(r"$y=x+\frac{1}{x}$：两条渐近线 + 一对极值", fontsize=10.5, color="#333333")
    return fig


def fig_ode_geometry(figsize):
    """微分方程的几何应用：切线条件 → 解族"""
    from matplotlib.patches import FancyBboxPatch

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1, 0.95]})

    x = np.linspace(-2.2, 2.2, 400)
    for C, alpha in [(-1.5, 0.45), (0.0, 1.0), (1.5, 0.45)]:
        ax1.plot(x, x ** 2 + C, color=C_MAIN, lw=1.6, alpha=alpha)
        ax1.text(2.28, 4.84 + C, f"C={C:+g}", fontsize=8, color=C_MAIN, va="center", alpha=alpha)
    x0 = 1.0
    ax1.plot([x0], [x0 ** 2], "o", color=C_ACCENT, ms=6)
    xs = np.linspace(0.1, 1.9, 40)
    ax1.plot(xs, 1 + 2 * (xs - x0), color=C_ACCENT, lw=1.8)
    ax1.annotate(r"切线斜率 $=2x_0$", xy=(1.0, 1.0), xytext=(0.05, 1.9),
                 fontsize=8.5, color=C_ACCENT,
                 arrowprops=dict(arrowstyle="->", color=C_ACCENT, lw=0.9))
    ax1.set_xlim(-2.3, 2.9)
    ax1.set_ylim(-2.2, 7.1)
    ax1.set_xlabel("x")
    ax1.set_ylabel("y")
    ax1.set_title("条件 y′=2x 给出了一族抛物线", fontsize=10.5, color="#333333")

    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    steps = ["设未知函数 y = y(x)", "把几何/物理条件译成方程", "代入初始条件定常数", "解出后回代检验"]
    for i, txt in enumerate(steps):
        y = 8.0 - i * 2.4
        box = FancyBboxPatch((0.2, y - 0.85), 9.5, 1.7,
                             boxstyle="round,pad=0.04,rounding_size=0.18",
                             fc=C_FILL if i < 3 else "#E8F4E8",
                             ec=C_MAIN if i < 3 else "#3B7D3B", lw=1.1)
        ax2.add_patch(box)
        ax2.text(4.95, y, txt, ha="center", va="center", fontsize=9, color="#1F3550")
        if i < 3:
            ax2.annotate("", xy=(4.95, y - 1.5), xytext=(4.95, y - 0.9),
                         arrowprops=dict(arrowstyle="-|>", color=C_MAIN, lw=1.3))
    return fig


def fig_ode_rate(figsize):
    """变化率模型：牛顿冷却定律的三条解曲线"""
    fig, ax = _new_axes(figsize)
    t = np.linspace(0, 8, 400)
    for k, alpha in [(0.3, 0.5), (0.7, 1.0), (1.4, 0.5)]:
        ax.plot(t, 20 + 80 * np.exp(-k * t), color=C_MAIN, lw=1.8, alpha=alpha)
    ax.axhline(20, color=C_ACCENT, lw=1.2, ls="--")
    ax.text(6.2, 23.5, "环境温度 20", fontsize=9, color=C_ACCENT)
    ax.annotate("初始 100℃", xy=(0, 100), xytext=(0.6, 96), fontsize=9, color=C_MAIN,
                arrowprops=dict(arrowstyle="->", color=C_MAIN, lw=0.9))
    ax.text(3.6, 62, r"$\dfrac{dT}{dt}=-k(T-T_0)$,  $T_0=20$", fontsize=11, color="#1F3550")
    ax.text(3.6, 52, "k 越大，降得越快（三条曲线）", fontsize=8.5, color="#8A8A8A")
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 108)
    ax.set_xlabel("t（时间）")
    ax.set_ylabel("T（温度）")
    ax.set_title("冷却问题：温度无限接近环境温度，但不会低于它", fontsize=11, color="#333333")
    return fig


def fig_quadratic_contour(figsize):
    """二次型的等值线：正定 / 不定"""
    fig, axs = plt.subplots(1, 3, figsize=figsize)
    u = np.linspace(-2, 2, 220)
    v = np.linspace(-2, 2, 220)
    U, V = np.meshgrid(u, v)

    cases = [
        (U ** 2 + 3 * V ** 2 + 0.6 * U * V, "正定：椭圆，处处为正", "λ₁, λ₂ > 0"),
        (U ** 2 - 3 * V ** 2, "不定：双曲线，有正有负", "λ₁ > 0, λ₂ < 0"),
        (U ** 2 + 0.02 * V ** 2, "半正定：压扁的椭圆", "λ₁ > 0, λ₂ = 0"),
    ]
    for ax, (Z, title, note) in zip(axs, cases):
        ax.contour(U, V, Z, levels=10, colors=C_MAIN, linewidths=0.8)
        ax.axhline(0, color="#EEEEEE", lw=0.8, zorder=0)
        ax.axvline(0, color="#EEEEEE", lw=0.8, zorder=0)
        ax.set_xlim(-2, 2)
        ax.set_ylim(-2, 2)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.set_title(title, fontsize=9.5, color="#333333")
        ax.text(0, -2.25, note, fontsize=8.5, color="#666666", ha="center")
    plt.subplots_adjust(wspace=0.15)
    return fig


def fig_quadratic_standard(figsize):
    """二次型标准化：斜椭圆转正"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    u = np.linspace(-2, 2, 220)
    v = np.linspace(-2, 2, 220)
    U, V = np.meshgrid(u, v)

    Z1 = 1.6 * U ** 2 + 0.9 * V ** 2 - 1.2 * U * V     # 含交叉项
    Z2 = 0.75 * U ** 2 + 1.85 * V ** 2                 # 已标准化

    for ax, Z, title, note in [(axs[0], Z1, "原二次型：带交叉项 xy", "等值线是斜椭圆"),
                               (axs[1], Z2, "标准形：只有平方项", "等值线轴对齐")]:
        ax.contour(U, V, Z, levels=9, colors=C_MAIN, linewidths=0.9)
        ax.axhline(0, color="#EEEEEE", lw=0.8, zorder=0)
        ax.axvline(0, color="#EEEEEE", lw=0.8, zorder=0)
        ax.set_xlim(-2, 2)
        ax.set_ylim(-2, 2)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_title(title, fontsize=10, color="#333333")
        ax.text(0, -2.25, note, fontsize=8.5, color="#666666", ha="center")

    axs[0].annotate("", xy=(1.0, 1.3), xytext=(0.55, 1.05),
                    arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=2))
    plt.subplots_adjust(wspace=0.18)
    return fig


def fig_det_multilinearity(figsize):
    """行列式对某一行的可加性：一块面积拆成两块"""
    fig, ax = _new_axes(figsize)
    a = np.array([2.4, 0.5])
    b1 = np.array([0.5, 1.6])
    b2 = np.array([0.9, 0.9])
    b = b1 + b2
    O = np.zeros(2)

    ax.add_patch(Polygon([O, a, a + b1, b1], closed=True,
                         fc=C_FILL, ec=C_MAIN, lw=1.7, alpha=0.92))
    ax.add_patch(Polygon([b1, a + b1, a + b, b], closed=True,
                         fc="#F6DFDB", ec=C_ACCENT, lw=1.7, alpha=0.92))

    ax.annotate("", xy=a, xytext=O, arrowprops=dict(arrowstyle="-|>", color="#B8860B", lw=2))
    ax.annotate("", xy=b1, xytext=O, arrowprops=dict(arrowstyle="-|>", color=C_MAIN, lw=2))
    ax.annotate("", xy=b, xytext=O, arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=1.4, ls="--"))
    ax.annotate("", xy=b, xytext=b1, arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=1.9))
    ax.text(a[0] + 0.06, a[1] - 0.44, r"$\mathbf{a}$", color="#B8860B", fontsize=11)
    ax.text(b1[0] - 0.46, b1[1] + 0.02, r"$\mathbf{b}_1$", color=C_MAIN, fontsize=11)
    ax.text(0.5 * (b1[0] + b[0]) + 0.08, 0.5 * (b1[1] + b[1]) - 0.05, r"$\mathbf{b}_2$",
            color=C_ACCENT, fontsize=11)

    d1 = np.linalg.det(np.array([a, b1]))
    d2 = np.linalg.det(np.array([a, b2]))
    dt = np.linalg.det(np.array([a, b]))
    ax.text(1.75, -1.0,
            f"$\\mathrm{{det}}(a,b_1)+\\mathrm{{det}}(a,b_2)={d1:.2f}+{d2:.2f}={dt:.2f}$\n"
            f"$=\\mathrm{{det}}(a,b_1+b_2)$" + "：面积可以按行拆开相加",
            color="#333333", fontsize=9.5, ha="center",
            bbox=dict(boxstyle="round,pad=0.3", fc="#F7F7F7", ec="#CCCCCC"))

    ax.set_xlim(-0.45, 4.05)
    ax.set_ylim(-1.6, 3.45)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("某一行可拆 ⇒ 行列式可拆：两块面积相加", fontsize=11.5, color="#333333")
    return fig


def fig_det_orientation(figsize):
    """行列式的符号 = 定向：镜像一次，符号翻转"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    cases = [
        ((2.0, 0.4), (0.6, 1.6), "det > 0：a → b 逆时针，定向不变", C_MAIN, C_FILL, 0.32),
        ((2.0, -0.4), (0.6, -1.6), "det < 0：a → b 顺时针，定向翻转", C_ACCENT, "#F6DFDB", -0.32),
    ]
    for ax, (av, bv, title, col, fc, rad) in zip(axs, cases):
        a = np.array(av, dtype=float)
        b = np.array(bv, dtype=float)
        O = np.zeros(2)
        ax.add_patch(Polygon([O, a, a + b, b], closed=True, fc=fc, ec=col, lw=1.8, alpha=0.9))
        ax.annotate("", xy=a, xytext=O, arrowprops=dict(arrowstyle="-|>", color="#B8860B", lw=2))
        ax.annotate("", xy=b, xytext=O, arrowprops=dict(arrowstyle="-|>", color=col, lw=2))
        ax.text(a[0] + 0.05, a[1] + (0.12 if a[1] > 0 else -0.4), r"$\mathbf{a}$",
                color="#B8860B", fontsize=11)
        ax.text(b[0] + (0.08 if b[1] > 0 else -0.55), b[1] + (0.06 if b[1] > 0 else -0.12),
                r"$\mathbf{b}$", color=col, fontsize=11)
        ax.add_patch(FancyArrowPatch(0.85 * a + 0.15 * b, 0.85 * b + 0.15 * a,
                                     connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>",
                                     color="#777777", lw=1.3, mutation_scale=12))
        det = np.linalg.det(np.array([a, b]))
        ax.text(1.4, -2.3, f"det = {det:.2f}，|det| = 面积 {abs(det):.2f}",
                fontsize=8.8, color="#333333", ha="center",
                bbox=dict(boxstyle="round,pad=0.28", fc="#F7F7F7", ec="#CCCCCC"))
        ax.set_xlim(-0.4, 3.2)
        ax.set_ylim(-2.85, 2.5)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_title(title, fontsize=10, color="#333333")
        ax.plot(0, 0, "o", color="#333333", ms=3.5)
    plt.subplots_adjust(wspace=0.12)
    return fig


def fig_cofactor_sign(figsize):
    """代数余子式的符号棋盘 + 伴随矩阵要转置"""
    fig, ax = _new_axes(figsize)
    ax.set_xlim(0, 8.6)
    ax.set_ylim(0.2, 4.6)
    ax.axis("off")
    s = 0.9
    x0, y0 = 0.55, 3.05

    for i in range(3):
        for j in range(3):
            sign = 1 if (i + j) % 2 == 0 else -1
            col = C_MAIN if sign > 0 else C_ACCENT
            ax.add_patch(Rectangle((x0 + j * s, y0 - i * s), s, s,
                                   fc="#F7F9FC" if sign > 0 else "#FBF3F2", ec="#999999", lw=1))
            ax.text(x0 + j * s + s / 2, y0 - i * s + s / 2,
                    f"${'+' if sign > 0 else '-'}a_{{{i + 1}{j + 1}}}$",
                    ha="center", va="center", fontsize=11.5, color=col)

    ax.text(x0 + 1.5 * s, y0 + s + 0.18, "3×3 行列式里每一项的符号",
            fontsize=9.5, color="#333333", ha="center")
    ax.text(x0 + 1.5 * s, y0 - 2 * s - 0.28, r"符号 $(-1)^{i+j}$ 沿棋盘交替",
            fontsize=9.5, color="#666666", ha="center")

    tx = 4.15
    ax.text(tx, 3.85, r"$A_{ij}=(-1)^{i+j}M_{ij}$", fontsize=11.5, color="#333333")
    ax.text(tx, 3.45, "余子式先划行划列，\n再乘上这一格的符号。",
            fontsize=9.5, color="#666666", va="top")
    ax.text(tx, 2.55, r"$A^{*}$ 的第 $(i,j)$ 元是 $A_{ji}$", fontsize=11, color=C_ACCENT)
    ax.text(tx, 2.15, "先算代数余子式填在原位置，\n再整体转置 —— 最容易漏的一步。",
            fontsize=9.5, color="#666666", va="top")
    return fig


def fig_elementary_left_right(figsize):
    """初等矩阵：左乘只动行，右乘只动列"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    items = [("row", "左乘 E：只改变第 2 行", "换行 / 倍行 / 行加行"),
             ("col", "右乘 E：只改变第 3 列", "换列 / 倍列 / 列加列")]
    for ax, (mode, title, note) in zip(axs, items):
        ax.set_xlim(-1.95, 3.3)
        ax.set_ylim(-0.55, 4.05)
        ax.axis("off")
        for i in range(3):
            for j in range(3):
                hi = (i == 1) if mode == "row" else (j == 2)
                ax.add_patch(Rectangle((j, 2 - i), 1, 1,
                                       fc="#F6DFDB" if hi else "#F7F9FC",
                                       ec="#999999", lw=1))
                ax.text(j + 0.5, 2 - i + 0.5, f"$a_{{{i + 1}{j + 1}}}$",
                        ha="center", va="center", fontsize=9.5)
        if mode == "row":
            ax.annotate("", xy=(-0.12, 1.5), xytext=(-1.75, 1.5),
                        arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=1.8))
            ax.text(-1.9, 1.72, "$E$", fontsize=13, color=C_ACCENT)
        else:
            ax.annotate("", xy=(2.5, 3.12), xytext=(2.5, 3.95),
                        arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=1.8))
            ax.text(2.62, 3.85, "$E$", fontsize=13, color=C_ACCENT)
        ax.set_title(title, fontsize=10, color="#333333")
        ax.text(1.5, -0.42, note, fontsize=9, color="#666666", ha="center")
    plt.subplots_adjust(wspace=0.1)
    return fig


def fig_vector_span(figsize):
    """线性组合能铺到哪：不共线铺满平面，共线只剩一条直线"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    a = np.array([1.45, 0.55])
    b = np.array([0.55, 1.35])
    cases = [(b, "不共线：铺满整个平面", "张成维数 2，两向量线性无关", (0.08, 0.06)),
             (1.55 * a, "共线：只剩一条直线", "张成维数 1，两向量线性相关", (0.12, -0.46))]
    for ax, (bv, title, note, off) in zip(axs, cases):
        pts = []
        for p in np.arange(-6, 6.5, 0.5):
            for q in np.arange(-6, 6.5, 0.5):
                pt = p * a + q * bv
                if np.abs(pt).max() < 3.05:
                    pts.append(pt)
        if pts:
            pts = np.array(pts)
            ax.plot(pts[:, 0], pts[:, 1], "o", ms=1.8, color="#C9D6E4", zorder=1)
        if abs(np.linalg.det(np.array([a, bv]))) > 1e-6:
            for p in range(-5, 6):
                c = p * a
                ax.plot([c[0] - 6 * bv[0], c[0] + 6 * bv[0]],
                        [c[1] - 6 * bv[1], c[1] + 6 * bv[1]], color="#E7EEF6", lw=0.7, zorder=0)
            for q in range(-5, 6):
                c = q * bv
                ax.plot([c[0] - 6 * a[0], c[0] + 6 * a[0]],
                        [c[1] - 6 * a[1], c[1] + 6 * a[1]], color="#E7EEF6", lw=0.7, zorder=0)
        ax.annotate("", xy=a, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="#B8860B", lw=2))
        ax.annotate("", xy=bv, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=C_ACCENT, lw=2))
        ax.text(a[0] + 0.05, a[1] - 0.44, r"$\alpha$", color="#B8860B", fontsize=11)
        ax.text(bv[0] + off[0], bv[1] + off[1], r"$\beta$", color=C_ACCENT, fontsize=11)
        ax.plot(0, 0, "o", color="#333333", ms=3.5, zorder=3)
        ax.set_xlim(-3.2, 3.2)
        ax.set_ylim(-3.1, 3.1)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_title(title, fontsize=10.5, color="#333333")
        ax.text(0, -3.55, note, fontsize=8.5, color="#666666", ha="center")
    plt.subplots_adjust(wspace=0.1)
    return fig


def fig_maximal_independent(figsize):
    """极大无关组：平面里三个向量，任意两个就够"""
    fig, ax = _new_axes(figsize)
    a1 = np.array([1.95, 0.35])
    a2 = np.array([0.55, 1.55])
    c1, c2 = 0.78, 0.52
    a3 = c1 * a1 + c2 * a2

    ax.add_patch(Polygon([np.zeros(2), c1 * a1, a3, c2 * a2], closed=True,
                         fill=False, ec="#BBBBBB", lw=1.1, ls="--"))
    for v, col, lbl, off in [(a1, "#B8860B", r"$\alpha_1$", (0.06, -0.4)),
                             (a2, C_MAIN, r"$\alpha_2$", (-0.52, 0.06)),
                             (a3, C_ACCENT, r"$\alpha_3$", (0.08, 0.1))]:
        ax.annotate("", xy=v, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=col, lw=2))
        ax.text(v[0] + off[0], v[1] + off[1], lbl, color=col, fontsize=11)

    ax.text(1.05, -0.55, r"$\alpha_3=0.78\,\alpha_1+0.52\,\alpha_2$", fontsize=10, color="#555555")
    ax.text(0.05, -1.35,
            "三个向量共面 ⇒ r = 2 ⇒ 有一个是多余的\n任取不共线的两个，都是一个极大无关组",
            fontsize=9.5, color="#333333",
            bbox=dict(boxstyle="round,pad=0.35", fc="#F7F7F7", ec="#CCCCCC"))
    ax.plot(0, 0, "o", color="#333333", ms=3.5)
    ax.set_xlim(-0.35, 2.55)
    ax.set_ylim(-1.75, 1.95)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("极大无关组：够用、且不多余", fontsize=10.5, color="#333333")
    return fig


def fig_orthogonal_transform(figsize):
    """正交变换：旋转前后长度、夹角、面积都不变"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    th = np.deg2rad(35)
    Q = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    sq = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    items = [(np.eye(2), False, "旋转前：单位正方形", r"$q_1\perp q_2$，长度都是 1，夹角 $90^\circ$"),
             (Q, True, f"逆时针转 {int(round(np.rad2deg(th)))}°：还是正方形",
              "长度、夹角、面积都不变（|det Q| = 1）")]
    for ax, (M, ghost, title, note) in zip(axs, items):
        ax.add_patch(Polygon(sq @ M.T, closed=True, fc=C_FILL, ec=C_MAIN, lw=1.9, alpha=0.85))
        if ghost:
            ax.add_patch(Polygon(sq, closed=True, fill=False, ec="#CCCCCC", lw=1.2, ls="--"))
        for v, col, lbl in [(M @ np.array([1.0, 0.0]), C_ACCENT, r"$q_1$"),
                            (M @ np.array([0.0, 1.0]), "#B8860B", r"$q_2$")]:
            ax.annotate("", xy=v, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=col, lw=2))
            ax.text(v[0] + 0.05, v[1] + 0.06, lbl, color=col, fontsize=11)
        ax.plot(0, 0, "o", color="#333333", ms=4)
        ax.set_xlim(-0.8, 1.32)
        ax.set_ylim(-0.55, 1.58)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_title(title, fontsize=10.5, color="#333333")
        ax.text(-0.78, -0.44, note, fontsize=8.5, color="#666666")

    t = np.linspace(0, th, 40)
    axs[1].plot(0.48 * np.cos(t), 0.48 * np.sin(t), color="#555555", lw=1.0)
    axs[1].text(0.55, 0.2, r"$\theta$", fontsize=11, color="#555555")
    plt.subplots_adjust(wspace=0.1)
    return fig


def fig_diagonalization_basis(figsize):
    """对角化 = 换一组基：新基下变换只剩沿两个方向伸缩"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    A = np.array([[1.4, 0.4], [0.4, 1.2]])
    vals, vecs = np.linalg.eigh(A)

    Mb = np.column_stack([vals[0] * vecs[:, 0], vals[1] * vecs[:, 1]])
    pre_left = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    pre_right = np.array([[0.0, 0.0], vecs[:, 0], vecs[:, 0] + vecs[:, 1], vecs[:, 1]])

    for ax, M, presq in ((axs[0], A, pre_left), (axs[1], Mb, pre_right)):
        for gx in range(-1, 2):
            for gy in range(-1, 2):
                pts = np.array([[gx, gy], [gx + 1, gy], [gx + 1, gy + 1], [gx, gy + 1]])
                hi = (gx == 0 and gy == 0)
                ax.add_patch(Polygon(pts @ M.T, closed=True,
                                     fc="#F6DFDB" if hi else "none",
                                     ec=C_MAIN if hi else "#DCE6F1",
                                     lw=1.3 if hi else 0.7))
        ax.add_patch(Polygon(presq, closed=True, fill=False, ec="#888888", lw=1.1, ls="--"))

    u = Mb[:, 0] / np.linalg.norm(Mb[:, 0])
    w = Mb[:, 1] / np.linalg.norm(Mb[:, 1])
    d = 0.13
    axs[1].plot([d * u[0], d * u[0] + d * w[0], d * w[0]],
                [d * u[1], d * u[1] + d * w[1], d * w[1]],
                color="#666666", lw=1.0)

    for i, (lam, v) in enumerate(zip(vals, vecs)):
        col = [C_ACCENT, "#3B7D3B"][i]
        axs[1].annotate("", xy=lam * v, xytext=(0, 0),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=2))
        tip = lam * v
        axs[1].text(*(1.14 * tip), rf"$\lambda_{i + 1}v_{i + 1}$", fontsize=9, color=col,
                    ha="left" if v[0] > 0 else "right", va="bottom" if v[1] > 0 else "top")

    for ax, title, note in [(axs[0], "标准基下的正方形 → 斜的平行四边形", "虚线：变换前；实心：变换后"),
                            (axs[1], "特征基下的正方形 → 仍正交的长方形",
                             r"两个方向各自伸缩 $\lambda_1$、$\lambda_2$，直角没变")]:
        ax.plot(0, 0, "o", color="#333333", ms=3.5)
        ax.set_xlim(-2.75, 2.75)
        ax.set_ylim(-2.75, 2.75)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_title(title, fontsize=9.5, color="#333333")
        ax.text(0, -2.5, note, fontsize=8.5, color="#666666", ha="center")
    plt.subplots_adjust(wspace=0.1)
    return fig


def fig_quadratic_minors(figsize):
    """顺序主子式：从左上角逐级扩大"""
    fig, ax = _new_axes(figsize)
    ax.set_xlim(0, 8.4)
    ax.set_ylim(0, 4.5)
    ax.axis("off")
    s = 0.9
    x0, y0 = 0.5, 3.0

    for i in range(3):
        for j in range(3):
            ax.add_patch(Rectangle((x0 + j * s, y0 - i * s), s, s, fc="#F7F9FC", ec="#999999", lw=1))
            ax.text(x0 + j * s + s / 2, y0 - i * s + s / 2, f"$a_{{{i + 1}{j + 1}}}$",
                    ha="center", va="center", fontsize=9.5)

    ax.add_patch(Rectangle((x0 + 0.05, y0 + 0.05), s - 0.1, s - 0.1, fill=False, ec=C_ACCENT, lw=2))
    ax.add_patch(Rectangle((x0, y0 - s), 2 * s, 2 * s, fill=False, ec="#E08A3C", lw=2, ls="--"))
    ax.add_patch(Rectangle((x0, y0 - 2 * s), 3 * s, 3 * s, fill=False, ec=C_MAIN, lw=2))

    ax.text(x0 + 3 * s + 0.35, y0 + 0.42, r"$\Delta_1=a_{11}>0$", fontsize=10.5, color=C_ACCENT)
    ax.text(x0 + 3 * s + 0.35, y0 - 0.52, r"$\Delta_2>0$", fontsize=10.5, color="#E08A3C")
    ax.text(x0 + 3 * s + 0.35, y0 - 1.42, r"$\Delta_3=|A|>0$", fontsize=10.5, color=C_MAIN)
    ax.text(x0, 0.55,
            "三个顺序主子式全大于 0 ⇔ A 正定\n只取左上角，不是任取子式；n 阶要验 n 个",
            fontsize=9, color="#555555", va="top")
    return fig


def fig_linealgebra_map(figsize):
    """线代五章主线：前面是后面的工具"""
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 5.6)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.axis("off")

    boxes = [("行列式", "面积 / 体积 · 展开\n七条性质", C_MAIN),
             ("矩阵", "运算 · 逆 · 伴随\n初等变换 · 秩", C_MAIN),
             ("方程组", "秩定解的结构\n基础解系", C_ACCENT),
             ("特征值", r"$Av=\lambda v$" + "\n相似对角化", C_ACCENT),
             ("二次型", "标准形 · 规范形\n正定判据", "#3B7D3B")]
    w, h = 2.1, 1.45
    for k, (title, body, col) in enumerate(boxes):
        x = 0.25 + k * 2.35
        ax.add_patch(FancyBboxPatch((x, 2.55), w, h,
                                    boxstyle="round,pad=0.05,rounding_size=0.12",
                                    fc="#F7F9FC", ec=col, lw=1.6))
        ax.text(x + w / 2, 3.65, title, ha="center", fontsize=11.5, color=col)
        ax.text(x + w / 2, 3.02, body, ha="center", va="center", fontsize=8.5, color="#444444")
        if k < 4:
            ax.annotate("", xy=(x + 2.32, 3.27), xytext=(x + w + 0.04, 3.27),
                        arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1.4))

    ax.text(6.0, 4.85, "线代五章：一路向前，前面是后面的工具", ha="center", fontsize=12.5, color="#333333")
    ax.text(0.25, 1.95,
            "工具链：行列式（算数 + 判据）→ 矩阵（对象 + 运算）→ 秩（贯穿全篇）→ 特征值（结构）→ 二次型（标准化）",
            fontsize=9, color="#555555")
    ax.add_patch(FancyBboxPatch((0.25, 0.75), 11.5, 0.72,
                                boxstyle="round,pad=0.05,rounding_size=0.1",
                                fc="#FBF3F2", ec="#E0C0BC", lw=1))
    ax.text(0.55, 1.11, "数二不考：向量空间、基与维数、坐标与过渡矩阵（施密特正交化要考）",
            fontsize=9, color=C_ACCENT, va="center")
    return fig


def fig_invertible_collapse(figsize):
    """不可逆 = 维度塌掉：不同输入压成同一个输出，信息丢失"""
    fig, axs = plt.subplots(1, 2, figsize=figsize)
    xlim, ylim = (-0.8, 4.4), (-1.4, 5.6)
    for ax in axs:
        ax.set_xlim(*xlim)
        ax.set_ylim(*ylim)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.axhline(0, color="#CCCCCC", lw=1.0, zorder=1)
        ax.axvline(0, color="#CCCCCC", lw=1.0, zorder=1)

    ax = axs[0]
    ax.plot([2.0, 2.0], [0.0, 5.0], color="#BBBBBB", lw=1.0, ls=":", zorder=1)
    ax.annotate("", xy=(2.0, 0.15), xytext=(2.0, 4.9),
                arrowprops=dict(arrowstyle="-|>", color="#999999", lw=1.3, ls="--"))
    for y, col, lbl in ((3.0, C_ACCENT, r"$(2,3)$"), (5.0, "#B8860B", r"$(2,5)$")):
        ax.plot(2.0, y, "o", color=col, ms=8, zorder=3)
        ax.text(2.2, y - 0.12, lbl, color=col, fontsize=11)
    ax.plot(2.0, 0.0, "o", color="#666666", ms=5, zorder=3)
    ax.set_title("变换前：两个不同的输入", fontsize=10.5, color="#333333")
    ax.text(xlim[0] + 0.05, ylim[0] + 0.2, "纵坐标不同、横坐标相同", fontsize=8.5, color="#666666")

    ax = axs[1]
    ax.axhline(0, color=C_MAIN, lw=2.6, zorder=2)
    ax.plot(2.0, 0.0, "o", color=C_ACCENT, ms=9, zorder=3)
    ax.text(2.2, 0.45, r"都落到 $(2,0)$", fontsize=10.5, color=C_ACCENT)
    ax.set_title("变换后：只剩一个输出", fontsize=10.5, color="#333333")
    ax.text(xlim[0] + 0.05, ylim[0] + 0.2, r"二维塌成一维：面积 $|A|=0$，逆不回去",
            fontsize=8.5, color="#666666")

    plt.subplots_adjust(wspace=0.05)
    return fig


# ============ 图注册表 ============
FIGURES = {
    "limit-epsilon-delta": fig_limit_epsilon_delta,
    "limit-one-sided": fig_limit_one_sided,
    "derivative-secant": fig_derivative_secant,
    "derivative-rate": fig_derivative_rate,
    "mvt-lagrange": fig_mvt_lagrange,
    "monotone-extremum": fig_monotone_extremum,
    "riemann-sum": fig_riemann_sum,
    "definite-area": fig_definite_area,
    "antiderivative-family": fig_antiderivative_family,
    "improper-integral": fig_improper_integral,
    "multivar-partial": fig_multivar_partial,
    "multivar-extremum": fig_multivar_extremum,
    "double-integral-region": fig_double_integral_region,
    "double-integral-polar": fig_double_integral_polar,
    "ode-direction-field": fig_ode_direction_field,
    "ode-second-order": fig_ode_second_order,
    "det-area": fig_det_area,
    "det-expand": fig_det_expand,
    "matrix-transform": fig_matrix_transform,
    "row-reduce": fig_row_reduce,
    "rank-nullity": fig_rank_nullity,
    "solution-structure": fig_solution_structure,
    "eigen-direction": fig_eigen_direction,
    "eigen-spectrum": fig_eigen_spectrum,
    "eigen-lambda-cases": fig_eigen_lambda_cases,
    "eigen-rotation-domain": fig_eigen_rotation_domain,
    "quadratic-contour": fig_quadratic_contour,
    "implicit-function": fig_implicit_function,
    "trig-rational": fig_trig_rational,
    "function-graph": fig_function_graph,
    "ode-geometry": fig_ode_geometry,
    "ode-rate": fig_ode_rate,
    "gaoshu-map": fig_gaoshu_map,
    "quadratic-standard": fig_quadratic_standard,
    "det-multilinearity": fig_det_multilinearity,
    "det-orientation": fig_det_orientation,
    "cofactor-sign": fig_cofactor_sign,
    "elementary-left-right": fig_elementary_left_right,
    "vector-span": fig_vector_span,
    "maximal-independent": fig_maximal_independent,
    "orthogonal-transform": fig_orthogonal_transform,
    "diagonalization-basis": fig_diagonalization_basis,
    "quadratic-minors": fig_quadratic_minors,
    "linealgebra-map": fig_linealgebra_map,
    "invertible-collapse": fig_invertible_collapse,
}

DEFAULT_CONFIG = """# 数学二笔记配图生成配置
# 每行格式：图名 | 输出子目录 | 宽(in) | 高(in) | dpi | 生成开关(on/off)
# 图名为空或注释行以 # 开头会被忽略

[dpi_default]
dpi = 180

[figures]
limit-epsilon-delta | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.2 | 180 | on
limit-one-sided | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.2 | 180 | on
derivative-secant | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.2 | 180 | on
derivative-rate | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.2 | 180 | on
mvt-lagrange | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.2 | 180 | on
monotone-extremum | 01-高等数学/01-一元函数微积分/images | 7.0 | 5.2 | 180 | on
riemann-sum | 01-高等数学/01-一元函数微积分/images | 8.0 | 3.6 | 180 | on
definite-area | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.0 | 180 | on
antiderivative-family | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.2 | 180 | on
improper-integral | 01-高等数学/01-一元函数微积分/images | 8.0 | 3.8 | 180 | on
multivar-partial | 01-高等数学/02-多元函数微分学/images | 6.4 | 4.6 | 180 | on
multivar-extremum | 01-高等数学/02-多元函数微分学/images | 8.0 | 4.0 | 180 | on
implicit-function | 01-高等数学/02-多元函数微分学/images | 9.4 | 4.4 | 180 | on
trig-rational | 01-高等数学/01-一元函数微积分/专题/images | 9.6 | 4.2 | 180 | on
function-graph | 01-高等数学/01-一元函数微积分/专题/images | 9.6 | 4.6 | 180 | on
ode-geometry | 01-高等数学/01-一元函数微积分/专题/images | 9.4 | 4.6 | 180 | on
ode-rate | 01-高等数学/01-一元函数微积分/专题/images | 7.4 | 4.4 | 180 | on
double-integral-region | 01-高等数学/03-重积分/images | 7.0 | 4.4 | 180 | on
double-integral-polar | 01-高等数学/03-重积分/images | 6.4 | 4.6 | 180 | on
ode-direction-field | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.4 | 180 | on
ode-second-order | 01-高等数学/01-一元函数微积分/images | 7.0 | 4.0 | 180 | on
gaoshu-map | 01-高等数学/00-总览与导航/images | 8.4 | 6.4 | 180 | on

det-area | 02-线性代数/images | 6.6 | 4.4 | 180 | on
det-expand | 02-线性代数/images | 8.0 | 4.4 | 180 | on
matrix-transform | 02-线性代数/images | 8.0 | 4.0 | 180 | on
row-reduce | 02-线性代数/images | 8.0 | 3.8 | 180 | on
rank-nullity | 02-线性代数/images | 6.6 | 4.4 | 180 | on
solution-structure | 02-线性代数/images | 6.6 | 4.2 | 180 | on
eigen-direction | 02-线性代数/images | 6.4 | 4.2 | 180 | on
eigen-spectrum | 02-线性代数/images | 8.0 | 3.6 | 180 | on
quadratic-contour | 02-线性代数/images | 9.0 | 3.4 | 180 | on
quadratic-standard | 02-线性代数/images | 8.0 | 3.8 | 180 | on

det-multilinearity | 02-线性代数/images | 7.4 | 4.6 | 180 | on
det-orientation | 02-线性代数/images | 8.0 | 3.6 | 180 | on
cofactor-sign | 02-线性代数/images | 6.8 | 3.8 | 180 | on
elementary-left-right | 02-线性代数/images | 8.2 | 4.2 | 180 | on
vector-span | 02-线性代数/images | 7.6 | 4.2 | 180 | on
maximal-independent | 02-线性代数/images | 6.4 | 4.4 | 180 | on
orthogonal-transform | 02-线性代数/images | 8.2 | 4.2 | 180 | on
diagonalization-basis | 02-线性代数/images | 8.2 | 4.2 | 180 | on
quadratic-minors | 02-线性代数/images | 6.6 | 3.6 | 180 | on
linealgebra-map | 02-线性代数/images | 9.2 | 4.4 | 180 | on
"""


def ensure_config():
    """配置文件不存在时生成默认模板并退出"""
    if os.path.exists(CONFIG_PATH):
        return True
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        f.write(DEFAULT_CONFIG)
    print("INFO: config file not found, default template created.")
    print(f"INFO: please review {CONFIG_PATH} then run again.")
    return False


def load_config(path):
    """解析配置：返回 (默认 dpi, 图任务列表)"""
    default_dpi = 180
    tasks = []
    section = ""

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1].lower()
                continue

            if section == "dpi_default":
                key, _, val = line.partition("=")
                if key.strip().lower() == "dpi":
                    default_dpi = int(val.strip())
                continue

            if section == "figures":
                parts = [p.strip() for p in line.split("|")]
                if len(parts) < 6:
                    print(f"WARN: invalid line skipped: {line}")
                    continue
                name, outdir, w, h, dpi, switch = parts[:6]
                if switch.lower() not in ("on", "true", "1", "yes"):
                    print(f"INFO: figure disabled: {name}")
                    continue
                tasks.append({
                    "name": name,
                    "outdir": outdir,
                    "figsize": (float(w), float(h)),
                    "dpi": int(dpi) if dpi else default_dpi,
                })

    return default_dpi, tasks


def main():
    if not ensure_config():
        sys.exit(0)

    default_dpi, tasks = load_config(CONFIG_PATH)
    print(f"REPO_ROOT: {REPO_ROOT}")
    print(f"DPI default: {default_dpi}, figure tasks: {len(tasks)}")

    ok, fail = 0, 0
    for task in tasks:
        fn = FIGURES.get(task["name"])
        if fn is None:
            print(f"ERROR: unknown figure name: {task['name']}")
            fail += 1
            continue

        out_dir = os.path.join(REPO_ROOT, task["outdir"].replace("/", os.sep))
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f"{task['name']}.png")

        try:
            fig = fn(task["figsize"])
            fig.savefig(out_path, dpi=task["dpi"], bbox_inches="tight", facecolor="white")
            plt.close(fig)
            print(f"OK: {task['name']} -> {os.path.relpath(out_path, REPO_ROOT)}")
            ok += 1
        except Exception as e:
            print(f"ERROR: {task['name']} failed: {e}")
            plt.close("all")
            fail += 1

    print(f"DONE: {ok} generated, {fail} failed.")
    sys.exit(0 if fail == 0 else 1)


if __name__ == "__main__":
    main()
