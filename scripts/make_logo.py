"""ロゴ（ヘッダーのカモ）とファビコンを、ドットの並びから作る。

カモは kamocup（別に作っているゲーム）のアイコンのカモを、1 マスずつ読み取ったもの。
動かすと public/kamo.svg・public/favicon.svg・public/apple-touch-icon.png を書き直す。

    python scripts/make_logo.py
"""

from pathlib import Path

from PIL import Image

PUBLIC = Path(__file__).resolve().parent.parent / "public"

# 16 x 15 マス。. は透明。
DUCK = """\
.........a.a.a..
.........aaaaa..
.........abbaa..
.........ccccc..
........cddddc..
........cdddcdee
........cdddfdec
.........cdddc..
cc.......cdddc..
cdcccccccddddc..
.cddddddddddddc.
.cddddddddddddc.
..cddddddddddc..
...cccccccccc...
....ee...ee.....
"""

COLORS = {
    "a": "#ffc94a",  # 王冠
    "b": "#e0453a",  # 王冠の石
    "c": "#14141f",  # 縁と目
    "d": "#f3ead2",  # 体
    "e": "#f08c2e",  # くちばしと足
    "f": "#f39a8f",  # ほお
}
NIGHT = "#1e2140"  # ファビコンの地の色（kamocup のアイコンの夜空）

ROWS = DUCK.splitlines()
WIDTH = len(ROWS[0])
HEIGHT = len(ROWS)


def paths(dx: int = 0, dy: int = 0) -> str:
    """色ごとに、横に続くマスを1つの長方形にまとめた path を返す。"""
    out = []
    for key, color in COLORS.items():
        d = []
        for y, row in enumerate(ROWS):
            x = 0
            while x < WIDTH:
                if row[x] != key:
                    x += 1
                    continue
                end = x
                while end < WIDTH and row[end] == key:
                    end += 1
                d.append(f"M{x + dx} {y + dy}h{end - x}v1h{x - end}z")
                x = end
        out.append(f'  <path fill="{color}" d="{"".join(d)}"/>')
    return "\n".join(out)


def svg(view: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" shape-rendering="crispEdges">\n'
        f"{body}\n</svg>\n"
    )


def main() -> None:
    """ロゴ・ファビコン・ホーム画面のアイコンを書き出す。"""
    for row in ROWS:
        assert len(row) == WIDTH, "マスの数が行ごとに違う"
    (PUBLIC / "kamo.svg").write_text(svg(f"0 0 {WIDTH} {HEIGHT}", paths()), encoding="utf-8", newline="\n")
    # ファビコンは 18 x 18。夜空の地に、上 2 マス・左右と下 1 マスあけて置く。
    body = f'  <rect width="18" height="18" fill="{NIGHT}"/>\n' + paths(1, 2)
    (PUBLIC / "favicon.svg").write_text(svg("0 0 18 18", body), encoding="utf-8", newline="\n")
    # ホーム画面のアイコン（180 px）は 1 マス 10 px で描く。
    img = Image.new("RGB", (18, 18), NIGHT)
    for y, row in enumerate(ROWS):
        for x, key in enumerate(row):
            if key in COLORS:
                img.putpixel((x + 1, y + 2), tuple(int(COLORS[key][i : i + 2], 16) for i in (1, 3, 5)))
    img.resize((180, 180), Image.NEAREST).save(PUBLIC / "apple-touch-icon.png")


if __name__ == "__main__":
    main()
