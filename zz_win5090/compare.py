"""compare.py <movies> <folder with pictures> <ending>: a program's picture of each movie against its picture of the PNG (and against the PNG itself, over black)."""
import glob, os, sys
sys.path.insert(0, r"D:\AITEMP\bae-own\py")
from PIL import Image, ImageChops, ImageStat
movies, shots, ending = sys.argv[1:4]
def seen(path):
    im = Image.open(path); im = im.convert("RGBA") if im.mode != "RGBA" else im; r, g, b, a = im.split(); return im, Image.merge("RGB", [ImageChops.multiply(c, a) for c in (r, g, b)]), a
def apart(x, y):
    d = ImageChops.difference(x, y); s = ImageStat.Stat(d); return sum(s.mean) / len(s.mean), max(e[1] for e in (s.extrema))
for m in sorted(glob.glob(os.path.join(movies, "*.mov"))):
    n = os.path.basename(m)[:-4]; shot = os.path.join(shots, n + ending); ref = "png-straight_0005" if n.endswith(("straight", "premultiplied")) else "png-background_0005"
    if not os.path.exists(shot): print(f"{n:26} NO PICTURE"); continue
    im, over, alpha = seen(shot); own = os.path.join(shots, ref + ending); line = f"{n:26} {im.size} {Image.open(shot).mode}"
    if os.path.exists(own):
        r, _, ra = seen(own); mean, most = apart(im.convert("RGB"), r.convert("RGB")); am, ax = apart(alpha, ra); line += f" | against its picture of the PNG: mean {mean:.2f}, most {most}; alpha mean {am:.3f}, most {ax}"
    p, pover, pa = seen(os.path.join(movies, ref + ".png")); mean, most = apart(im.convert("RGB"), pover); line += f" | against the PNG over black: mean {mean:.2f}, most {most}"
    print(line)
