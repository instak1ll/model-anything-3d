"""Build the six-view sheet from the white-background final renders."""
from pathlib import Path

from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parents[1]
RENDERS = BASE / "renders"

views = [
    ("3/4", "final_3q_white.png"),
    ("Top", "final_top_white.png"),
    ("Front", "final_front_white.png"),
    ("Side", "final_side_white.png"),
    ("Rear", "final_rear_white.png"),
    ("Bottom", "final_bottom_white.png"),
]

W, H = 620, 480
sheet = Image.new("RGB", (W * 2, H * 3), "white")
draw = ImageDraw.Draw(sheet)
for index, (label, filename) in enumerate(views):
    image = Image.open(RENDERS / filename).convert("RGB")
    image.thumbnail((W - 20, H - 40))
    x = (index % 2) * W
    y = (index // 2) * H
    sheet.paste(image, (x + (W - image.width) // 2, y + 30 + (H - 40 - image.height) // 2))
    draw.text((x + 8, y + 8), label, fill="black")

out = RENDERS / "final-six-views.jpg"
sheet.save(out, quality=92)
print(out, sheet.size)
