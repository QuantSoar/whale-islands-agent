"""Rebuild the complete offline website from the editable source files."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
TARGET = ROOT / "鲸灯群岛.html"


def read(name):
    return (SRC / name).read_text(encoding="utf-8")


def render():
    games = [read(f"level{i:02}.html") for i in range(1, 9)]
    encoded = json.dumps(games, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    html = read("shell.html").replace("%%STYLE%%", read("style.css"))
    html = html.replace("%%APP%%", read("hub.js")).replace("%%GAMES%%", encoded)
    if html.count("</script>") != 1:
        raise ValueError("Unexpected script ending in the outer page")
    return html.replace("\n", "\r\n").encode("utf-8")


if __name__ == "__main__":
    result = render()
    if "--check" in sys.argv:
        if result != TARGET.read_bytes():
            raise SystemExit("The shipped HTML differs from the source. Run python build.py")
        print("OK: all eight levels match the shipped website")
    else:
        TARGET.write_bytes(result)
        print(TARGET)

