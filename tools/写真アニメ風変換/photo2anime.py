# -*- coding: utf-8 -*-
"""写真 → アニメ背景風 変換ツール（SAI2 で仕上げる用）
使い方: 画像ファイルを「写真をアニメ風に.bat」にドラッグ＆ドロップ
出力（元画像と同じフォルダ）:
  ○○_アニメ風_鮮やか.png / ○○_アニメ風_ナチュラル.png / ○○_アニメ風.psd（レイヤー分け）
  線画画像（白背景の黒線）を一緒にドロップすると「線画なじませ」レイヤーにも使います（ファイル名に「線」を含めてください）
"""
import sys, os
import numpy as np, cv2

MAX_SIDE = 3200   # これより大きい画像は縮小して処理

def imread(p):
    data = np.fromfile(p, np.uint8)           # 日本語パス対応
    im = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if im is None: raise RuntimeError('画像を読めませんでした: ' + p)
    return im

def imwrite(p, im):
    ok, buf = cv2.imencode(os.path.splitext(p)[1], im); buf.tofile(p)

def flatten_detail(img):
    """細部をつぶして面を作る（エッジは残す）"""
    h, w = img.shape[:2]; s = max(h, w) / 1600
    out = img
    for _ in range(2):
        out = cv2.bilateralFilter(out, 9, 40, 7)
    small = cv2.resize(out, (int(w / max(s, 1)), int(h / max(s, 1))), interpolation=cv2.INTER_AREA)
    ms = cv2.pyrMeanShiftFiltering(small, 9, 22)
    ms = cv2.resize(ms, (w, h), interpolation=cv2.INTER_CUBIC)
    # 元の輪郭のシャープさを少し戻す
    return cv2.addWeighted(ms, 0.8, out, 0.2, 0)

def quantize(img, k):
    """色数を減らしてパキッとした面にする（Lab 空間の k-means）"""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    pts = lab.reshape(-1, 3).astype(np.float32)
    rng = np.random.default_rng(0)
    sample = pts[rng.choice(len(pts), min(len(pts), 120000), replace=False)]
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5)
    _, _, centers = cv2.kmeans(sample, k, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    # 全画素を一番近い色へ（分割して省メモリ）
    labels = np.empty(len(pts), np.int32)
    for i in range(0, len(pts), 400000):
        d = ((pts[i:i+400000, None, :] - centers[None]) ** 2).sum(-1)
        labels[i:i+400000] = d.argmin(1)
    q = centers[labels].reshape(lab.shape).astype(np.uint8)
    q = cv2.medianBlur(q, 5)                 # 細かいゴミを消す
    return cv2.cvtColor(q, cv2.COLOR_LAB2BGR)

def grade(img, vivid):
    """彩度・コントラスト調整と、影を青寄りにする色調"""
    f = img.astype(np.float32) / 255
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    hsv[..., 1] = np.clip(hsv[..., 1] * (1.35 if vivid else 1.12), 0, 1)
    f = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    c = 0.18 if vivid else 0.08                      # S字カーブ
    f = np.clip(f + c * (f - 0.5) * (1 - np.abs(2 * f - 1)) * 2, 0, 1)
    lum = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    sh = np.clip((0.55 - lum) / 0.4, 0, 1)[..., None]   # 暗いほど 1
    blue = np.array([1.06, 0.90, 0.80], np.float32)     # BGR: 青寄りの影
    f = f * (1 - sh * 0.55) + f * blue * (sh * 0.55)
    hl = np.clip((lum - 0.7) / 0.3, 0, 1)[..., None]     # 明部はほんのり暖色
    f = f * (1 - hl * 0.25) + f * np.array([0.95, 1.0, 1.05], np.float32) * (hl * 0.25)
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)

def auto_lines(img):
    """写真から輪郭線を拾う（薄めに使う想定）"""
    g = cv2.cvtColor(cv2.bilateralFilter(img, 9, 50, 7), cv2.COLOR_BGR2GRAY)
    e = cv2.adaptiveThreshold(cv2.medianBlur(g, 5), 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 6)
    return 255 - e            # 線=255

def line_layer(line_alpha):
    """線を透過＋ブルーグレーにした RGBA"""
    h, w = line_alpha.shape
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 120, 105, 95   # BGR → ブルーグレー
    rgba[..., 3] = line_alpha
    return rgba

def save_psd(path, layers):
    from psd_tools import PSDImage
    from psd_tools.api.layers import PixelLayer
    from psd_tools.constants import BlendMode, Compression
    from PIL import Image
    def pixel_layer(img, psd):
        """透明部分をレイヤーマスクではなく、ふつうの透明として持つレイヤーを作る（黒いマスクが付くと、描いても表示されない）"""
        l = PixelLayer.frompil(img, psd, 'L', compression=Compression.RLE); r = l._record; ids = [int(c.id) for c in r.channel_info]
        if -2 in ids:
            m, t = ids.index(-2), ids.index(-1)
            l._channels[t].data = l._channels[m].data; l._channels[t].compression = l._channels[m].compression; r.channel_info[t].length = r.channel_info[m].length
            del l._channels[m]; del r.channel_info[m]; r.mask_data = None
        return l
    h, w = layers[0][1].shape[:2]
    psd = PSDImage.new('RGB', (w, h))
    for name, arr, mode, opacity, visible in layers:
        if arr.shape[2] == 3: pil = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)).convert('RGBA')
        else: pil = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGRA2RGBA))
        lay = pixel_layer(pil, psd)
        lay.name = name
        lay.blend_mode = mode; lay.opacity = int(opacity * 255); lay.visible = visible
        psd.append(lay)
    psd.save(path)

def process(photo, lineart=None):
    from psd_tools.constants import BlendMode
    src = imread(photo); h, w = src.shape[:2]
    s = MAX_SIDE / max(h, w)
    if s < 1: src = cv2.resize(src, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    base = flatten_detail(src)
    out = {}
    for vivid, k, tag in [(True, 28, '鮮やか'), (False, 40, 'ナチュラル')]:
        q = quantize(base, k)
        if not vivid: q = cv2.addWeighted(q, 0.7, base, 0.3, 0)   # ナチュラルは階調の段差を少しなじませる
        out[tag] = grade(q, vivid)
    stem = os.path.splitext(photo)[0]
    for tag, im in out.items(): imwrite(f'{stem}_アニメ風_{tag}.png', im)
    if lineart:
        la = cv2.cvtColor(imread(lineart), cv2.COLOR_BGR2GRAY)
        la = 255 - cv2.resize(la, (src.shape[1], src.shape[0]), interpolation=cv2.INTER_AREA)
        lname, lop, lvis = '線画なじませ(乗算)', 1.0, True
    else:
        la = auto_lines(src); lname, lop, lvis = '自動輪郭線(乗算・お好みで)', 0.45, False
    empty = np.zeros((src.shape[0], src.shape[1], 4), np.uint8)
    save_psd(f'{stem}_アニメ風.psd', [
        ('元写真', src, BlendMode.NORMAL, 1.0, False),
        ('ナチュラル', out['ナチュラル'], BlendMode.NORMAL, 1.0, False),
        ('鮮やか', out['鮮やか'], BlendMode.NORMAL, 1.0, True),
        (lname, line_layer(la), BlendMode.MULTIPLY, lop, lvis),
        ('光の描き込み用(スクリーン)', empty, BlendMode.SCREEN, 1.0, True),
    ])
    print('完了:', os.path.basename(stem) + '_アニメ風 (png×2, psd)')

if __name__ == '__main__':
    files = sys.argv[1:]
    if not files: print(__doc__); sys.exit()
    lines = [f for f in files if '線' in os.path.basename(f)]
    photos = [f for f in files if f not in lines]
    for p in photos:
        try: process(p, lines[0] if lines else None)
        except Exception as e: print('エラー:', p, e)
