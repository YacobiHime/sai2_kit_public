# -*- coding: utf-8 -*-
"""Drawabox 練習シート生成（SAI2 用 PSD）
実行するたびに、点や線の位置がランダムに変わる新しいシートを
  ピクチャ\\sai2\\Drawabox\\<日付>\\ に作ります。
各 PSD は「紙 / ガイド / 練習」の3レイヤー。描くのは一番上の「練習」レイヤーへ。
"""
import os, sys, math, random, datetime
from PIL import Image, ImageDraw, ImageFont
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import Compression

W, H = 1920, 1080
GUIDE = (70, 140, 220, 255)
SOFT = (150, 185, 230, 255)
TEXT = (90, 90, 110, 255)

def find_font():
    for p in [r'C:\Windows\Fonts\YuGothM.ttc', r'C:\Windows\Fonts\meiryo.ttc', r'C:\Windows\Fonts\msgothic.ttc',
              '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc']:
        if os.path.exists(p): return p
    return None
FONT = find_font()
def font(s): return ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default()

def canvas(title, howto):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((24, 14), title, fill=TEXT, font=font(30))
    d.text((24, 54), howto, fill=TEXT, font=font(20))
    return im, d

def dot(d, x, y, r=6, fill=True):
    d.ellipse([x-r, y-r, x+r, y+r], outline=GUIDE, width=3, fill=GUIDE if fill else None)

def rnd_pt(margin=120, top=120):
    return random.uniform(margin, W-margin), random.uniform(top, H-margin)

def sheet_superimposed():
    im, d = canvas('01 重ね線', '薄い線の上を、肩から腕を動かして8回ずつ同じ線をなぞる。速さは一定、途中で止めない。')
    for _ in range(8):
        while True:
            (x1, y1), (x2, y2) = rnd_pt(), rnd_pt()
            if 300 < math.hypot(x2-x1, y2-y1) < 900: break
        d.line([(x1, y1), (x2, y2)], fill=SOFT, width=3); dot(d, x1, y1, 5, False); dot(d, x2, y2, 5)
    return im

def sheet_ghosted_lines():
    im, d = canvas('02 ゴースト線', '○から●へ。素振りを何回かしてから、一気に引く。はみ出しても気にしない。')
    placed = []
    for i in range(12):
        for _ in range(500):
            (x1, y1), (x2, y2) = rnd_pt(), rnd_pt()
            if not (250 < math.hypot(x2-x1, y2-y1) < 650): continue
            if all(min(math.hypot(x1-a, y1-b), math.hypot(x2-a, y2-b)) > 90 for a, b in placed): break
        placed += [(x1, y1), (x2, y2)]
        dot(d, x1, y1, 7, False); dot(d, x2, y2, 7)
        for (x, y) in ((x1, y1), (x2, y2)): d.text((x+12, y-30), str(i+1), fill=SOFT, font=font(22))
    return im

def convex_quad(cx, cy, s):
    angs = sorted(random.uniform(0, 2*math.pi) for _ in range(4))
    while min((angs[(i+1) % 4]-angs[i]) % (2*math.pi) for i in range(4)) < 0.9:
        angs = sorted(random.uniform(0, 2*math.pi) for _ in range(4))
    return [(cx+math.cos(a)*s*random.uniform(0.7, 1), cy+math.sin(a)*s*random.uniform(0.7, 1)) for a in angs]

def sheet_planes():
    im, d = canvas('03 ゴースト平面', '4つの点を結んで四角形に。次に対角線、最後に中心を通る2本の線もゴースト線で引く。')
    for r in range(2):
        for c in range(4):
            x0, y0 = 40+c*470, 110+r*480
            d.rectangle([x0, y0, x0+440, y0+450], outline=(220, 228, 240, 255), width=1)
            for x, y in convex_quad(x0+220, y0+225, 170): dot(d, x, y, 6)
    return im

def sheet_ellipse_table():
    im, d = canvas('04 楕円の表', '各マスを楕円でぎっしり埋める。楕円は2〜3周なぞってから離す。マスの壁にきちんと触れさせる。')
    y = 110
    for row in range(4):
        h = random.choice([150, 190, 220]); x = 40
        while x < W-80:
            w = random.randint(140, 420); w = min(w, W-40-x)
            if w < 90: break
            d.rectangle([x, y, x+w, y+h], outline=SOFT, width=3); x += w
        y += h + 20
        if y > H-160: break
    return im

def sheet_funnels():
    im, d = canvas('05 ファネル', '中心線（青）に楕円の短軸を合わせ、外側の2本の線に触れるように楕円を並べる。奥ほど丸く、手前ほど細く。')
    for i in range(4):
        cx = 260 + i*470; cy = 600; ang = random.uniform(-0.15, 0.15); L = 360
        ax, ay = math.sin(ang), -math.cos(ang); nx, ny = -ay, ax
        top = (cx+ax*L, cy+ay*L); bot = (cx-ax*L, cy-ay*L)
        d.line([top, bot], fill=GUIDE, width=3)
        wt, wb = random.uniform(90, 130), random.uniform(25, 60)
        for s in (1, -1):
            d.line([(top[0]+nx*wt*s, top[1]+ny*wt*s), (bot[0]+nx*wb*s, bot[1]+ny*wb*s)], fill=SOFT, width=3)
    return im

def sheet_rough_perspective():
    im, d = canvas('06 ラフ透視（1点）', '水平線と消失点（●）だけを頼りに箱を描く。奥行きの線はすべて消失点に向ける。描いたあと線を延長して確認。')
    hy = random.randint(420, 680); vx = random.randint(700, 1220)
    d.line([(0, hy), (W, hy)], fill=GUIDE, width=3); dot(d, vx, hy, 9)
    for i in range(1, 3): d.line([(0, 100+i*320), (W, 100+i*320)], fill=SOFT, width=1)
    return im

def sheet_boxes():
    im, d = canvas('07 箱（250箱チャレンジ用）', '各枠に箱を1つ。手前の角（Y字）から描き始め、平行な線の組は同じ消失点へ向かうように。')
    for r in range(2):
        for c in range(4):
            x, y = 40+c*470, 110+r*480
            d.rectangle([x, y, x+440, y+450], outline=SOFT, width=2)
            px, py = x+random.uniform(140, 300), y+random.uniform(160, 300); dot(d, px, py, 5)
    return im

SHEETS = [sheet_superimposed, sheet_ghosted_lines, sheet_planes, sheet_ellipse_table,
          sheet_funnels, sheet_rough_perspective, sheet_boxes]

def pixel_layer(img, psd):
    """透明部分をレイヤーマスクではなく、ふつうの透明として持つレイヤーを作る（黒いマスクが付くと、描いても表示されない）"""
    l = PixelLayer.frompil(img, psd, 'L', compression=Compression.RLE); r = l._record; ids = [int(c.id) for c in r.channel_info]
    if -2 in ids:
        m, t = ids.index(-2), ids.index(-1)
        l._channels[t].data = l._channels[m].data; l._channels[t].compression = l._channels[m].compression; r.channel_info[t].length = r.channel_info[m].length
        del l._channels[m]; del r.channel_info[m]; r.mask_data = None
    return l

def save_psd(path, guide):
    psd = PSDImage.new('RGB', (W, H))
    for name, img in [('紙', Image.new('RGBA', (W, H), (255, 255, 255, 255))), ('ガイド', guide),
                      ('練習', Image.new('RGBA', (W, H), (0, 0, 0, 0)))]:
        l = pixel_layer(img, psd); l.name = name; psd.append(l)
    psd.save(path)

def main(out_root=None):
    today = datetime.date.today().isoformat()
    random.seed(today + str(random.random()))
    out_root = out_root or os.path.join(os.path.expanduser('~'), 'Pictures', 'sai2', 'Drawabox')
    out = os.path.join(out_root, today)
    n = 1
    while os.path.exists(out): n += 1; out = os.path.join(out_root, f'{today}_{n}')
    os.makedirs(out)
    for f in SHEETS:
        g = f(); title = f.__name__.replace('sheet_', '')
        name = {'superimposed': '01_重ね線', 'ghosted_lines': '02_ゴースト線', 'planes': '03_ゴースト平面',
                'ellipse_table': '04_楕円の表', 'funnels': '05_ファネル', 'rough_perspective': '06_ラフ透視',
                'boxes': '07_箱'}[title]
        save_psd(os.path.join(out, name + '.psd'), g)
    print('作成しました:', out)
    return out

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
