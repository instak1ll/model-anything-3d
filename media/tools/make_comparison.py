"""Two-up reference photograph and 3D reconstruction card for the README."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

REPO = Path(__file__).resolve().parents[2]
PHOTO = REPO / "examples" / "mavic-4-pro" / "sources" / "reference-photo-hayden.jpg"
MODEL = REPO / "examples" / "mavic-4-pro" / "renders" / "final_3q_white.png"
OUT = REPO / "media" / "reference-vs-model.jpg"

W, H = 2560, 860
HEADER = 110
PANEL_W = W // 2
PANEL_H = H - HEADER


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for path in [
        Path(r"C:\Windows\Fonts") / ("segoeuib.ttf" if bold else "segoeui.ttf"),
        Path("/System/Library/Fonts/Supplemental") / ("Arial Bold.ttf" if bold else "Arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
    ]:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def pill(draw: ImageDraw.ImageDraw, xy, text, fnt, pad=18):
    x, y = xy
    box = draw.textbbox((0, 0), text, font=fnt)
    w = box[2] - box[0] + pad * 2
    h = box[3] - box[1] + pad * 2
    draw.rounded_rectangle((x, y, x + w, y + h), radius=h // 2, fill=(8, 10, 13))
    draw.text((x + pad, y + pad - 2), text, font=fnt, fill=(255, 255, 255))
    return w, h


canvas = Image.new("RGB", (W, H), (8, 10, 13))
d = ImageDraw.Draw(canvas)
d.text((40, 32), "REFERENCE PHOTO", font=font(34, True), fill=(255, 122, 26))
d.text((PANEL_W + 40, 32), "3D RECONSTRUCTION", font=font(34, True), fill=(255, 122, 26))
d.text((W - 40, 44), "DJI Mavic 4 Pro  ·  Blender 5.2  ·  Cycles", font=font(24), fill=(160, 168, 180), anchor="ra")

# Left: the CC BY 4.0 photograph.
photo = Image.open(PHOTO).convert("RGB")
photo = ImageOps.fit(photo, (PANEL_W, PANEL_H), method=Image.LANCZOS)
canvas.paste(photo, (0, HEADER))
d = ImageDraw.Draw(canvas)
d.text((40, H - 52), "Photo: Hayden Soloviev  ·  CC BY 4.0  ·  Wikimedia Commons", font=font(22), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))

# Right: our 4:3 render, letterboxed on white.
right = Image.new("RGB", (PANEL_W, PANEL_H), (255, 255, 255))
render = Image.open(MODEL).convert("RGB")
render.thumbnail((PANEL_W, PANEL_H), Image.LANCZOS)
right.paste(render, ((PANEL_W - render.width) // 2, (PANEL_H - render.height) // 2))
canvas.paste(right, (PANEL_W, HEADER))
d = ImageDraw.Draw(canvas)
d.text((PANEL_W + 40, H - 52), "Model: instak1ll  ·  CC BY 4.0", font=font(22), fill=(31, 41, 55))
d.rectangle((PANEL_W - 2, HEADER, PANEL_W + 2, H), fill=(8, 10, 13))

OUT.parent.mkdir(parents=True, exist_ok=True)
canvas.save(OUT, quality=92)
print("comparison:", OUT, canvas.size)
