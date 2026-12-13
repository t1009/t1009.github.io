"""白模型の事務所（massing-render の見本 examples/white_office/site.yaml）を、アイソメのドット絵にする。

    python scripts/make_pixel_art.py   # NumPy と OpenCV が要る（massing-render の環境で動かす）

- 寸法は site.yaml の値をそのまま書き写した（下の BUILDING など）。1 m = 4 画素の 2:1 のアイソメ
- 南東から見る。見える面は南（正面）と東。昼の絵と、窓が灯る夜の絵を public/pixel/ に書く
- 線を滑らかにしない（cv2.LINE_8）。表示するときは CSS の image-rendering: pixelated で拡大する
"""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "public" / "pixel"

A = 4  # 1 m の横の画素（2:1 なので縦は A/2）
H = 4  # 1 m の高さの画素
X0, X1, Y0, Y1 = -8, 46, -13, 40  # 絵に入れる範囲 [m]
PAD = 8

# site.yaml から（単位 m）
SITE = (0, 0, 36, 30)
ROAD = (X0, -13, X1, -3)
SIDEWALK = (X0, -3, X1, 0)
BUILDING = (4, 6, 32, 24, 0, 19.5)
PARAPET = 20.6
PENTHOUSE = (20, 14, 28, 21, 19.5, 23.0)
PH_PARAPET = 23.5
CANOPY = (12, 3.5, 20, 6, 3.2, 3.5)
# 南の面のガラス: (along の始め, 終わり, 下端, 上端, 枚数)。along は本体の南西の角から
SOUTH_GLASS = [(2, 26, 0, 3.4, 8)] + [(1, 27, z, z + 2.2, 13) for z in (4.7, 8.6, 12.5, 16.4)]
EAST_GLASS = [(3, 15, 4.7, 18.6, 4)]  # 東の面。along は南東の角から北へ
TREES = [(1.5, 3), (34.5, 3)]
PEOPLE = [(14, -1.5), (17, -1.8), (24, -1.2)]

DAY = {
    "bg": None,
    "road": (74, 74, 72),
    "road_line": (236, 236, 230),
    "walk": (201, 201, 196),
    "site": (216, 216, 212),
    "top": (246, 246, 243),
    "south": (228, 228, 223),
    "east": (186, 186, 180),
    "edge": (96, 96, 92),
    "glass_s": (128, 150, 160),
    "glass_e": (98, 118, 128),
    "glint": (196, 214, 222),
    "ghost_top": (232, 232, 229),
    "ghost_s": (222, 222, 218),
    "ghost_e": (205, 205, 200),
    "ghost_edge": (176, 176, 171),
    "leaf": (92, 140, 84),
    "leaf_dark": (64, 104, 60),
    "trunk": (110, 84, 60),
    "person": (60, 60, 58),
    "mark": (255, 230, 0),
    "mark_edge": (40, 40, 38),
}
NIGHT = {
    **DAY,
    "road": (30, 30, 30),
    "road_line": (90, 90, 86),
    "walk": (58, 58, 56),
    "site": (50, 50, 49),
    "top": (88, 88, 86),
    "south": (70, 70, 68),
    "east": (52, 52, 50),
    "edge": (24, 24, 23),
    "glass_s": (255, 214, 120),
    "glass_e": (226, 180, 92),
    "glint": (255, 240, 190),
    "ghost_top": (54, 54, 53),
    "ghost_s": (46, 46, 45),
    "ghost_e": (40, 40, 39),
    "ghost_edge": (34, 34, 33),
    "leaf": (40, 66, 44),
    "leaf_dark": (28, 48, 32),
    "trunk": (50, 40, 32),
    "person": (180, 180, 176),
}


def _p(x: float, y: float, z: float = 0.0) -> tuple[int, int]:
    """世界の座標 [m] → 絵の画素（南東から見る 2:1 のアイソメ）。"""
    sx = (x + y - (X0 + Y0)) * A
    sy = (x - y - (X0 - Y1)) * A / 2 - z * H
    return round(sx) + PAD, round(sy) + PAD + 24 * H


def _poly(img: np.ndarray, pts: list[tuple[float, float, float]], color: tuple[int, int, int]) -> None:
    cv2.fillPoly(img, [np.array([_p(*q) for q in pts], np.int32)], color, cv2.LINE_8)


def _edge(img: np.ndarray, pts: list[tuple[float, float, float]], color: tuple[int, int, int]) -> None:
    cv2.polylines(img, [np.array([_p(*q) for q in pts], np.int32)], True, color, 1, cv2.LINE_8)


def _flat(img: np.ndarray, rect: tuple[float, float, float, float], z: float, color: tuple[int, int, int]) -> None:
    x0, y0, x1, y1 = rect
    _poly(img, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], color)


def _box(img: np.ndarray, box: tuple[float, ...], c: dict, ghost: bool = False) -> None:
    """箱。見える面は上・南・東。"""
    x0, y0, x1, y1, z0, z1 = box
    k = "ghost_" if ghost else ""
    top = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    south = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
    east = [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]
    _poly(img, south, c[k + "s" if ghost else "south"])
    _poly(img, east, c[k + "e" if ghost else "east"])
    _poly(img, top, c[k + "top" if ghost else "top"])
    edge = c["ghost_edge" if ghost else "edge"]
    for face in (south, east, top):
        _edge(img, face, edge)


def _parapet(img: np.ndarray, rect: tuple[float, float, float, float], z0: float, z1: float, c: dict) -> None:
    """パラペット: 外周の立ち上がりと、内側の床（屋上）。"""
    x0, y0, x1, y1 = rect
    t = 0.5
    _box(img, (x0, y0, x1, y1, z0, z1), c)
    _flat(img, (x0 + t, y0 + t, x1 - t, y1 - t), z1, c["south"])
    _edge(img, [(x0 + t, y0 + t, z1), (x1 - t, y0 + t, z1), (x1 - t, y1 - t, z1), (x0 + t, y1 - t, z1)], c["edge"])


def _glass_south(img: np.ndarray, c: dict) -> None:
    bx0, by, _, _, _, _ = BUILDING
    for a0, a1, z0, z1, panes in SOUTH_GLASS:
        x0, x1 = bx0 + a0, bx0 + a1
        _poly(img, [(x0, by, z0), (x1, by, z0), (x1, by, z1), (x0, by, z1)], c["glass_s"])
        for k in range(1, panes):
            x = x0 + (x1 - x0) * k / panes
            cv2.line(img, _p(x, by, z0), _p(x, by, z1), c["edge"], 1, cv2.LINE_8)
        cv2.line(img, _p(x0 + 0.5, by, z1 - 0.3), _p(x0 + 3, by, z1 - 0.3), c["glint"], 1, cv2.LINE_8)


def _glass_east(img: np.ndarray, c: dict) -> None:
    _, by0, bx1, _, _, _ = BUILDING
    for a0, a1, z0, z1, panes in EAST_GLASS:
        w = (a1 - a0) / panes
        for k in range(panes):
            y0 = by0 + a0 + k * w + 0.6
            y1 = y0 + w - 1.2
            _poly(img, [(bx1, y0, z0), (bx1, y1, z0), (bx1, y1, z1), (bx1, y0, z1)], c["glass_e"])


def _tree(img: np.ndarray, x: float, y: float, c: dict) -> None:
    bx, by = _p(x, y, 0)
    cv2.rectangle(img, (bx, by - 10), (bx + 1, by), c["trunk"], -1)
    for dx, dy, r, col in ((0, -16, 7, "leaf_dark"), (-2, -18, 5, "leaf"), (3, -17, 4, "leaf")):
        cv2.circle(img, (bx + dx, by + dy), r, c[col], -1, cv2.LINE_8)


def _person(img: np.ndarray, x: float, y: float, c: dict) -> None:
    bx, by = _p(x, y, 0)
    cv2.rectangle(img, (bx, by - 6), (bx + 1, by), c["person"], -1)
    cv2.rectangle(img, (bx, by - 8), (bx + 1, by - 7), c["person"], -1)


#: 札の数字「1」（3 x 5 の点）
ONE = ["010", "110", "010", "010", "111"]


def _mark(img: np.ndarray, c: dict) -> None:
    """checkback の手書きの指摘ふうに、塔屋を黄色の丸で囲み、番号の札を付ける。"""
    cx, cy = _p(24, 17.5, 21.5)
    for t, col in ((3, c["mark_edge"]), (1, c["mark"])):
        cv2.ellipse(img, (cx, cy), (34, 19), -8, 20, 340, col, t, cv2.LINE_8)
    tx, ty = cx + 40, cy - 30
    cv2.line(img, (cx + 28, cy - 12), (tx, ty + 8), c["mark_edge"], 3, cv2.LINE_8)
    cv2.line(img, (cx + 28, cy - 12), (tx, ty + 8), c["mark"], 1, cv2.LINE_8)
    cv2.rectangle(img, (tx - 1, ty - 1), (tx + 12, ty + 14), c["mark_edge"], -1)
    cv2.rectangle(img, (tx, ty), (tx + 11, ty + 13), c["mark"], -1)
    for r, row in enumerate(ONE):
        for k, ch in enumerate(row):
            if ch == "1":
                x, y = tx + 3 + k * 2, ty + 2 + r * 2
                cv2.rectangle(img, (x, y), (x + 1, y + 1), c["mark_edge"], -1)


def draw(c: dict) -> np.ndarray:
    w = (X1 + Y1 - X0 - Y0) * A + 2 * PAD
    h = (X1 - X0 + Y1 - Y0) * A // 2 + 26 * H + 2 * PAD
    img = np.zeros((h, w, 3), np.uint8)
    mask = np.zeros((h, w), np.uint8)

    _flat(img, ROAD[:4], 0, c["road"])
    for x in range(X0, X1, 4):  # 道路の中央線（破線）
        cv2.line(img, _p(x, -8, 0), _p(x + 2, -8, 0), c["road_line"], 1, cv2.LINE_8)
    _flat(img, SIDEWALK[:4], 0.15, c["walk"])
    _flat(img, SITE, 0.15, c["site"])
    _edge(img, [(x, y, 0.15) for x, y in ((0, 0), (36, 0), (36, 30), (0, 30))], c["edge"])
    _box(img, BUILDING, c)
    _glass_south(img, c)
    _glass_east(img, c)
    _parapet(img, BUILDING[:4], BUILDING[5], PARAPET, c)
    _box(img, PENTHOUSE, c)
    _parapet(img, PENTHOUSE[:4], PENTHOUSE[5], PH_PARAPET, c)
    _box(img, CANOPY, c)
    for t in TREES:
        _tree(img, *t, c)
    for p in PEOPLE:
        _person(img, *p, c)
    _mark(img, c)

    # 描いた所だけを残す（背景は透明）
    mask[(img != 0).any(axis=2)] = 255
    ys, xs = np.nonzero(mask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgba = np.dstack([img, mask])[y0:y1, x0:x1]
    return rgba


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, palette in (("office-day", DAY), ("office-night", NIGHT)):
        rgba = draw(palette)
        bgra = cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA)
        ok, buf = cv2.imencode(".png", bgra)
        assert ok
        (OUT / f"{name}.png").write_bytes(buf.tobytes())
        print(f"{name}.png {rgba.shape[1]} x {rgba.shape[0]}")
    _og(draw(DAY))


def _og(rgba: np.ndarray) -> None:
    """共有のときの絵（1200 x 630）: 打ち放しの地に、昼の絵を整数倍で置き、下に黄色の帯。"""
    w, h = 1200, 630
    k = max(1, min((w - 80) // rgba.shape[1], (h - 100) // rgba.shape[0]))
    art = cv2.resize(rgba, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST)
    canvas = np.zeros((h, w, 3), np.uint8)
    canvas[:] = (0xD8, 0xD8, 0xD4)
    canvas[h - 24 :, :] = (0xFF, 0xE6, 0x00)
    ah, aw = art.shape[:2]
    y0, x0 = (h - 24 - ah) // 2, (w - aw) // 2
    a = art[..., 3:4].astype(np.float32) / 255
    region = canvas[y0 : y0 + ah, x0 : x0 + aw]
    region[:] = (art[..., :3] * a + region * (1 - a)).astype(np.uint8)
    ok, buf = cv2.imencode(".png", cv2.cvtColor(canvas, cv2.COLOR_RGB2BGR))
    assert ok
    (OUT.parent / "og.png").write_bytes(buf.tobytes())
    print(f"og.png {w} x {h}（{k} 倍）")


if __name__ == "__main__":
    main()
