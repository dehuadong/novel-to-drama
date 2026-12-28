import re
import json
from pathlib import Path
from functools import lru_cache


@lru_cache(maxsize=1)
def mapped_headings():
    """Verify registry-only identities against their actual file and runtime selection."""
    import sys
    root = Path(__file__).resolve().parents[1] / ".agents/skills"
    owner = root / "storyboard-director"
    sys.path.insert(0, str(owner / "scripts"))
    try:
        from production_resources import resource
    finally:
        sys.path.pop(0)
    result = {}
    for row in json.loads((owner / "references/resource-registry.json").read_bytes())["resources"]:
        if "heading" in row:
            loaded = resource(row["id"])
            path = root / row["path"]
            if (loaded["path"] != row["path"] or loaded["anchor"] != row["anchor"]
                    or not loaded["content"].partition("\n")[2].strip()
                    or loaded["content"] not in path.read_text(encoding="utf-8")):
                raise AssertionError(row)
            result.setdefault(path, []).append(row["anchor"])
    return result


def location_count(path, anchor):
    return (anchor_count(path.read_text(encoding="utf-8"), anchor)
            + mapped_headings().get(path, []).count(anchor))


def anchor_count(text, anchor):
    escaped = re.escape(anchor)
    legacy = re.findall(rf"(?m)^\s*<!--\s*{escaped}(?=\s|\||-->)", text)
    heading = re.findall(rf"(?m)^\s{{0,3}}#{{1,6}}[ \t]+{escaped}(?=$|[｜|:：\s])", text)
    return len(legacy) + len(heading)


def has_anchor(text, anchor):
    return anchor_count(text, anchor) > 0


def heading_anchors(text):
    return re.findall(r"(?m)^\s{0,3}#{1,6}[ \t]+(N2D-[A-Za-z0-9-]+)", text)


def sections_after_heading(text, prefix):
    """Return text chunks from each heading whose first token starts with prefix, to next same-level heading."""
    lines = text.splitlines(keepends=True)
    out = []
    i = 0
    while i < len(lines):
        m = re.match(r"^(#{1,6})\s+(N2D-[A-Za-z0-9-]+)", lines[i])
        if m and m.group(2).startswith(prefix):
            level = len(m.group(1))
            end = len(lines)
            for j in range(i + 1, len(lines)):
                h = re.match(r"^(#{1,6})\s", lines[j])
                if h and len(h.group(1)) <= level:
                    end = j
                    break
            out.append((m.group(2), "".join(lines[i:end])))
            i = end
        else:
            i += 1
    return out

def section_by_anchor(text, anchor):
    lines = text.splitlines(keepends=True)
    start = None
    level = 0
    escaped = re.escape(anchor)
    for i, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m and re.match(rf"{escaped}(?=$|[｜|:：\s])", m.group(2)):
            start, level = i, len(m.group(1))
            break
    if start is None:
        return ""
    end = len(lines)
    for j in range(start + 1, len(lines)):
        m = re.match(r"^(#{1,6})\s", lines[j])
        if m and len(m.group(1)) <= level:
            end = j
            break
    return "".join(lines[start:end])
