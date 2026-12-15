"""Tarjetas de entrada y salida de la demo del Mavic, en español."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

REPO = Path(__file__).resolve().parents[2]
PHOTO = REPO / "examples" / "mavic-4-pro" / "sources" / "reference-photo-hayden.jpg"
WORK = REPO / "media" / "_work"
W, H = 1920, 1080


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = [
        Path(r"C:\Windows\Fonts") / ("segoeuib.ttf" if bold else "segoeui.ttf"),
        Path(r"C:\Windows\Fonts") / ("seguisb.ttf" if bold else "segoeui.ttf"),
        Path("/System/Library/Fonts/Supplemental") / ("Arial Bold.ttf" if bold else "Arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def vertical_fade(width: int, height: int, top: float, bottom: float) -> Image.Image:
    mask = Image.new("L", (1, height))
    pixels = mask.load()
    for y in range(height):
        pixels[0, y] = int(255 * (top + (bottom - top) * y / max(1, height - 1)))
    return mask.resize((width, height))


def pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, fnt: ImageFont.FreeTypeFont) -> None:
    pad_x, pad_y = 30, 18
    box = draw.textbbox((0, 0), text, font=fnt)
    width = box[2] - box[0] + pad_x * 2
    height = box[3] - box[1] + pad_y * 2
    draw.rounded_rectangle((x, y, x + width, y + height), radius=height // 2, fill=(6, 8, 11, 190))
    draw.text((x + pad_x, y + pad_y - 2), text, font=fnt, fill=(255, 122, 26))


def intro_card() -> Image.Image:
    photo = ImageOps.fit(Image.open(PHOTO).convert("RGB"), (W, H), method=Image.LANCZOS)
    fade = vertical_fade(W, H, 0.0, 0.90)
    base = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), photo, fade).convert("RGBA")
    draw = ImageDraw.Draw(base)
    orange = (255, 122, 26)
    white = (248, 250, 252)

    pill(draw, 90, 84, "FOTOGRAFÍA REAL DE REFERENCIA", font(26, True))
    draw.text((90, 765), "DJI MAVIC 4 PRO", font=font(108, True), fill=white, stroke_width=2, stroke_fill=(0, 0, 0, 120))
    draw.text((94, 895), "Una reconstrucción 3D basada en referencias", font=font(42), fill=(224, 229, 236))
    draw.text((94, 988), "Foto: Hayden Soloviev · CC BY 4.0 · Wikimedia Commons", font=font(24), fill=(185, 193, 204))
    draw.rectangle((90, 730, 500, 735), fill=orange)
    return base


def end_card() -> Image.Image:
    glow = Image.new("RGB", (W, H), (8, 10, 13))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((460, 120, 1480, 820), fill=(29, 36, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    canvas = glow.convert("RGBA")
    draw = ImageDraw.Draw(canvas)
    orange = (255, 122, 26)
    white = (244, 247, 251)
    muted = (169, 178, 190)

    draw.text((960, 300), "MODEL-ANYTHING-3D", font=font(30, True), fill=orange, anchor="mm")
    draw.text((960, 430), "Cualquier objeto. Referencias reales.", font=font(64, True), fill=white, anchor="mm")
    draw.text((960, 535), "Un paquete 3D en Blender.", font=font(64, True), fill=white, anchor="mm")
    draw.text((960, 660), "Blender  ·  GLB  ·  renders  ·  visor", font=font(36), fill=muted, anchor="mm")
    draw.rounded_rectangle((620, 760, 1300, 838), radius=39, fill=(18, 22, 28), outline=(255, 122, 26), width=2)
    draw.text((960, 799), "github.com/instak1ll/model-anything-3d", font=font(34, True), fill=(255, 170, 110), anchor="mm")
    draw.text((960, 990), "Foto de referencia: Hayden Soloviev · CC BY 4.0", font=font(22), fill=(128, 136, 146), anchor="mm")
    return canvas


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    intro_card().convert("RGB").save(WORK / "intro_es.png")
    end_card().convert("RGB").save(WORK / "end_es.png")
    print("tarjetas:", WORK / "intro_es.png", WORK / "end_es.png")


if __name__ == "__main__":
    main()
