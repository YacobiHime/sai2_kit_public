# -*- coding: utf-8 -*-
"""SAI2 にこのキットのツール（タブ）と素材を追加します。今あるタブやツールは消しません。

使い方: python install_tools.py <SAI2の設定フォルダ> [--keys]
  <SAI2の設定フォルダ> 例: C:\\Users\\あなた\\Documents\\SYSTEMAX Software Development\\SAIv2\\settings
  --keys  追加したタブに P/N/B/E のキーを割り当て、同じキーを使っている既存ツールのキーを外す
何度実行しても大丈夫です（2回目以降は前回追加した分を更新します）。
"""
import json, re, shutil, sys, datetime
from pathlib import Path

KIT = Path(__file__).resolve().parent
KEYS = {'P': 80, 'N': 78, 'B': 66, 'E': 69}

def read(p): return p.read_text(encoding='utf-8', errors='replace')
def write(p, s): p.write_text(s, encoding='utf-8', newline='')

def section(lines, start):
    i = lines.index('.', start); j = lines.index('.', i + 1); return i, j

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    use_keys = '--keys' in sys.argv
    if not args: print(__doc__); sys.exit(1)
    settings = Path(args[0]); nrm = settings / 'custool' / 'nrm'
    if not (nrm / '_0.saitset').exists():
        print('SAI2 の設定が見つかりません。SAI2 を一度起動して閉じてから、もう一度実行してください。'); sys.exit(1)
    spec = json.loads((KIT / 'sai2-tools' / 'tabs.json').read_text(encoding='utf-8'))

    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    bk = settings.parent / f'backup_sai2_kit_{stamp}'
    k = 2
    while bk.exists(): bk = settings.parent / f'backup_sai2_kit_{stamp}_{k}'; k += 1
    shutil.copytree(settings / 'custool', bk / 'custool')
    print('今のツール設定をバックアップ:', bk)

    # 素材（ブラシ形状・テクスチャ・用紙質感・散布パターン）
    dest = {'brshape': 'brushfom/brshape', 'blotmap': 'brushfom/blotmap', 'brushtex': 'brushtex',
            'papertex': 'papertex', 'scatter': 'scatter'}
    n = 0
    for sub, rel in dest.items():
        src = KIT / 'sai2-materials' / sub
        if not src.exists(): continue
        (settings / rel).mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            shutil.copy2(f, settings / rel / f.name); n += 1
    print(f'素材を {n} ファイル入れました。')

    state_file = settings.parent / 'sai2_kit_public_state.json'
    state = json.loads(state_file.read_text(encoding='utf-8')) if state_file.exists() else {'tools': {}, 'tabs': {}}
    used_ids = {int(p.stem) for p in nrm.iterdir() if p.suffix in ('.saitdat', '.saitlnk') and p.stem.isdigit()}
    used_gids = {int(p.stem[1:]) for p in nrm.glob('_*.saitgrp') if p.stem[1:].isdigit()}
    def new_id(pool):
        i = max(pool | {0}) + 1; pool.add(i); return i

    # ツール
    ids = {}
    for tab in spec['tabs']:
        for slug in tab['tools']:
            tid = state['tools'].get(slug) or new_id(used_ids)   # 前回入れた分は同じ番号を使い回す
            used_ids.add(tid); ids[slug] = tid
            text = read(KIT / 'sai2-tools' / f'{slug}.saitdat')
            write(nrm / f'{tid}.saitdat', text)
    state['tools'] = ids

    # タブ（グループ）
    gids = {}
    for tab in spec['tabs']:
        gid = state['tabs'].get(tab['name']) or new_id(used_gids)
        used_gids.add(gid); gids[tab['name']] = gid
        key = KEYS.get(tab.get('key') or '', 0) if use_keys else 0
        first = (0x90000000 | ids[tab['tools'][0]]) - (1 << 32)
        lines = ['dvsbpos=D:0', f"name=U:{tab['name']}", f'vkc=I:{key}', f'csrbid0=I:{first}', 'csrbid1=I:0', 'csrbid2=I:0',
                 f'prvbid0=I:{first}', 'prvbid1=I:0', 'prvbid2=I:0', '.'] + \
                [f'{k}={ids[s]}' for k, s in enumerate(tab['tools'])] + ['.', '--EOF--', '']
        write(nrm / f'_{gid}.saitgrp', '\n'.join(lines))
    state['tabs'] = gids

    # タブの並び（_0.saitset）に追加
    p0 = nrm / '_0.saitset'; lines = read(p0).split('\n')
    i, j = section(lines, 0)
    listed = [l.split('=', 1)[1] for l in lines[i + 1:j] if '=' in l]
    entries = lines[i + 1:j]
    for gid in gids.values():
        if str(gid) not in listed: entries.append(f'{len(entries)}={gid}')
    write(p0, '\n'.join(lines[:i + 1] + entries + lines[j:]))

    # キーの衝突を外す
    if use_keys:
        taken = {KEYS[t['key']] for t in spec['tabs'] if t.get('key') in KEYS}
        mine = set(ids.values()); mine_g = set(gids.values()); cleared = []
        for p in list(nrm.glob('*.saitdat')) + list(nrm.glob('_*.saitgrp')):
            num = int(p.stem.lstrip('_')) if p.stem.lstrip('_').isdigit() else None
            if num is None or (p.suffix == '.saitdat' and num in mine) or (p.suffix == '.saitgrp' and num in mine_g): continue
            s = read(p); m = re.search(r'(?m)^vkc=I:(\d+)$', s)
            if m and int(m.group(1)) in taken:
                write(p, s[:m.start()] + 'vkc=I:0' + s[m.end():]); cleared.append(p.name)
        if cleared: print('キーが重なっていた既存のツール・タブのキーを外しました:', ', '.join(cleared))

    state_file.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding='utf-8')
    print('タブを追加しました:', '、'.join(gids))

if __name__ == '__main__':
    main()
