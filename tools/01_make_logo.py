"""The African Factbook brand kit, drawn in code (vector shapes, no AI image generation):
AF monogram with the real Africa coastline (Natural Earth, public domain) cut out, serif wordmark,
profile pictures, covers for Facebook / YouTube / X, favicon. Outputs to ../assets/brand/.
Run: ..\\history_econ_channel\\.venv\\Scripts\\python.exe tools/01_make_logo.py
"""
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "brand"
OUT.mkdir(parents=True, exist_ok=True)
CH = Path(__file__).resolve().parents[2] / "history_econ_channel"
FONT = FontProperties(fname=r"C:\Windows\Fonts\BOOKOSB.TTF")
BODY = FontProperties(fname=r"C:\Windows\Fonts\segoeui.ttf")

RUST, BROWN, CREAM, NAVY, LINE = "#B83E10", "#4A1C0E", "#FAF2E7", "#0B1622", "#E3D3BF"

# ---------------- monogram geometry (y up; box 0..655 x 0..415) ----------------
H = 415.0
A = Polygon([(0, 0), (232, H), (330, H), (330, 0)])
A_counter = Polygon([(118, 0), (205, 150), (262, 150), (262, 0)])
stem = box(330, 0, 425, H)
top_arm = Polygon([(330, H), (655, H), (622, H - 82), (330, H - 82)])
mid_arm = Polygon([(425, 165), (598, 165), (565, 247), (425, 247)])
gap = Polygon([(312, H + 1), (329, H + 1), (350, H - 160), (334, H - 160)])
MONO = unary_union([A, stem, top_arm, mid_arm]).difference(A_counter)

afr_all = gpd.read_file(CH / "data" / "derived" / "africa_countries.gpkg")      # Natural Earth, Africa equal-area
afr = unary_union(afr_all.buffer(2000).geometry).buffer(-2000)
afr = max(afr.geoms, key=lambda g: g.area) if hasattr(afr, "geoms") else afr   # mainland
mad = afr_all[afr_all.ISO_A3 == "MDG"].geometry.iloc[0]
afr = unary_union([Polygon(afr.exterior), mad]).simplify(9000)
minx, miny, maxx, maxy = afr.bounds
s = 150 / (maxy - miny)
afr = affinity.scale(afr, xfact=s, yfact=s, origin=(minx, miny))
w_af = (maxx - minx) * s
afr = affinity.translate(afr, xoff=-minx + 302 - w_af / 2, yoff=-miny + 172)
MONO = MONO.difference(afr.buffer(0))


def poly_path(g):
    verts, codes = [], []
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        p = orient(p, 1.0)
        for ring in [p.exterior, *p.interiors]:
            xy = np.asarray(ring.coords)
            verts += list(map(tuple, xy))
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(xy) - 2) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


MONO_PATH = poly_path(MONO)


def add_mono(ax, x, y, height, color):
    """monogram with its bottom-left at (x, y), scaled to `height` px."""
    k = height / H
    ax.add_patch(PathPatch(MONO_PATH.transformed(Affine2D().scale(k).translate(x, y)), fc=color, ec="none"))
    return 655 * k


def add_text(ax, s, size, x, y, color, font=FONT, ha="center"):
    tp = TextPath((0, 0), s, size=size, prop=font)
    ext = tp.get_extents()
    dx = {"center": -ext.width / 2 - ext.x0, "left": -ext.x0, "right": -ext.width - ext.x0}[ha]
    ax.add_patch(PathPatch(tp.transformed(Affine2D().translate(x + dx, y)), fc=color, ec="none"))
    return ext.width


def canvas(W, H_, bg):
    fig = plt.figure(figsize=(W / 100, H_ / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(0, H_); ax.axis("off")
    fig.patch.set_facecolor(bg if bg else "none")
    return fig, ax


def save(fig, name, transparent=False):
    fig.savefig(OUT / f"{name}.png", dpi=100, transparent=transparent)
    if name.startswith(("logo", "mark", "favicon")):
        fig.savefig(OUT / f"{name}.svg", transparent=transparent)
    plt.close(fig)


def lockup(ax, cx, top, mono_h, word_col, mono_col=RUST):
    w = 655 * mono_h / H
    add_mono(ax, cx - w / 2, top - mono_h, mono_h, mono_col)
    s1, s2 = mono_h * 0.20, mono_h * 0.33
    add_text(ax, "THE AFRICAN", s1, cx, top - mono_h - mono_h * 0.30, word_col)
    add_text(ax, "FACTBOOK", s2, cx, top - mono_h - mono_h * 0.66, word_col)


# ---------------- logos and profile pictures ----------------
for bg, word, tag in [(CREAM, BROWN, "light"), (NAVY, CREAM, "dark")]:
    fig, ax = canvas(2048, 2048, bg)
    lockup(ax, 1024, 1500, 760, word)
    save(fig, f"logo_square_{tag}")
# profile picture: monogram only, centred and sized for the circular crop (stays inside the circle)
for bg, col, tag in [(CREAM, RUST, "cream"), (RUST, CREAM, "rust"), (NAVY, RUST, "navy")]:
    fig, ax = canvas(2048, 2048, bg)
    mh = 700
    add_mono(ax, 1024 - 655 * mh / H / 2, 1024 - mh / 2, mh, col)
    save(fig, f"profile_{tag}")
# site header marks (transparent) and favicon
for col, tag in [(RUST, "rust"), (CREAM, "cream")]:
    fig, ax = canvas(700, 460, None)
    add_mono(ax, 22, 22, 415, col)
    save(fig, f"mark_{tag}", transparent=True)
fig, ax = canvas(512, 512, RUST)
add_mono(ax, 256 - 655 * 260 / H / 2, 256 - 130, 260, CREAM)
save(fig, "favicon")

# ---------------- covers: faint real map of Africa + lockup + tagline ----------------
afr_c = gpd.read_file(CH / "data" / "derived" / "africa_countries.gpkg")
lakes = gpd.read_file(CH / "data" / "derived" / "africa_lakes.gpkg")
lakes = lakes[lakes.area > 2e9]


def draw_africa(ax, cx, cy, height, line=LINE, lake="#9CC8DF", hi=None):
    minx, miny, maxx, maxy = afr_c.total_bounds
    k = height / (maxy - miny)
    T = lambda x, y: (cx + (x - (minx + maxx) / 2) * k, cy + (y - (miny + maxy) / 2) * k)
    for g in afr_c.geometry:
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            xy = np.array([T(x, y) for x, y in p.exterior.coords])
            ax.plot(xy[:, 0], xy[:, 1], color=line, lw=1.4, solid_joinstyle="round")
    for g in lakes.geometry:
        for p in (g.geoms if hasattr(g, "geoms") else [g]):
            xy = np.array([T(x, y) for x, y in p.exterior.coords])
            ax.fill(xy[:, 0], xy[:, 1], color=lake, lw=0)
    if hi is not None:
        for p in (hi.geoms if hasattr(hi, "geoms") else [hi]):
            xy = np.array([T(x, y) for x, y in p.exterior.coords])
            ax.fill(xy[:, 0], xy[:, 1], color=RUST, alpha=0.9, lw=0)


malawi = afr_c[afr_c.ISO_A3 == "MWI"].geometry.iloc[0]
TAG = "History and economics of Africa, told with real data"
SUB = "Maps  ·  Data  ·  Sources on screen"


def cover(W, H_, name, safe_w, safe_h, map_h, map_dx, mono_h, left=None):
    fig, ax = canvas(W, H_, CREAM)
    # subtle grid of "data points"
    gx, gy = np.meshgrid(np.arange(30, W, 46), np.arange(30, H_, 46))
    ax.scatter(gx.ravel(), gy.ravel(), s=2.2, color="#EADCCB", lw=0)
    draw_africa(ax, W / 2 + map_dx, H_ / 2, map_h)
    # lockup + tagline on the left half of the safe area
    left = left if left is not None else W / 2 - safe_w / 2 + safe_w * 0.04
    y0 = H_ / 2 + mono_h * 0.28            # centres the whole block (monogram + 4 text lines) vertically
    w = add_mono(ax, left, y0 - mono_h * 0.05, mono_h, RUST)
    add_text(ax, "THE AFRICAN", mono_h * 0.27, left, y0 - mono_h * 0.42, BROWN, ha="left")
    add_text(ax, "FACTBOOK", mono_h * 0.43, left, y0 - mono_h * 0.92, BROWN, ha="left")
    add_text(ax, TAG, mono_h * 0.14, left, y0 - mono_h * 1.22, BROWN, font=BODY, ha="left")
    add_text(ax, SUB, mono_h * 0.11, left, y0 - mono_h * 1.45, RUST, font=BODY, ha="left")
    save(fig, name)


# Facebook page cover 1640x624 (keep text inside the centre ~1100 px: mobile crops the sides)
cover(1640, 624, "cover_facebook_1640x624", 1100, 500, 560, 330, 185, left=470)
# YouTube banner 2560x1440 (safe area for all devices: 1546x423 in the centre)
cover(2560, 1440, "banner_youtube_2560x1440", 1546, 423, 1250, 470, 150, left=560)
# X header 1500x500 (profile picture overlaps the bottom-left: content kept right of centre)
cover(1500, 500, "header_x_1500x500", 1000, 430, 460, 400, 140, left=430)
print("written:", sorted(p.name for p in OUT.iterdir()))

# ---------------- website: social preview image and hero map ----------------
cover(1200, 630, "og_1200x630", 1100, 560, 560, 300, 170, left=80)
fig, ax = canvas(900, 900, CREAM)
gx, gy = np.meshgrid(np.arange(20, 900, 36), np.arange(20, 900, 36))
ax.scatter(gx.ravel(), gy.ravel(), s=2.5, color="#EADCCB", lw=0)
draw_africa(ax, 450, 450, 820, line="#CDB79C")
save(fig, "hero_africa")
print("website images written")
