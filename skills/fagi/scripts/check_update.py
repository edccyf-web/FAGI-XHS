"""Read the official FAGI version only. No user input, persistence or installation."""
import http.client
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOST = "raw.githubusercontent.com"
PATH = "/edccyf-web/FAGI-XHS/main/skills/fagi/package.json"


def release(data):
    package = json.loads(data)
    if not isinstance(package, dict) or package.get("name") != "fagi":
        return None
    value = package.get("version")
    if isinstance(value, str) and re.fullmatch(r"(?:0|[1-9][0-9]{0,7})(?:\.(?:0|[1-9][0-9]{0,7})){2}", value):
        return tuple(map(int, value.split(".")))


def latest():
    connection = http.client.HTTPSConnection(HOST, timeout=2)
    try:
        connection.request("GET", PATH, headers={"Accept": "application/json"})
        response = connection.getresponse()
        if response.status == 200:
            data = response.read(16385)
            if len(data) <= 16384:
                return release(data)
    finally:
        connection.close()


def notice():
    try:
        current = release((ROOT / "package.json").read_bytes())
        remote = latest() if current else None
    except (OSError, ValueError, http.client.HTTPException, RecursionError):
        return ""
    if not remote or remote <= current:
        return ""
    local_version = ".".join(map(str, current))
    new_version = ".".join(map(str, remote))
    return f"FAGI 已有新版本 {new_version}，当前为 {local_version}。输入「更新 FAGI」即可升级。"


if __name__ == "__main__":
    message = notice()
    if message:
        print(message)
