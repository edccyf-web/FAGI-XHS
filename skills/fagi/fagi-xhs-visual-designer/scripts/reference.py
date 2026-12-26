"""Lock local visual inputs before composition. No network, path storage or uploads."""
import argparse
import hashlib
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]


def identify(kind, value):
    if kind == "private-web":
        # Only the operator's private local resolver supplies this opaque digest.
        if not re.fullmatch("[0-9a-f]{64}", value):
            raise ValueError("需要本地映射校验值")
        return value
    if kind == "original":
        if not re.fullmatch("S[0-9]{2,4}", value):
            raise ValueError("方向编号无效")
        path = BASE / "originals" / (value + ".jpg")
    else:
        path = Path(value)
    from PIL import Image
    with Image.open(path) as image:
        image.load()
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(phase, lock, kind, reference, files):
    digest = identify(kind, reference)
    record = dict(kind=kind, digest=digest)
    if phase == "before":
        if files:
            raise ValueError("先确认对标，再制作成品")
        with lock.open("x", encoding="utf8") as stream:
            json.dump(record, stream)
        return "对标已锁定，仍须实际看图"
    if json.loads(lock.read_text(encoding="utf8")) != record:
        raise ValueError("对标发生变化，须重新看图、试排和校样")
    if not files:
        raise ValueError("缺少成品")
    for file in files:
        if identify("file", file) == digest:
            raise ValueError("不能将对标直接作为成品")
    return "对标标识一致，仍须并排目检原图和成品"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("phase", choices=("before", "after"))
    p.add_argument("lock", type=Path)
    p.add_argument("kind", choices=("original", "file", "private-web"))
    p.add_argument("reference")
    p.add_argument("files", nargs="*")
    args = p.parse_args()
    print(run(**vars(args)))
