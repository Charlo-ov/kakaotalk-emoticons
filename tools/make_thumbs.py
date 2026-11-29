"""为每个表情包组生成静态缩略图：<组目录>/thumb/<同名文件>
动图取最后一帧（通常是完整姿势），缩放到 240px；静态图直接缩放。
用法：python3 tools/make_thumbs.py hello-kakao-friends hello-niniz ...
"""
import os, sys
from PIL import Image

SIZE = 240

for group in sys.argv[1:]:
    out_dir = os.path.join(group, 'thumb')
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(group)):
        if not name.lower().endswith(('.webp', '.png', '.gif')):
            continue
        im = Image.open(os.path.join(group, name))
        im.seek(getattr(im, 'n_frames', 1) - 1)
        frame = im.convert('RGBA').resize((SIZE, SIZE), Image.LANCZOS)
        out = os.path.join(out_dir, name)
        if name.lower().endswith('.png'):
            frame.quantize(256, method=Image.Quantize.FASTOCTREE).save(out, optimize=True)
        else:
            frame.save(out, 'WEBP', quality=85, method=6)
    print(group, 'done')
