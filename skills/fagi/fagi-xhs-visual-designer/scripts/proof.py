"""Render local phone-width proofs without modifying originals."""
import sys
from pathlib import Path
from PIL import Image, ImageOps

def proof(target, files):
    if not files or Path(target).exists():
        raise ValueError('提供图片和新的校样路径')
    samples = []
    for path in files:
        with Image.open(path) as image:
            im = ImageOps.exif_transpose(image).convert('RGB')
            im.thumbnail((360, 1440), Image.Resampling.LANCZOS)
            samples.append(im)
    cols = min(3, len(samples))
    heights = [max(im.height for im in samples[i:i+cols])
               for i in range(0, len(samples), cols)]
    page = Image.new('RGB', (cols*376+16, sum(heights)+16*(len(heights)+1)), '#e3e2df')
    y = 16
    for row, height in enumerate(heights):
        for col, im in enumerate(samples[row*cols:(row+1)*cols]):
            page.paste(im, (16+col*376, y))
        y += height+16
    with open(target, 'xb') as stream:
        page.save(stream, 'JPEG', quality=94)

if __name__ == '__main__':
    proof(sys.argv[1], sys.argv[2:])
