"""Read public placement limits. File paths and selections stay local."""
import argparse
import datetime
import http.client
import json
import re
from urllib.parse import urlsplit

from library import BASE, fetch


def valid(data):
    if (not isinstance(data, dict) or set(data) != {"revision", "entries"}
            or type(data["revision"]) is not int or data["revision"] < 1
            or not isinstance(data["entries"], dict)
            or not {"note_web", "detail_spu"} <= data["entries"].keys()):
        raise ValueError("schema")
    for key, entry in data["entries"].items():
        if not re.fullmatch("[a-z][a-z0-9_]{1,63}", key) or set(entry) != {
                "verified", "source", "required", "recommended"}:
            raise ValueError("entry")
        url = urlsplit(entry["source"])
        if url.scheme != "https" or not re.fullmatch(r"[a-z0-9-]+\.xiaohongshu\.com", url.netloc):
            raise ValueError("source")
        if datetime.date.fromisoformat(entry["verified"]) > datetime.date.today():
            raise ValueError("future")
        for group in ("required", "recommended"):
            rules = entry[group]
            if not isinstance(rules, dict):
                raise ValueError("rules")
            for field, value in rules.items():
                if field == "formats":
                    ok = isinstance(value, list) and value and all(
                        re.fullmatch("[A-Z0-9]{2,10}", item) for item in value)
                elif field in ("min_ratio", "max_ratio"):
                    ok = isinstance(value, list) and len(value) == 2 and all(
                        type(x) is int and 0 < x <= 100000 for x in value)
                else:
                    ok = field in ("min_width", "min_height", "max_width", "max_height",
                                   "max_count", "max_mb") and type(value) is int and 0 < value <= 100000
                if not ok:
                    raise ValueError(field)
            for axis in ("width", "height"):
                if rules.get("min_"+axis, 0) > rules.get("max_"+axis, 100000):
                    raise ValueError(axis)
            a, b = rules.get("min_ratio", (0, 1))
            c, d = rules.get("max_ratio", (1, 0))
            if a*d > b*c:
                raise ValueError("ratio")
    return data


def load(offline=False):
    local = valid(json.loads((BASE / "specs.json").read_text(encoding="utf8")))
    if not offline:
        try:
            remote = valid(fetch("specs.json"))
            if remote == local or remote["revision"] > local["revision"]:
                return "GitHub", remote
        except (OSError, http.client.HTTPException, ValueError, TypeError, KeyError, RecursionError):
            pass
    return "随包快照，须复核官方入口", local


def misses(rules, w, h, size, fmt, count):
    values = {"width": w, "height": h, "count": count, "mb": size / 1000000}
    errors = []
    for key, bound in rules.items():
        if key == "formats":
            if fmt not in bound:
                errors.append(key)
            continue
        op, field = key.split("_")
        delta = w*bound[1]-h*bound[0] if field == "ratio" else values[field]-bound
        if (op == "min" and delta < 0) or (op == "max" and delta > 0):
            errors.append(key)
    return errors


if __name__ == "__main__":
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("placement", nargs="?")
    parser.add_argument("files", nargs="*", type=Path)
    args = parser.parse_args()
    source, data = load(args.offline)
    entries = data["entries"]
    if args.placement and args.placement not in entries:
        parser.error("该位置尚未收录，请核对对应官方入口")
    selected = entries[args.placement] if args.placement else entries
    print(source, data["revision"], json.dumps(selected, ensure_ascii=False))
    failed = False
    if args.files:
        from PIL import Image
        for path in args.files:
            with Image.open(path) as image:
                info = (*image.size, path.stat().st_size, image.format, len(args.files))
                hard = misses(selected["required"], *info)
                soft = misses(selected["recommended"], *info)
                failed |= bool(hard)
                print(path.name, image.size, "超出已知限制", hard, "偏离建议", soft)
    raise SystemExit(int(failed))
