from PIL import Image
import sys
src, dst, factor = sys.argv[1], sys.argv[2], float(sys.argv[3] if len(sys.argv) > 3 else 0.45)
im = Image.open(src).convert('RGBA')
r, g, b, a = im.split()
a = a.point(lambda v: v if v >= 250 else int(v * factor))
soft = Image.merge('RGBA', (r, g, b, a))
bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
out = Image.alpha_composite(bg, soft).convert('RGB')
out.save(dst)
print('soft', dst, 'factor', factor)
