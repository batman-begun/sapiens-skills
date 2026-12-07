"""Compose the promotional card from the Blender render using Pillow."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path(__file__).resolve().parent
base = Image.new("RGB", (1280, 640), "#07101b")
with Image.open(OUT / "klein-diorama.jpg") as render:
    model = ImageOps.contain(render, (760, 600), Image.Resampling.LANCZOS)
base.paste(model, (1280 - model.width, (640 - model.height) // 2))
fade = Image.new("RGBA", base.size)
paint = ImageDraw.Draw(fade)
for x in range(520, 710):
    alpha = round(255 * (710 - x) / 190)
    paint.line((x, 0, x, 639), fill=(7, 16, 27, alpha))
base = Image.alpha_composite(base.convert("RGBA"), fade).convert("RGB")
draw = ImageDraw.Draw(base)


def line(text, xy, size, color, face="DejaVuSans.ttf"):
    font = ImageFont.truetype(face, size)
    draw.text(xy, text, fill=color, font=font, anchor="lt")


line("SAPIENS / SKILLS     002", (62, 64), 21, "#69e6c3", "DejaVuSansMono.ttf")
line("Klein", (57, 143), 94, "#f3f5f1", "DejaVuSans-Bold.ttf")
line("Explorer", (57, 239), 88, "#f3f5f1", "DejaVuSans-Bold.ttf")
line("Give the question a second pass.", (64, 362), 24, "#b9cbda")
draw.line((64, 431, 435, 431), fill="#314256", width=2)
for y, color, label in ((461, "#ff9e55", "First idea"),
                        (500, "#69e6c3", "Reframe"),
                        (539, "#ecf5f4", "Compare on evidence")):
    draw.ellipse((65, y + 3, 77, y + 15), fill=color)
    line(label, (93, y), 20, color)
base.save(OUT / "klein-card.jpg", quality=91, optimize=True)
