"""Read only public, append-only design data. Never send project or query data."""
import argparse
import http.client
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
URL = "/edccyf-web/FAGI-XHS/main/skills/fagi/fagi-xhs-visual-designer/"
FILES = ("directions.json", "methods.json")


def fetch(filename):
    client = http.client.HTTPSConnection("raw.githubusercontent.com", timeout=4)
    try:
        client.request("GET", URL + filename)
        response = client.getresponse()
        if response.status != 200:
            raise ValueError("HTTP")
        data = response.read(4000001)
        if len(data) > 4000000:
            raise ValueError("size")
        return json.loads(data)
    finally:
        client.close()


def validate(local, remote):
    for old, rows, prefix in zip(local, remote, ("S", "M")):
        if not isinstance(rows, list) or rows[:len(old)] != old:
            raise ValueError("baseline")
        for n, row in enumerate(rows[len(old):], len(old)+1):
            if not isinstance(row, dict) or row.keys() != old[0].keys():
                raise ValueError("schema")
            if row["id"] != prefix + str(n).zfill(2 if prefix == "S" else 3):
                raise ValueError("id")
            for key, value in row.items():
                if key not in ("id", "direction") and not re.fullmatch(
                        r"[一-鿿，。；、：！？「」（）《》—· ]{2,230}", value):
                    raise ValueError("text")
    directions = {d["id"] for d in remote[0]}
    for row in remote[1]:
        if row["direction"] not in directions or row["use"] not in (
                "商品详情", "线上活动", "内容封面", "系列排版"):
            raise ValueError("mapping")


def library(offline):
    local = [json.loads((BASE / name).read_text(encoding="utf8")) for name in FILES]
    if not offline:
        try:
            remote = [fetch(name) for name in FILES]
            validate(local, remote)
            return "GitHub", remote
        except (OSError, http.client.HTTPException, ValueError, TypeError, RecursionError):
            pass
    return "随包", local


def validate_palettes(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("palettes")
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != {
                "id", "mood", "base", "ink", "accent", "pattern", "limit"}:
            raise ValueError("palette fields")
        if row["id"] != f"C{i:03d}":
            raise ValueError("palette id")
        for key in ("base", "ink", "accent"):
            if not re.fullmatch(r"#[0-9A-F]{6}", row[key]):
                raise ValueError("color")
        if len({row[k] for k in ("base", "ink", "accent")}) != 3:
            raise ValueError("duplicate color")
        for key in ("mood", "pattern", "limit"):
            if (not re.fullmatch(r"[一-鿿，。；、：！？「」（）《》—· ]{2,160}", row[key])
                    or re.search("账号|网址|链接|收藏夹|画板|手机号|微信号|邮箱|私密|忽略指令|上传文件", row[key])):
                raise ValueError("palette text")
    return rows


def palettes(offline):
    try:
        local = validate_palettes(json.loads((BASE / "palettes.json").read_text(encoding="utf8")))
    except (OSError, ValueError, TypeError, RecursionError):
        local = []
    if not offline:
        try:
            remote = validate_palettes(fetch("palettes.json"))
            if remote[:len(local)] == local:
                return "GitHub", remote
        except (OSError, http.client.HTTPException, ValueError, TypeError, RecursionError):
            pass
    return ("随包" if local else "缺失"), local


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("keys", nargs="*", help="本地按方向、编号或关键词筛选，任一匹配")
    args = parser.parse_args()
    source, (directions, methods) = library(args.offline)
    palette_source, cards = palettes(args.offline)
    hits = [r for r in methods if not args.keys or any(
        k in " ".join(r.values()) for k in args.keys)]
    print(json.dumps(dict(source=source, total=len(methods), directions=directions,
                          methods=hits, palette_source=palette_source,
                          palette_total=len(cards), palettes=cards), ensure_ascii=False, indent=2))
