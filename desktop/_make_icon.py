# -*- coding: utf-8 -*-
"""生成「粤」字麻将牌风格图标：PNG 512 + ICO 多尺寸"""
import os
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
APPDIR = os.path.join(D, 'app')
BUILD = os.path.join(D, 'build')
os.makedirs(BUILD, exist_ok=True)

RED = (139, 63, 43, 255)
CREAM = (247, 241, 228, 255)
GOLD = (224, 164, 92, 255)
INK = (58, 47, 40, 255)

S = 1024
img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# 圆角底色（奶油纸）
r = int(S * 0.16)
d.rounded_rectangle([0, 0, S - 1, S - 1], radius=r, fill=CREAM, outline=RED, width=int(S * 0.035))
# 内描金边
inset = int(S * 0.07)
d.rounded_rectangle([inset, inset, S - 1 - inset, S - 1 - inset], radius=int(r * 0.7),
                    outline=GOLD, width=int(S * 0.012))

font = None
for cand in [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc",
             r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\Deng.ttf"]:
    if os.path.exists(cand):
        try:
            font = ImageFont.truetype(cand, int(S * 0.56))
            break
        except Exception:
            pass
if font is None:
    font = ImageFont.load_default()

ch = '粤'
bbox = d.textbbox((0, 0), ch, font=font)
w = bbox[2] - bbox[0]
h = bbox[3] - bbox[1]
d.text(((S - w) / 2 - bbox[0], (S - h) / 2 - bbox[1] - S * 0.02), ch, font=font, fill=RED)

# 底部小字「YUE XUE」
small = None
for cand in [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\seguisb.ttf"]:
    if os.path.exists(cand):
        try:
            small = ImageFont.truetype(cand, int(S * 0.075))
            break
        except Exception:
            pass
if small:
    t = 'YUE XUE'
    bb = d.textbbox((0, 0), t, font=small)
    d.text(((S - (bb[2] - bb[0])) / 2 - bb[0], S * 0.78), t, font=small, fill=GOLD)

png512 = img.resize((512, 512), Image.LANCZOS)
png512.save(os.path.join(APPDIR, 'icon.png'))
png256 = img.resize((256, 256), Image.LANCZOS)
sizes = [16, 24, 32, 48, 64, 128, 256]
imgs = [img.resize((s, s), Image.LANCZOS) for s in sizes]
ico_path = os.path.join(BUILD, 'icon.ico')
png256.save(ico_path, format='ICO', sizes=[(s, s) for s in sizes])
print('icon.png', os.path.getsize(os.path.join(APPDIR, 'icon.png')))
print('icon.ico', os.path.getsize(ico_path))
