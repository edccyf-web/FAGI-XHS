import sys
from pathlib import Path
from PIL import Image

def check(args):
    w, h, limit, count = map(int, args[:4])
    formats = args[4].upper().split(',')
    files = [Path(x) for x in args[5:]]
    if min(w, h, limit, count) <= 0 or not 0 < len(files) <= count:
        raise ValueError('无效限制或张数不符')
    ok = True
    for file in files:
        with Image.open(file) as im:
            im.load()
            size = file.stat().st_size
            valid = (im.size == (w,h) and size <= limit and im.format in formats
                     and im.getexif().get(274,1) == 1 and getattr(im,'n_frames',1) == 1
                     and Image.registered_extensions().get(file.suffix.lower()) == im.format)
            print(file.name, im.size, im.format, size, '通过' if valid else '不通过')
            ok &= valid
    return int(not ok)

if __name__ == '__main__':
    sys.exit(check(sys.argv[1:]))
