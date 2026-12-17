"""Compare Markdown notes without sending their contents off-device."""
import argparse
import hashlib
import html
import json
import re
from pathlib import Path
from urllib.parse import quote


def key(text):
    return " ".join(text.casefold().split())


def extract(path, topics):
    raw = path.read_bytes()
    rows = {topic: [] for topic in topics}
    current = None
    fence = None
    for number, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if marker:
            token, tail = marker.groups()
            if not fence:
                fence = token
            elif token.startswith(fence) and not tail.strip():
                fence = None
            continue
        if fence:
            continue
        heading = re.match(r"^ {0,3}(#{1,6})\s+(.+)$", line)
        if heading:
            title = key(heading[2])
            current = next((t for t in topics if key(t) == title), None) if len(heading[1]) == 2 else None
        elif current and line.strip():
            rows[current].append({"line": number, "text": line})
    return {"file": path.name, "sha256": hashlib.sha256(raw).hexdigest(), "sections": rows}


def compare(folder, topics):
    topics = [t.strip() for t in topics]
    if not topics or any(not t for t in topics) or len(set(map(key, topics))) != len(topics):
        raise ValueError("Choose distinct, non-empty section names")
    files = sorted(p for p in folder.glob("*.md") if p.is_file() and not p.is_symlink())
    if len(files) < 2:
        raise ValueError("Provide at least two Markdown files")
    return [extract(p, topics) for p in files]


def escape(value):
    return re.sub(r"([\\*_\[\]|~`])", r"\\\1", html.escape(value))


def render(notes, folder):
    header = ["Section", *(escape(n["file"]) for n in notes)]
    lines = ["# Evidence table", "", "| " + " | ".join(header) + " |",
             "| " + " | ".join(["---"] * len(header)) + " |"]
    for topic in notes[0]["sections"]:
        cells = [escape(topic)]
        for note in notes:
            url = quote((folder / note["file"]).as_posix(), safe="/")
            snippets = [f'[{r["line"]}]({url}?plain=1#L{r["line"]}) {escape(r["text"])}'
                        for r in note["sections"][topic]]
            cells.append("<br>".join(snippets) or "*Not recorded*")
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--topics", nargs="+", default=["Method", "Evaluation", "Limitations"])
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.folder.is_absolute() or ".." in args.folder.parts:
            raise ValueError("Run from the project root with a relative notes folder")
        notes = compare(args.folder, args.topics)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(notes, ensure_ascii=False, indent=2) if args.json else render(notes, args.folder))
