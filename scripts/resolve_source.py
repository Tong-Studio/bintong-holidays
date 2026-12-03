"""Resolve only the upstream stable release; save an exact, reproducible pin."""
import json
import re
import urllib.request
from pathlib import Path


def resolve(requirements):
    with urllib.request.urlopen("https://pypi.org/pypi/holidays/json", timeout=30) as response:
        data = json.load(response)
    version = data["info"]["version"]
    if not re.fullmatch(r"\d+(\.\d+)+", version) or all(f.get("yanked") for f in data["releases"][version]):
        raise SystemExit("Latest release is not a stable, usable version")

    current = requirements.read_bytes()
    updated, count = re.subn(rb"^holidays==[^\s#]+", f"holidays=={version}".encode(), current, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit("Expected exactly one holidays pin in requirements.txt")
    if updated != current:
        requirements.write_bytes(updated)
    print(f"Resolved holidays {version}")


if __name__ == "__main__":
    resolve(Path("requirements.txt"))
