import re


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
