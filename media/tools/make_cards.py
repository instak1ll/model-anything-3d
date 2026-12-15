"""Create the intro and end cards for the Mavic demo video.

The logo-free cards use the CC BY 4.0 reference photograph by Hayden Soloviev
and our original typography. Run with Pillow installed.
"""
from pathlib import Path
import math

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


def intro_card() -> Image.Image:
    photo = ImageOps.fit(Image.open(PHOTO).convert("RGB"), (W, H), method=Image.LANCZOS)
    canvas = photo.convert("RGBA")

    # Darken the lower third for the caption block.
    fade = vertical_fade(W, H, 0.0, 0.90)
    black = Image.new("RGB", (W, H), (0, 0, 0))
    base = Image.composite(black, photo, fade).convert("RGBA")
    canvas = base

    d = ImageDraw.Draw(canvas)
    orange = (255, 122, 26)
    white = (248, 250, 252)

    # Small tag at top-left.
    d.rounded_rectangle((90, 84, 425, 142), radius=29, fill=(6, 8, 11, 190))
    d.text((120, 93), "REAL REFERENCE PHOTO", font=font(26, True), fill=orange)

    d.text((90, 765), "DJI MAVIC 4 PRO", font=font(108, True), fill=white, stroke_width=2, stroke_fill=(0, 0, 0, 120))
    d.text((94, 895), "A reference-based 3D reconstruction", font=font(44), fill=(224, 229, 236))
    d.text((94, 988), "Photo: Hayden Soloviev · CC BY 4.0 · Wikimedia Commons", font=font(24), fill=(185, 193, 204))

    # A thin orange rule.
    d.rectangle((90, 730, 500, 735), fill=orange)
    return canvas


def end_card() -> Image.Image:
    bg = Image.new("RGB", (W, H), (8, 10, 13))
    # Soft central glow using a blurred ellipse.
    glow = Image.new("RGB", (W, H), (8, 10, 13))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((460, 120, 1480, 820), fill=(29, 36, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    canvas = glow.convert("RGBA")
    d = ImageDraw.Draw(canvas)
    orange = (255, 122, 26)
    white = (244, 247, 251)
    muted = (169, 178, 190)

    d.text((960, 300), "MODEL-ANYTHING-3D", font=font(30, True), fill=orange, anchor="mm")
    d.text((960, 430), "Any object. Real references.", font=font(78, True), fill=white, anchor="mm")
    d.text((960, 540), "A 3D package in Blender.", font=font(78, True), fill=white, anchor="mm")
    d.text((960, 660), "Blender  ·  GLB  ·  renders  ·  viewer", font=font(36), fill=muted, anchor="mm")
    d.rounded_rectangle((620, 760, 1300, 838), radius=39, fill=(18, 22, 28), outline=(255, 122, 26), width=2)
    d.text((960, 799), "github.com/instak1ll/model-anything-3d", font=font(34, True), fill=(255, 170, 110), anchor="mm")
    d.text((960, 990), "Reference photo: Hayden Soloviev · CC BY 4.0", font=font(22), fill=(128, 136, 146), anchor="mm")
    return canvas


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    intro = intro_card()
    end = end_card()
    intro.convert("RGB").save(WORK / "intro.png")
    end.convert("RGB").save(WORK / "end.png")
    print("cards:", WORK / "intro.png", WORK / "end.png")


if __name__ == "__main__":
    main()
