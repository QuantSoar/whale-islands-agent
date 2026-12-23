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
    games = [read(f"level{i:02}.html") for i in range(1, 13)]
    # Level 9 reuses the actual flight, radio and packet checks from level 8.
    prev = games[7]
    def excerpt(begin, end):
        start = prev.index("\n" + begin) + 1
        return prev[start:prev.index(end, start)]
    core = (excerpt("const tau=", "const sky=$('sky')") +
            excerpt("const standard=", "function makeBody(") +
            excerpt("function problem(", "function actOnce("))
    games[8] = games[8].replace("/*PREVIOUS_ENGINE*/", core)
    # Share the real buoy handlers, validator and flight engine with the next lesson.
    tools = games[8]
    scan = tools[tools.index("function specs(form)"):tools.index("const argCases=")]
    scan += tools[tools.index("function world(island,frequency)"):tools.index("function newRun(")]
    games[9] = games[9].replace("/*CORE10*/",core + scan).replace("/*PLANNER10*/", read("planner10.js"))
    games[10] = (games[10].replace("/*CORE10*/", core + scan)
                 .replace("/*PLANNER10*/", read("planner10.js"))
                 .replace("/*MEMORY11*/", read("memory11.js")))
    manuals = json.loads((SRC / "manuals.json").read_text("utf-8-sig"))
    assert len(manuals) == len(games) and all(len(x)==4 for x in manuals)
    games[11] = (games[11].replace("/*CORE10*/",core+scan)
                 .replace("/*PLANNER10*/",read("planner10.js"))
                 .replace("/*RAG12*/",read("rag12.js"))
                 .replace("/*HELP12*/",json.dumps(manuals[11],ensure_ascii=False)))
    encoded = json.dumps(games, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    # The integrated trial uses the same local execution engines as the lessons.
    memory, rag = read("memory11.js"), read("rag12.js")
    finale = (read("finale.html").replace("/*ENGINES*/", core + scan + excerpt("function makeBody(", "async function callModel("))
              .replace("/*PLANNER10*/", read("planner10.js"))
              .replace("/*LOOKUP*/", memory[memory.index("function lookup11("):memory.index("function upsert11(")])
              .replace("/*RAG12*/", rag[:rag.index("const make12=")]))
    relay = json.loads(read("relay-sample.json"))
    assert len(relay) == 4
    extra = (read("expedition.js")
             .replace("/*FINAL_TEMPLATE*/", json.dumps(finale, ensure_ascii=False).replace("<", r"\u003c"))
             .replace("/*RELAY_DATA*/", read("relay-sample.json").strip().replace("<", r"\u003c")))
    html = read("shell.html").replace("%%STYLE%%", read("style.css"))
    html = html.replace("%%APP%%", read("hub.js").replace("/*MANUALS*/",json.dumps(manuals,ensure_ascii=False)) + "\n" + extra + "\n").replace("%%GAMES%%", encoded)
    if html.count("</script>") != 1:
        raise ValueError("Unexpected script ending in the outer page")
    return html.replace("\n", "\r\n").encode("utf-8")


if __name__ == "__main__":
    result = render()
    if "--check" in sys.argv:
        if result != TARGET.read_bytes():
            raise SystemExit("The shipped HTML differs from the source. Run python build.py")
        print("OK: all twelve levels match the shipped website")
    else:
        TARGET.write_bytes(result)
        print(TARGET)



