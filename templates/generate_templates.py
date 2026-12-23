# -*- coding: utf-8 -*-
"""SAI2 用の制作テンプレート（PSD）を作ります。既にあるファイルは上書きしません。
使い方: python generate_templates.py [出力フォルダ]（省略時は ピクチャ\\sai2\\テンプレート）
"""
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer, Group
from psd_tools.constants import BlendMode, Compression
from PIL import Image, ImageDraw, ImageFont
import os, sys
F=next((p for p in [r'C:\Windows\Fonts\YuGothM.ttc', r'C:\Windows\Fonts\meiryo.ttc', r'C:\Windows\Fonts\msgothic.ttc',
    '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'] if os.path.exists(p)), None)
def font(s): return ImageFont.truetype(F,s,index=0) if F else ImageFont.load_default()
def new(w,h,dpi=350):
    from psd_tools.psd.image_resources import ImageResource, ResoulutionInfo
    from psd_tools.constants import Resource
    p=PSDImage.new('RGB',(w,h))
    p._record.image_resources[Resource.RESOLUTION_INFO]=ImageResource(key=Resource.RESOLUTION_INFO,name='',data=ResoulutionInfo(horizontal=dpi<<16,horizontal_unit=1,width_unit=1,vertical=dpi<<16,vertical_unit=1,height_unit=1))
    return p
def pixel_layer(img,psd):   # 透明部分をレイヤーマスクではなく、ふつうの透明として持つレイヤーを作る（マスクだと描いても表示されない）
    l=PixelLayer.frompil(img,psd,'L',compression=Compression.RLE); r=l._record; ids=[int(c.id) for c in r.channel_info]
    if -2 in ids:
        m,t=ids.index(-2),ids.index(-1); l._channels[t].data=l._channels[m].data; l._channels[t].compression=l._channels[m].compression; r.channel_info[t].length=r.channel_info[m].length
        del l._channels[m]; del r.channel_info[m]; r.mask_data=None
    return l
def lay(psd,w,h,name,img=None,mode=BlendMode.NORMAL,op=1.0,vis=True,parent=None):
    img=img or Image.new('RGBA',(w,h),(0,0,0,0))
    l=pixel_layer(img,psd); l.name=name; l.blend_mode=mode; l.opacity=int(op*255); l.visible=vis
    (psd if parent is None else parent).append(l); return l
def grp(psd,name):
    g=Group.new(psd,'G'); g.name=name; return g
def white(w,h): return Image.new('RGBA',(w,h),(255,255,255,255))
C=(40,140,230,255); R=(230,70,90,255); G=(30,170,110,255)
def label(d,xy,t,col,s): d.text(xy,t,fill=col,font=font(s),stroke_width=max(2,s//12),stroke_fill=(255,255,255,255))
def dashed(d,a,b,col,w,dash=30):
    import math
    (x1,y1),(x2,y2)=a,b; L=math.hypot(x2-x1,y2-y1); n=int(L//dash)
    for i in range(0,n,2):
        t0,t1=i/n,min((i+1)/n,1); d.line([(x1+(x2-x1)*t0,y1+(y2-y1)*t0),(x1+(x2-x1)*t1,y1+(y2-y1)*t1)],fill=col,width=w)
OUT=(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.expanduser('~'),'Pictures','sai2','テンプレート'))+os.sep
os.makedirs(OUT,exist_ok=True)
_orig_save=PSDImage.save
def _save(self,path,*a,**k):
    if os.path.exists(path): print('既にあるのでスキップ:',os.path.basename(path)); return
    _orig_save(self,path,*a,**k); print('作成:',os.path.basename(path))
PSDImage.save=_save

# 1) 立ち絵（ノベル）1600x3200
w,h=1600,3200; p=new(w,h)
lay(p,w,h,'背景',white(w,h))
lay(p,w,h,'ラフ',op=0.4)
g=grp(p,'塗り'); lay(p,w,h,'下塗り',parent=g); lay(p,w,h,'影（乗算）',mode=BlendMode.MULTIPLY,parent=g); lay(p,w,h,'ハイライト（スクリーン）',mode=BlendMode.SCREEN,parent=g)
lay(p,w,h,'線画')
g=grp(p,'表情差分（1つずつ表示）'); 
for n in ['頬・汗','口','目','眉']: lay(p,w,h,n,parent=g)
gi=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(gi)
dashed(d,(w/2,0),(w/2,h),C,4); label(d,(w/2+20,30),'中心',C,48)
d.line([(0,120),(w,120)],fill=G,width=5); label(d,(30,130),'頭の上の余白ここまで',G,52)
d.line([(0,2160),(w,2160)],fill=R,width=6); label(d,(30,2175),'ゲーム画面(1080p)に50%で表示すると、ここから下は画面外',R,52)
dashed(d,(0,1620),(w,1620),R,5); label(d,(30,1635),'(同じ条件で) ここから下はメッセージ枠に隠れやすい',R,52)
lay(p,w,h,'ガイド（書き出す前に非表示）',gi,op=0.7)
p.save(OUT+'立ち絵テンプレート.psd')

# 2) イベントCG・背景 3840x2160
w,h=3840,2160; p=new(w,h)
lay(p,w,h,'背景',white(w,h)); lay(p,w,h,'背景美術')
lay(p,w,h,'ラフ',op=0.4)
g=grp(p,'人物の塗り'); lay(p,w,h,'下塗り',parent=g); lay(p,w,h,'影（乗算）',mode=BlendMode.MULTIPLY,parent=g); lay(p,w,h,'ハイライト（スクリーン）',mode=BlendMode.SCREEN,parent=g)
lay(p,w,h,'線画'); lay(p,w,h,'光・空気感（スクリーン）',mode=BlendMode.SCREEN)
gi=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(gi)
for i in (1,2):
    dashed(d,(w*i/3,0),(w*i/3,h),C,4); dashed(d,(0,h*i/3),(w,h*i/3),C,4)
d.rectangle([w*0.05,h*0.05,w*0.95,h*0.95],outline=G,width=6); label(d,(w*0.05+20,h*0.05+10),'セーフエリア（端5%は切れることがある）',G,64)
d.line([(0,1620),(w,1620)],fill=R,width=8); label(d,(60,1640),'ここから下はメッセージ枠に隠れやすい（下25%）',R,72)
label(d,(w/3+20,20),'三分割線',C,56)
lay(p,w,h,'ガイド（書き出す前に非表示）',gi,op=0.7)
p.save(OUT+'イベントCGテンプレート.psd')

# 3) SNS縦 4:5 2160x2700
w,h=2160,2700; p=new(w,h)
lay(p,w,h,'背景',white(w,h)); lay(p,w,h,'ラフ',op=0.4)
g=grp(p,'塗り'); lay(p,w,h,'下塗り',parent=g); lay(p,w,h,'影（乗算）',mode=BlendMode.MULTIPLY,parent=g); lay(p,w,h,'ハイライト（スクリーン）',mode=BlendMode.SCREEN,parent=g)
lay(p,w,h,'線画'); lay(p,w,h,'サイン・文字')
gi=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(gi)
d.rectangle([0,(h-w)/2,w-1,(h+w)/2],outline=R,width=8); label(d,(30,(h-w)/2+15),'正方形（1:1）で切り抜かれる範囲',R,64)
cw=h*3/4; d.rectangle([(w-cw)/2,0,(w+cw)/2,h-1],outline=C,width=8); label(d,((w-cw)/2+30,h-110),'プロフィール一覧（3:4）で見える範囲',C,64)
lay(p,w,h,'ガイド（書き出す前に非表示）',gi,op=0.7)
p.save(OUT+'SNS縦4対5テンプレート.psd')

# 4) らくがき 1600x1200
w,h=1600,1200; p=new(w,h,150)
lay(p,w,h,'紙',white(w,h)); lay(p,w,h,'下描き',op=0.35); lay(p,w,h,'色（線の下）'); lay(p,w,h,'線')
p.save(OUT+'らくがきテンプレート.psd')

import math
def guide_img(w,h): im=Image.new('RGBA',(w,h),(0,0,0,0)); return im, ImageDraw.Draw(im)

# A) キャラ設定画（三面図）3840x2160
w,h=3840,2160; p=new(w,h)
lay(p,w,h,'背景',white(w,h))
gi,d=guide_img(w,h)
top,bot=220,2040; n=7; u=(bot-top)/n
for k in range(n+1):
    y=top+k*u; d.line([(80,y),(2780,y)],fill=C if k in (0,n) else (150,185,230,255),width=4 if k in (0,n) else 2)
    if k<n: label(d,(20,y+u/2-30),str(k+1),C,44)
d.line([(80,top+(bot-top)/2),(2780,top+(bot-top)/2)],fill=R,width=3)
for i,t in enumerate(['正面','横','背面']):
    x0=120+i*900; d.rectangle([x0,top,x0+840,bot],outline=(200,210,225,255),width=2); label(d,(x0+10,120),t,C,64)
    dashed(d,(x0+420,top),(x0+420,bot),C,3)
d.rectangle([2900,120,3780,1000],outline=G,width=4); label(d,(2920,130),'顔アップ',G,56)
label(d,(2920,1030),'カラー',G,56)
names=['肌','肌影','髪','髪影','目','服1','服2','服3','小物','線']
for i,nm in enumerate(names):
    x=2920+(i%5)*172; y=1110+(i//5)*230; d.rectangle([x,y,x+150,y+150],outline=G,width=3); label(d,(x+4,y+156),nm,G,36)
d.rectangle([2900,1600,3780,2040],outline=G,width=4); label(d,(2920,1610),'メモ（名前・身長・性格・口調）',G,44)
label(d,(1000,40),'7頭身の目安（赤線＝股）。頭身を変えるときはガイドを無視してOK',C,48)
lay(p,w,h,'ラフ',op=0.4)
g=grp(p,'塗り'); lay(p,w,h,'下塗り',parent=g); lay(p,w,h,'影（乗算）',mode=BlendMode.MULTIPLY,parent=g); lay(p,w,h,'ハイライト（スクリーン）',mode=BlendMode.SCREEN,parent=g)
lay(p,w,h,'線画'); lay(p,w,h,'カラー見本'); lay(p,w,h,'文字・メモ')
lay(p,w,h,'ガイド（書き出す前に非表示）',gi,op=0.7)
p.save(OUT+'キャラ設定画テンプレート.psd')

# B) 表情差分シート 2400x2400
w,h=2400,2400; p=new(w,h)
lay(p,w,h,'背景',white(w,h))
gi,d=guide_img(w,h)
labels=['通常','笑顔','怒り','悲しみ','驚き','照れ','困り','ジト目','決め顔']
for i,t in enumerate(labels):
    x0,y0=(i%3)*800,(i//3)*800
    d.rectangle([x0+10,y0+10,x0+790,y0+790],outline=(200,210,225,255),width=3)
    cx,cy,r=x0+400,y0+380,230
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(150,185,230,255),width=3)
    dashed(d,(cx,cy-r-40),(cx,cy+r+150),C,3); d.line([(cx-r,cy+30),(cx+r,cy+30)],fill=C,width=2)
    label(d,(x0+30,y0+20),t,G,56)
lay(p,w,h,'ラフ',op=0.4); lay(p,w,h,'線画'); g=grp(p,'塗り'); lay(p,w,h,'下塗り',parent=g); lay(p,w,h,'影（乗算）',mode=BlendMode.MULTIPLY,parent=g)
lay(p,w,h,'ガイド（書き出す前に非表示）',gi,op=0.7)
p.save(OUT+'表情差分シートテンプレート.psd')

# C) 将棋の駒 1024x1024
w,h=1024,1024; p=new(w,h)
cx=w/2; bw,tw=760,560; yb,ys,yt=960,250,60
pts=[(cx-bw/2,yb),(cx+bw/2,yb),(cx+tw/2,ys),(cx,yt),(cx-tw/2,ys)]
shape=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(shape).polygon(pts,fill=(226,196,140,255))
lay(p,w,h,'背景（透明で書き出すなら非表示）',white(w,h))
lay(p,w,h,'駒の形',shape)
for n_ in ['木目・塗り（クリッピング）','文字（クリッピング）','キャラ絵（クリッピング）']:
    l=lay(p,w,h,n_); l.clipping=True
gi,d=guide_img(w,h)
inset=[(cx-bw/2+70,yb-60),(cx+bw/2-70,yb-60),(cx+tw/2-60,ys+40),(cx,yt+110),(cx-tw/2+60,ys+40)]
d.polygon(inset,outline=G); 
for a,b in zip(inset,inset[1:]+inset[:1]): dashed(d,a,b,G,4,20)
label(d,(cx-200,yb+10),'破線の内側に文字・絵を収める',G,34)
dashed(d,(cx,yt),(cx,yb),C,2,16)
lay(p,w,h,'ガイド（書き出す前に非表示）',gi,op=0.7)
p.save(OUT+'将棋の駒テンプレート.psd')

# D) 4コマ漫画 A4 2894x4093
w,h=2894,4093; p=new(w,h)
lay(p,w,h,'背景',white(w,h))
frame=Image.new('RGBA',(w,h),(0,0,0,0)); fd=ImageDraw.Draw(frame)
mx=560; top=520; gap=60; ph=(h-top-300-gap*3)/4
gi,d=guide_img(w,h)
for k in range(4):
    y=top+k*(ph+gap); fd.rectangle([mx,y,w-mx,y+ph],outline=(0,0,0,255),width=8)
    d.rectangle([mx+60,y+60,w-mx-60,y+ph-60],outline=G,width=3); label(d,(mx-90,y+ph/2-40),str(k+1),C,64)
d.rectangle([mx,200,w-mx,440],outline=C,width=3); label(d,(mx+20,210),'タイトル',C,56)
label(d,(mx+70,top+70),'緑の枠の内側にセリフを置くと読みやすい',G,44)
lay(p,w,h,'ラフ',op=0.4); lay(p,w,h,'コマ枠',frame); lay(p,w,h,'線画'); g=grp(p,'塗り・トーン'); lay(p,w,h,'下塗り',parent=g); lay(p,w,h,'影（乗算）',mode=BlendMode.MULTIPLY,parent=g)
lay(p,w,h,'フキダシ・セリフ'); lay(p,w,h,'ガイド（書き出す前に非表示）',gi,op=0.7)
p.save(OUT+'4コマ漫画テンプレート.psd')

