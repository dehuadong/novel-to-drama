"""Measure the actual task assembly, without truncation or silent defaults."""
import hashlib
import json
from production_state import Error, inside, _snapshot
from production_resources import task, condition, resource as read_method, index, ROOT


def parts(item, source, single, scope):
    """Use the authorized unit or explicit contiguous scene/segment spans, never guessed splits."""
    lines = source.splitlines(keepends=True)
    bounds = item.get("lines")
    if bounds is None and single and (scope in ("all", "全稿", "全片")):
        bounds = [1, len(lines)]
    if not bounds:
        raise Error("LINES_REQUIRED", item["id"])
    if (not isinstance(bounds, list) or len(bounds) != 2 or any(type(n) is not int for n in bounds)
            or not 1 <= bounds[0] <= bounds[1] <= len(lines)):
        raise Error("INVALID_UNIT_SPAN", item["id"])
    cuts = item.get("parts", [{"id": item["id"], "kind": "unit", "end": bounds[1]}])
    if not isinstance(cuts, list) or not cuts:
        raise Error("INVALID_PARTS", item["id"])
    spans, start, ids = [], bounds[0], set()
    for cut in cuts:
        if (not isinstance(cut, dict) or not isinstance(cut.get("id"), str) or not cut["id"].strip()
                or cut["id"] in ids or type(cut.get("end")) is not int
                or not start <= cut["end"] <= bounds[1]
                or cut.get("kind") not in (("scene", "segment") if len(cuts) > 1 else ("scene", "segment", "unit"))):
            raise Error("INVALID_PART", str(cut))
        ids.add(cut["id"])
        text = "".join(lines[start-1:cut["end"]])
        if not text.strip():
            raise Error("EMPTY_PART", cut["id"])
        spans.append({"id": cut["id"], "kind": cut["kind"], "lines": [start, cut["end"]], "size": len(text)})
        start = cut["end"] + 1
    if start != bounds[1] + 1:
        raise Error("INCOMPLETE_SPAN", item["id"])
    return spans


def pack(spans, shared, budget):
    if (not isinstance(budget, dict) or set(budget) != {"limit", "reserve", "output"}
            or any(type(v) is not int or v < 0 for v in budget.values())
            or not budget["limit"] or not budget["output"]):
        raise Error("BUDGET_REQUIRED", "limit, reserve, output (Unicode characters)")
    available = budget["limit"] - budget["reserve"] - budget["output"]
    batches, oversize = [], []
    for span in spans:
        if shared + span["size"] > available:
            oversize.append(span["id"])
        if not batches or batches[-1]["input"] + span["size"] > available:
            batches.append({"parts": [], "shared": shared, "input": shared})
        batch = batches[-1]
        batch["parts"].append(span["id"])
        batch["input"] += span["size"]
        batch["remaining"] = available - batch["input"]
    return {**budget, "available": available, "batches": batches, "oversize": oversize,
            "total_input": sum(b["input"] for b in batches),
            "total_output": len(batches) * budget["output"]}


def assemble(tid, context, data, state, wl, unit=None, *, bodies=None, origins=None):
    if tid == "N2D-P14-T03":
        context = {"review_target": "all", **context}
    result = task(tid, context=context, origins=origins, project_config=data, state=state,
                  decisions=state["decisions"], decision_scope={"workline": wl, "unit": unit})
    delivery = index(ROOT, "task-definitions.json", "delivery").get("N2D-TASK-DELIVERY-AUDIT")
    if not delivery or delivery.get("required_resources") != ["task-input-budget"]:
        raise Error("RESOURCE_NOT_FOUND", "task-input-budget")
    required = result["required_resources"] + delivery["required_resources"]
    result["resources"].append(read_method("task-input-budget", origins=origins))
    selected = {r["resource_id"] for r in result["conditional_resources"] if condition(r["condition"], context)}
    methods = []
    for resource in result["resources"]:
        if not resource["content"].strip():
            raise Error("EMPTY_METHOD", resource["id"])
        if bodies is not None:
            bodies.append(resource["content"])
        methods.append({"id": resource["id"], "path": resource["path"], "anchor": resource.get("anchor"),
                        "version": resource["version"], "definition": (delivery if resource["id"] == "task-input-budget" else result)["definition_version"],
                        "source": "required" if resource["id"] in required else
                        "conditional" if resource["id"] in selected else "dependency",
                        "size": len(resource["content"]), "revision": _snapshot(resource["content"])})
    return methods, result["warnings"], result.get("capacity_match", {}).get("status")


def _block_text(kind, header, body):
    line = kind + " " + encode(header) + "\n"
    return line if kind == "method-ref" else line + body + "\n"


def method_blocks(methods, bodies, origins):
    """Plan against the whole ordered table, including later parents."""
    if origins is not None and (len(origins) != len(methods) or set(origins) != {m.get("id") for m in methods}):
        raise Error("INPUT_SLICE_INVALID", "method origins")
    if len(methods) != len(bodies):
        raise Error("INPUT_SLICE_INVALID", "methods")
    sources, spans, blocks = {}, [], []
    for m, body in zip(methods, bodies):
        header = [m["path"], m["anchor"], m["version"]]
        if not isinstance(body, str) or m["revision"] != _snapshot(body) or m.get("size", len(body)) != len(body):
            raise Error("INPUT_SLICE_INVALID", str(header))
        origin = origins.get(m.get("id")) if origins is not None else None
        if origin is not None:
            path, anchor, version, digest, start, end = origin
            if ([path, anchor, version] != header or sources.setdefault(path, digest) != digest
                    or type(start) is not int or type(end) is not int or start < 0 or end-start != len(body)):
                raise Error("INPUT_SLICE_INVALID", str(header))
        spans.append(origin)
        blocks.append(("methods", header, body))

    for i, loc in enumerate(spans):
        if not loc or not bodies[i]:
            continue
        path, _, _, _, start, end = loc
        parents = [j for j, x in enumerate(spans) if x and x[0] == path
                   and x[4] <= start and end <= x[5] and len(bodies[j]) > len(bodies[i])]
        if not parents:
            continue
        j = max(parents, key=lambda n: len(bodies[n]))
        offset = start - spans[j][4]
        if bodies[j][offset:offset+len(bodies[i])] != bodies[i]:
            raise Error("INPUT_SLICE_INVALID", str(i))
        _, header, body = blocks[i]
        ref = header + [j, offset, len(body)]
        candidate = ("method-ref", ref, None)
        if len(_block_text(*candidate)) < len(_block_text(*blocks[i])):
            blocks[i] = candidate
    return blocks


def restore_methods(methods, blocks, origins):
    """Read structured blocks only. Header-like lines inside a body are data."""
    if len(blocks) != len(methods):
        raise Error("INPUT_SLICE_INVALID", "methods")
    restored = []
    def reject(index):
        raise Error("INPUT_SLICE_INVALID", f"methods[{index}]")

    for i, (m, (kind, header, body)) in enumerate(zip(methods, blocks)):
        if not isinstance(header, list) or header[:3] != [m["path"], m["anchor"], m["version"]]:
            reject(i)
        if kind == "method-ref":
            if not origins or body is not None or len(header) != 6 or any(type(x) is not int for x in header[3:]):
                reject(i)
            j, offset, length = header[3:]
            if not 0 <= j < len(blocks) or blocks[j][0] != "methods":
                reject(i)
            parent = blocks[j][2]
            src = origins.get(m["id"])
            dst = origins.get(methods[j]["id"])
            if (not src or not dst or src[:3] != tuple(header[:3]) or src[0] != dst[0] or src[3] != dst[3]
                    or not isinstance(parent, str) or not 0 < length < len(parent)
                    or offset < 0 or offset + length > len(parent)
                    or src[4:] != (dst[4]+offset, dst[4]+offset+length)):
                reject(i)
            body = parent[offset:offset+length]
        elif kind != "methods" or len(header) != 3:
            reject(i)
        if (not isinstance(body, str) or len(body) != m.get("size", len(body))
                or _snapshot(body) != m["revision"]):
            reject(i)
        restored.append(body)
    return restored


def estimate(root, source, units, uid, scope, methods, rows, request, *, bodies, identity, groups=(), origins=None):
    from production_project import _ALL, resolve_source, script_lines
    full_size = len(source)
    if scope not in _ALL:
        lo, hi, ranges, _ = resolve_source(scope, script_lines(source), units)
        full_size = sum(map(len, source.splitlines(keepends=True)[lo-1:hi]))
        units = {key: dict(item, lines=ranges[key]) for key, item in units.items()}
    spans = parts(units[uid], source, len(units) == 1, scope)
    first, last = spans[0]["lines"][0], spans[-1]["lines"][1]
    for other, item in units.items():
        if other != uid and item.get("lines"):
            bounds = item["lines"]
            if (not isinstance(bounds, list) or len(bounds) != 2 or any(type(x) is not int for x in bounds)
                    or not (bounds[1] < first or bounds[0] > last)):
                raise Error("UNIT_SPAN_CONFLICT", other)
    _, heads, _, _ = script_lines(source)
    if len(spans) > 1:
        plans = [seg["id"] for row in rows if row["kind"] == "storyboard"
                 for seg in row["payload"].get("segment_plan", [])]
        transitions = set(zip(plans, plans[1:]))
        for prev, cur in zip(spans, spans[1:]):
            if cur["lines"][0] not in heads and not (
                    prev["kind"] == cur["kind"] == "segment" and (prev["id"], cur["id"]) in transitions
                    and source.splitlines()[cur["lines"][0]-1].lstrip("# ").startswith(cur["id"])):
                raise Error("INPUT_BATCH_INVALID", str(cur))
    lines = source.splitlines(keepends=True)
    available = pack([], 0, request.get("budget"))["available"]
    full = request.get("full_paths", [])
    if not isinstance(full, list) or not all(isinstance(p, str) for p in full):
        raise Error("INPUT_SLICE_INVALID", "full_paths")
    pairs, paths = originals(root, rows)
    if set(full) - paths.keys():
        raise Error("INPUT_SLICE_INVALID", "full_paths outside task")
    context = encode(request)
    blocks = method_blocks(methods, bodies, origins)
    if restore_methods(methods, blocks, origins) != list(bodies):
        raise Error("INPUT_SLICE_INVALID", "method readback")
    fixed = [("request", {}, context), *blocks]

    def render(parts, selected, objects=()):
        blocks = fixed.copy()
        locators = []
        for pair in pairs:
            projected = project(pair, selected, full)
            if projected:
                loc, md, record = projected
                locators.append(loc)
                blocks.extend([("upstream", [loc["path"], loc["lines"]], md),
                               ("upstream", [loc["record_path"], loc["records"]], record)])
        start, end = parts[0]["lines"][0], parts[-1]["lines"][1]
        blocks.append(("script", dict(lines=[start, end]), "".join(lines[start-1:end])))
        ids = [p["id"] for p in parts]
        chunks = [encode(dict(identity, parts=ids, objects=objects)) + "\n"]
        sizes = dict(methods=0, upstream=0, request=0, script=0)
        for kind, header, body in blocks:
            chunks.append(_block_text(kind, header, body))
            if kind != "method-ref":
                sizes[kind] += len(body)
        text = "".join(chunks)
        sizes["packaging"] = len(text) - sum(sizes.values())
        cost = len(text)
        return dict(parts=ids, objects=list(objects), sources=locators, input=cost,
                    shared=cost-sizes["script"], remaining=available-cost, costs=sizes,
                    largest=max(sizes, key=sizes.get), sha256=sha(text), reading=text)

    single = render(spans, rows)
    batches = [single]
    if single["remaining"] < 0 and len(spans) > 1:
        batches = greedy(spans, lambda chunk: render(chunk, rows))
    elif single["remaining"] < 0 and groups and not full:
        def images(chunk):
            wanted = {key(row) for _, subset in chunk for row in subset}
            return render(spans, [r for r in rows if key(r) in wanted], [obj for obj, _ in chunk])
        image_groups = groups()
        ids = [ident for ident, _ in image_groups]
        if (len(set(ids)) != len(ids) or {key(r) for r in rows} !=
                {key(r) for _, subset in image_groups for r in subset}):
            raise Error("INPUT_BATCH_INVALID", "图批缺项或核销对象重复")
        split = greedy(image_groups, images)
        if max(b["input"] for b in split) < single["input"]:
            batches = split
    oversize, readings = [], []
    for batch in batches:
        readings.append(batch.pop("reading"))
        if batch["remaining"] < 0:
            oversize.extend(batch["objects"] or batch["parts"])
            batch.update(shortfall=-batch["remaining"], minimum_input=batch["input"],
                         reason="共享材料超限" if batch["shared"] > available else "完整场段或图及依赖不可再拆")
    repeated = sum(b["input"] for b in batches) - single["input"]
    return dict(request["budget"], repeated_shared=repeated, algorithm="unicode-codepoint-v3", unit="字符", resource_count=len(methods),
                method_stamp=_snapshot(methods), origin_stamp=_snapshot(origins), context_size=len(context), upstream=paths, verification_input=sum(paths.values())+len(source),
                full_input=single["input"]-single["costs"]["upstream"]-single["costs"]["script"]+sum(paths.values())+full_size,
                slice_input=single["input"], spans=spans, available=available, batches=batches, readings=readings,
                oversize=oversize, total_input=sum(b["input"] for b in batches),
                total_output=len(batches)*request["budget"]["output"])


def consume_readings(budget):
    """Separate the verified payloads from the receipt at every replay boundary."""
    readings = budget.pop("readings")
    if len(readings) != len(budget["batches"]):
        raise Error("INPUT_BATCH_INVALID", "readings")
    for batch, text in zip(budget["batches"], readings):
        if len(text) != batch["input"] or sha(text) != batch["sha256"]:
            raise Error("INPUT_SLICE_INVALID", str(batch["parts"]))
    return readings


def greedy(items, render):
    """Never assume a fixed cost when changing batch membership."""
    result, chunk = [], []
    for item in items:
        candidate = render(chunk + [item])
        if chunk and candidate["remaining"] < 0:
            result.append(current)
            chunk = []
            candidate = render([item])
        chunk.append(item)
        current = candidate
    return result + [current]


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def key(row):
    return row["scope"]["workline"], row["source_locator"]["artifact_id"], row["id"], row["version"]["revision"]


def originals(root, rows):
    paths, pairs = {}, {}
    for row in rows:
        loc = row["source_locator"]
        path, record = loc["path"], loc["record_path"]
        if path not in pairs:
            md, raw = [inside(root, p).read_bytes().decode("utf-8") for p in (path, record)]
            paths.update({path: len(md), record: len(raw)})
            obj = json.loads(raw)
            pairs[path] = (path, record, md, raw, obj, sha(md), sha(raw))
        _, rp, _, _, obj, digest, paired = pairs[path]
        if (record != rp or row["version"]["sha256"] != digest or row["record_sha256"] != paired
                or (obj["workline"], obj["artifact_id"], obj["revision"]) != (*key(row)[:2], key(row)[3])
                or obj["document"] != dict(path=path, sha256=digest)
                or not any(i["id"] == row["id"] and i["locator"] == loc["locator"] for i in obj["records"])):
            raise Error("INPUT_SLICE_INVALID", path)
    return list(pairs.values()), paths


def project(pair, rows, full):
    from production_records import markdown_index
    path, record, md, raw, obj, digest, paired = pair
    wanted = {row["id"]: row["reason"] for row in rows if row["source_locator"]["path"] == path}
    if not wanted:
        return
    items = obj["records"]
    selected = [(i, v) for i, v in enumerate(items) if v["id"] in wanted]
    whole = path in full or record in full
    lines = md.splitlines(keepends=True)
    ranges = [[1, len(lines)]]
    if len(selected) != len(items):
        if whole:
            raise Error("INPUT_SLICE_INVALID", "整档含非本批记录 " + path)
        # Keep the common preamble and complete sections including explanatory
        # text outside the located fence. Never guess at overlapping ownership.
        _, heads, _ = markdown_index(md, path)
        sections = {}
        for item in items:
            matches = [(n, level) for n, level, title in heads if title == item["locator"]["heading"]]
            if len(matches) != 1:
                raise Error("INPUT_SLICE_INVALID", item["id"])
            start, depth = matches[0]
            stop = next((n for n, level, _ in heads if n > start and level <= depth), len(lines))
            sections[item["id"]] = (start, stop)
        included = set(range(min(a for a, _ in sections.values())))
        for ident in wanted:
            a, b = sections[ident]
            included.update(range(a, b))
            depth = 7
            for n, level, _ in reversed(heads):
                if n <= a and level < depth:
                    included.add(n)
                    depth = level
        if any(included.intersection(range(a, b)) for ident, (a, b) in sections.items() if ident not in wanted):
            raise Error("INPUT_SLICE_INVALID", "重叠标题 " + path)
        ranges = []
        for n in sorted(included):
            if not ranges or n != ranges[-1][1]:
                ranges.append([n+1, n+1])
            else:
                ranges[-1][1] += 1
        md = "\n".join("".join(lines[a-1:b]) for a, b in ranges)
    loc = dict(path=path, record_path=record, artifact_id=obj["artifact_id"], revision=obj["revision"],
               sha256=digest, record_sha256=paired, lines=ranges,
               records=[[i, v["id"], wanted[v["id"]]] for i, v in selected])
    return loc, md, raw if whole else encode(dict(obj, records=[v for _, v in selected]))


if __name__ == "__main__":
    from production_contract import main
    raise SystemExit(main(estimate_only=True))
