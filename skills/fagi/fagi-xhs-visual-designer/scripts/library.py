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


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("keys", nargs="*", help="本地按方向、编号或关键词筛选，任一匹配")
    args = parser.parse_args()
    source, (directions, methods) = library(args.offline)
    hits = [r for r in methods if not args.keys or any(
        k in " ".join(r.values()) for k in args.keys)]
    print(json.dumps(dict(source=source, total=len(methods), directions=directions,
                          methods=hits), ensure_ascii=False, indent=2))
