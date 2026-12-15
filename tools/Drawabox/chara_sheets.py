# -*- coding: utf-8 -*-
"""キャラクター練習シート生成（SAI2 用 PSD）
ピクチャ\\sai2\\キャラ練習\\<日付>\\ に5枚作ります（顔の角度や光の向きは毎回ランダム）。
"""
import os, sys, math, random, datetime
from PIL import Image, ImageDraw
from drawabox_sheets import W, H, GUIDE, SOFT, TEXT, font, canvas, dot, save_psd

def rot(p, yaw, pitch):
    x, y, z = p
    x, z = x*math.cos(yaw)+z*math.sin(yaw), -x*math.sin(yaw)+z*math.cos(yaw)
    y, z = y*math.cos(pitch)-z*math.sin(pitch), y*math.sin(pitch)+z*math.cos(pitch)
    return x, y, z

def great_circle(d, cx, cy, r, yaw, pitch, kind, col, w):
    pts = []
    for i in range(181):
        t = i/180*2*math.pi
        p = (math.sin(t), math.cos(t), 0) if kind == 'mer' else (math.cos(t), 0, math.sin(t))
        x, y, z = rot(p, yaw, pitch); pts.append((cx+x*r, cy+y*r, z))
    for a, b in zip(pts, pts[1:]):
        if a[2] < -0.02 and b[2] < -0.02: continue   # 裏側は描かない
        d.line([a[:2], b[:2]], fill=col, width=w)

def sheet_heads():
    im, d = canvas('08 顔のアタリ', '球（頭蓋）に描かれた縦線＝顔の中心、横線＝目の高さ。これに合わせてあご・耳・目鼻口を置いて顔を描く。')
    for r_ in range(2):
        for c in range(4):
            cx, cy, R = 250+c*470, 330+r_*440, 140
            yaw, pitch = random.uniform(-1.0, 1.0), random.uniform(-0.45, 0.45)
            d.ellipse([cx-R, cy-R, cx+R, cy+R], outline=SOFT, width=3)
            great_circle(d, cx, cy, R, yaw, pitch, 'mer', GUIDE, 3)
            great_circle(d, cx, cy, R, yaw, pitch, 'eq', GUIDE, 2)
            x, y, z = rot((0, 1.55, 0.35), yaw, pitch); dot(d, cx+x*R, cy+y*R, 5)   # あご先の目安
    return im

def sheet_proportion():
    im, d = canvas('09 頭身ガイド', '左から6・7・8頭身。目盛り1つ＝頭1つ分。赤い線＝股（全身のほぼ半分）。目盛りに合わせて立ちポーズを描く。')
    top, bottom = 120, 1040; Hh = bottom-top
    for i, n in enumerate((6, 7, 8)):
        x0 = 120+i*620; u = Hh/n
        d.line([(x0, top), (x0, bottom)], fill=GUIDE, width=3)
        for k in range(n+1):
            y = top+k*u; d.line([(x0-15, y), (x0+520, y)], fill=SOFT if k not in (0, n) else GUIDE, width=1 if 0 < k < n else 2)
            if k < n: d.text((x0-50, y+u/2-14), str(k+1), fill=TEXT, font=font(22))
        d.line([(x0, top+Hh/2), (x0+520, top+Hh/2)], fill=(220, 90, 100, 255), width=2)
        d.text((x0+10, top-34), f'{n}頭身', fill=TEXT, font=font(24))
    return im

def sheet_values():
    im, d = canvas('10 明暗', '上の9マスを白→黒の段階で塗る。下の球と箱は、オレンジの光源から矢印の向きに光が当たっているとして影をつける。')
    for i in range(9): d.rectangle([60+i*200, 110, 240+i*200, 260], outline=SOFT, width=2)
    sx, sy = random.choice([(1650, 330), (1780, 620), (1650, 930), (1500, 330)]) if random.random() < 0.7 else (random.choice([1500, 1800]), random.choice([330, 930]))
    tx, ty = 700, 700; L = math.hypot(tx-sx, ty-sy); ux, uy = (tx-sx)/L, (ty-sy)/L
    O = (230, 150, 40, 255)
    d.ellipse([sx-26, sy-26, sx+26, sy+26], outline=O, width=4)
    for k in range(8):
        a = k*math.pi/4; d.line([(sx+math.cos(a)*34, sy+math.sin(a)*34), (sx+math.cos(a)*48, sy+math.sin(a)*48)], fill=O, width=4)
    ex, ey = sx+ux*200, sy+uy*200; d.line([(sx+ux*60, sy+uy*60), (ex, ey)], fill=O, width=6)
    d.polygon([(ex+ux*22, ey+uy*22), (ex-uy*14, ey+ux*14), (ex+uy*14, ey-ux*14)], fill=O)
    d.text((sx-20, sy+56), '光源', fill=TEXT, font=font(24))
    for i in range(3):
        cx = 220+i*470; d.ellipse([cx-150, 450, cx+150, 750], outline=SOFT, width=3)
    for i in range(3):
        x, y, s = 120+i*470, 830, 170
        f = [(x, y+60), (x+s, y+60), (x+s, y+60+s*0.9), (x, y+60+s*0.9)]
        o = (random.uniform(40, 90), -random.uniform(40, 70))
        b = [(px+o[0], py+o[1]) for px, py in f]
        for p, q in zip(f, f[1:]+f[:1]): d.line([p, q], fill=SOFT, width=2)
        for k in (0, 1, 2): d.line([f[k], b[k]], fill=SOFT, width=2)
        d.line([b[0], b[1]], fill=SOFT, width=2); d.line([b[1], b[2]], fill=SOFT, width=2)
    return im

def sheet_hatching():
    im, d = canvas('11 ハッチング', '①同じ間隔・同じ濃さ ②左から右へだんだん濃く ③交差させて暗く ④円の丸みに沿わせる。線は払いながら。')
    boxes = [(60, 120, 900, 500, '①均一'), (980, 120, 1860, 500, '②グラデーション →'), (60, 580, 900, 1030, '③クロス')]
    for x0, y0, x1, y1, t in boxes:
        d.rectangle([x0, y0, x1, y1], outline=SOFT, width=2); d.text((x0+10, y0+6), t, fill=TEXT, font=font(22))
    d.ellipse([1180, 590, 1620, 1030], outline=SOFT, width=3); d.text((1630, 600), '④曲面', fill=TEXT, font=font(22))
    return im

def sheet_copy_grid():
    im, d = canvas('12 模写グリッド', '左半分に資料画像を貼る（新規レイヤーに貼り付け→枠に合わせて変形）。右半分に、マス目を頼りに同じ位置関係で描く。')
    for side in (0, 1):
        x0, y0, w, h = 40+side*940, 110, 900, 930
        for k in range(7):
            d.line([(x0+w*k/6, y0), (x0+w*k/6, y0+h)], fill=SOFT, width=2 if k in (0, 6) else 1)
            d.line([(x0, y0+h*k/6), (x0+w, y0+h*k/6)], fill=SOFT, width=2 if k in (0, 6) else 1)
    d.text((60, H-40), '資料', fill=TEXT, font=font(22)); d.text((1000, H-40), '自分の絵', fill=TEXT, font=font(22))
    return im

SHEETS = [('08_顔のアタリ', sheet_heads), ('09_頭身ガイド', sheet_proportion), ('10_明暗', sheet_values),
          ('11_ハッチング', sheet_hatching), ('12_模写グリッド', sheet_copy_grid)]

def main(out_root=None):
    today = datetime.date.today().isoformat(); random.seed()
    out_root = out_root or os.path.join(os.path.expanduser('~'), 'Pictures', 'sai2', 'キャラ練習')
    out = os.path.join(out_root, today); n = 1
    while os.path.exists(out): n += 1; out = os.path.join(out_root, f'{today}_{n}')
    os.makedirs(out)
    for name, f in SHEETS: save_psd(os.path.join(out, name + '.psd'), f())
    print('作成しました:', out); return out

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
