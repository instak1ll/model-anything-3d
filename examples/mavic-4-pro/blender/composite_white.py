from PIL import Image
import sys, os

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
alpha = im.getchannel('A')
hist = alpha.histogram()
transparent = hist[0]
opaque = hist[255]
semi = sum(hist[1:255])
bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
out = Image.alpha_composite(bg, im).convert('RGB')
out.save(dst)
print('composited', dst, 'size', out.size, 'transparent', transparent, 'semi', semi, 'opaque', opaque)
