"""为每个表情包组生成静态缩略图：<组目录>/thumb/<同名文件>
动图取最后一帧（通常是完整姿势），等比缩放进 240x240 透明画布；静态图同样处理。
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
        # 等比缩放后居中放进 240x240 透明画布（非正方形的图不会被压扁）
        frame = im.convert('RGBA')
        frame.thumbnail((SIZE, SIZE), Image.LANCZOS)
        canvas = Image.new('RGBA', (SIZE, SIZE), (0, 0, 0, 0))
        canvas.paste(frame, ((SIZE - frame.width) // 2, (SIZE - frame.height) // 2))
        frame = canvas
        out = os.path.join(out_dir, name)
        if name.lower().endswith('.png'):
            frame.quantize(256, method=Image.Quantize.FASTOCTREE).save(out, optimize=True)
        else:
            frame.save(out, 'WEBP', quality=85, method=6)
    print(group, 'done')
