# SAI2 お絵描きスターターキット

PaintTool SAI Ver.2 に、ブラシ・用紙質感・制作テンプレート・練習シートなどをまとめて追加するキットです。
`セットアップ.bat` を実行すると、**今の SAI2 のタブやブラシは消さずに**、新しいタブが追加されます。

> 個人が作った非公式のツールです。SYSTEMAX（PaintTool SAI）、XPPen、CELSYS（CLIP STUDIO PAINT）、Drawabox とは関係ありません。
> 動作確認：Windows 11、PaintTool SAI Ver.2 (64bit) Alpha 2026-10-19。SAI2 のバージョンによっては設定ファイルの形式が違い、うまく入らない可能性があります。

## 追加されるもの

### ツール（5つのタブ・合計52本）

| タブ | キー※ | 主なツール |
|---|---|---|
| ペン | P | つけペン、Gペン（ざらつき）、線画、均一ペン、強弱ペン、入り抜きペン、ボールペン風、サインペン |
| 鉛筆 | N | 鉛筆（紙目）、太芯鉛筆、寝かせ鉛筆（太く薄い影づけ用）、リアル鉛筆、濃い鉛筆、色鉛筆、下書き |
| 筆 | B | 乾いた油彩、厚塗り混色、ガッシュ、油彩・平筆、フラット（四角い筆先）、オイルパステル、水彩3種、墨、エアブラシ、木炭、チョーク、パステル、クレヨン |
| 消しゴム | E | ソフト消しゴム、模様で消す消しゴム（カケアミ・斜線・粒・渦・細斜線・放射） |
| 効果 | — | 斜線・カケアミ・ぐるぐる・粒の散布、網目ペン（タイツなど）、布地用エアブラシ |

※キーはセットアップ中に「割り当てる」を選んだ場合だけ。割り当てると、キーを押すたびにそのタブで**最後に使ったツール**に切り替わります（CLIP STUDIO PAINT のサブツールに近い動き）。

### 素材（すべて自作）
- ブラシ形状：フラット、オイルパステル、かすれ、消しゴム用の模様6種
- ブラシテクスチャ：鉛筆の紙目、粗目紙、漆喰風、網目、細かい粒
- 用紙質感：水彩紙（荒目・細目）、ケント紙、わら半紙、クラフト紙
- 散布パターン：斜線、カケアミ2種、ぐるぐる、粒子

### 制作テンプレート（`ピクチャ\sai2\テンプレート`、PSD）
らくがき／SNS縦4:5（正方形・3:4の切り抜き範囲つき）／立ち絵（ノベルゲーム向け、表情差分フォルダつき）／イベントCG・背景（三分割線・メッセージ枠の目安）／キャラ設定画（三面図＋カラー見本）／表情差分シート（9表情）／将棋の駒（クリッピング設定済み）／4コマ漫画

ガイドレイヤーは書き出す前に非表示にしてください。

### 練習シート（`C:\Tools\Drawabox`）
- `今日のDrawaboxシートを作る.bat`：重ね線、ゴースト線、ゴースト平面、楕円の表、ファネル、ラフ透視、箱（毎回ランダム）
- `今日のキャラ練習シートを作る.bat`：顔のアタリ（角度ランダム）、頭身ガイド、明暗、ハッチング、模写グリッド

Drawabox の公式教材ではありません。課題のルールは [Drawabox](https://drawabox.com/) 本家の指示を優先してください。

### その他のツール（任意）
- `C:\Tools\写真アニメ風変換\写真をアニメ風に.bat`：写真をドロップすると、色数を減らして影を青寄りにしたアニメ背景風の画像（PNG と レイヤー分けした PSD）を作ります
- `C:\Tools\SAI2`：SAI2 を常に最新版から起動する仕組み、作品と設定の自動バックアップ
- `xppen\XPPenのSAI2設定を直す.bat`：XPPen ドライバの「SAI2 専用設定」が古い sai2.exe の場所を指したままのときに直します

## 入っていないもの
- **SAI2 本体とライセンス**：[公式サイト](https://www.systemax.jp/sai/) で購入・ダウンロードしてください。
- **SAI2 に最初から入っている素材**、**CLIP STUDIO の素材**：一切含みません。

## セットアップ
1. SAI2 をインストール（展開）し、**一度起動して閉じる**（設定フォルダが作られます）
2. このリポジトリをダウンロード（緑の「Code」→「Download ZIP」→ 展開）
3. `セットアップ.bat` をダブルクリックして、質問に答える
4. SAI2 を起動すると、ツールパネルに「ペン・鉛筆・筆・消しゴム・効果」のタブが増えています

セットアップ前のツール設定は `ドキュメント\SYSTEMAX Software Development\SAIv2\backup_sai2_kit_日付` に保存されます。元に戻したいときは、SAI2 を閉じてからその中の `custool` を `SAIv2\settings\custool` に上書きしてください。

## おすすめのショートカット（手動で設定）
SAI2 の「その他 → ショートカットキーの割り当て」で設定します。左手デバイスや液タブのボタンから送ると便利です。

| キー | 機能 |
|---|---|
| F3 / F4 | 画面を左回転 / 右回転 |
| F5 | 回転を元に戻す |
| F6 | 左右反転 |
| F7 / F8 | ブラシサイズを小さく / 大きく |
| ↑↓←→ | 画面のスクロール（SAI2 の初期設定） |
| PageUp / PageDown | 拡大 / 縮小（SAI2 の初期設定） |

## ライセンス
- スクリプトとツール設定：[MIT License](LICENSE)
- 画像素材：[CC BY 4.0](LICENSE-ASSETS.md)（素材を使って描いた作品にクレジットは不要です）

---

## English summary
A starter kit for PaintTool SAI Ver.2 (Windows). Running `セットアップ.bat` **adds** five tool tabs (pens, pencils, brushes, erasers, effects; 52 tools), original brush shapes / textures / paper textures, layered PSD templates (character sheet, expression sheet, visual-novel sprite, event CG, SNS, 4-panel comic, shogi piece), and generators for daily drawing-practice sheets. Your existing SAI2 tabs and tools are kept (a backup is made). Not affiliated with SYSTEMAX, XPPen, CELSYS or Drawabox. SAI2 itself is not included. Tested with SAI2 Alpha 2026-10-19. Scripts: MIT. Images: CC BY 4.0.
