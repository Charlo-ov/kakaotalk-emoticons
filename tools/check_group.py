"""检查新增表情包组是否完整、格式正确（不依赖第三方库）。
用法：python3 tools/check_group.py choonsik      检查 groups.json + 指定组
      python3 tools/check_group.py               检查 groups.json + 其中登记的所有组
全部通过输出 OK 并以 0 退出；有错误逐条列出并以 1 退出。
"""
import json, os, re, sys

BUILTIN = {'hello-kakao-friends', 'hello-niniz', 'kakao-friends-classic'}
IMG_EXT = ('.webp', '.png', '.gif')
errors, warnings = [], []


def load_json(path):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        errors.append(f'{path} 不存在')
    except json.JSONDecodeError as e:
        errors.append(f'{path} 不是合法 JSON：{e}')


groups = load_json('groups.json')
entries = {}
if groups is not None:
    if not isinstance(groups, list):
        errors.append('groups.json 必须是数组 [...]')
        groups = []
    for g in groups:
        gid = g.get('id') if isinstance(g, dict) else None
        if not gid:
            errors.append(f'groups.json 有一项缺少 id：{g}')
            continue
        if gid in BUILTIN:
            errors.append(f'groups.json 不能登记默认组 {gid}')
        if gid in entries:
            errors.append(f'groups.json 里 id 重复：{gid}')
        entries[gid] = g

for gid in (sys.argv[1:] or list(entries)):
    tag = f'[{gid}]'
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', gid):
        errors.append(f'{tag} 组 id 只能用小写英文、数字、连字符')
    if not os.path.isdir(gid):
        errors.append(f'{tag} 文件夹不存在')
        continue
    entry = entries.get(gid)
    if not entry:
        errors.append(f'{tag} 没有在 groups.json 里登记')
    meta = load_json(os.path.join(gid, 'stickers_meta.json'))
    if not isinstance(meta, list):
        if meta is not None:
            errors.append(f'{tag} stickers_meta.json 必须是数组 [...]')
        continue
    files_on_disk = {n for n in os.listdir(gid) if n.lower().endswith(IMG_EXT)}
    seen = set()
    for i, item in enumerate(meta, 1):
        name = item.get('file', '') if isinstance(item, dict) else ''
        where = f'{tag} 第 {i} 项（{name or "无文件名"}）'
        if not name:
            errors.append(f'{where} 缺少 file')
            continue
        if name in seen:
            errors.append(f'{where} 文件名重复')
        seen.add(name)
        if re.search(r'[\s/?#%"\\]', name):
            errors.append(f'{where} 文件名不能有空格或 / ? # % " \\')
        if name not in files_on_disk:
            errors.append(f'{where} 图片文件不存在（文件名要一字不差）')
        elif os.path.getsize(os.path.join(gid, name)) > 1024 * 1024:
            warnings.append(f'{where} 超过 1MB，加载会比较慢')
        if not os.path.isfile(os.path.join(gid, 'thumb', name)):
            errors.append(f'{where} 缺少缩略图 thumb/{name}（运行 tools/make_thumbs.py）')
        for key in ('visual', 'meaning'):
            if not str(item.get(key, '')).strip():
                errors.append(f'{where} 缺少 {key}')
    for name in sorted(files_on_disk - seen):
        errors.append(f'{tag} 图片 {name} 没有写进 stickers_meta.json')
    if entry:
        if entry.get('cover') not in seen:
            errors.append(f'{tag} groups.json 的 cover 不是本组里的文件名')
        if not entry.get('name'):
            errors.append(f'{tag} groups.json 缺少 name')
        cast = entry.get('cast', [])
        if not isinstance(cast, list) or any(not (isinstance(c, list) and len(c) == 2) for c in cast):
            errors.append(f'{tag} cast 格式应为 [["叫法", "本名"], ...]')
            cast = []
        words = [c[0] for c in cast]
        visuals = ' '.join(str(m.get('visual', '')) for m in meta if isinstance(m, dict))
        for w in words:
            if w not in visuals:
                warnings.append(f'{tag} cast 叫法“{w}”没有出现在任何 visual 里')
            for other in words:
                if w != other and w in other:
                    warnings.append(f'{tag} cast 叫法“{w}”包含在“{other}”里，会把“{other}”也认成“{w}”的角色')

for w in warnings:
    print('提醒：', w)
for e in errors:
    print('错误：', e)
print('OK' if not errors else f'共 {len(errors)} 个错误')
sys.exit(1 if errors else 0)
