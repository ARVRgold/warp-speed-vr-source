"""Contact sheets for looking at the art: python sheet.py OUT.png COLUMNS file.png ..."""
import sys
from PIL import Image
def sheet(files, cols, out, bg=(58, 54, 56), gap=10, scale=1.0):
    ims = [Image.open(x).convert('RGBA') if not isinstance(x, Image.Image) else x.convert('RGBA') for x in files]
    if scale != 1: ims = [i.resize((int(i.width * scale), int(i.height * scale)), Image.LANCZOS) for i in ims]
    w, h = max(i.width for i in ims), max(i.height for i in ims); rows = -(-len(ims) // cols)
    s = Image.new('RGB', (cols * (w + gap) + gap, rows * (h + gap) + gap), bg)
    for n, i in enumerate(ims): s.paste(i, (gap + n % cols * (w + gap), gap + n // cols * (h + gap)), i)
    s.save(out)
if __name__ == '__main__': sheet(sys.argv[3:], int(sys.argv[2]), sys.argv[1])
