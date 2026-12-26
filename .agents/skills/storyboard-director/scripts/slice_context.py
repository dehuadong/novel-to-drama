"""Measure the actual task assembly, without truncation or silent defaults."""
import json
from production_state import Error, inside, _snapshot
from production_resources import task, condition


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


def assemble(tid, context, data, state, wl, unit=None):
    if tid == "N2D-P14-T03":
        context = {"review_target": "all", **context}
    result = task(tid, context=context, project_config=data, state=state,
                  decisions=state["decisions"], decision_scope={"workline": wl, "unit": unit})
    required = result["required_resources"]
    selected = {r["resource_id"] for r in result["conditional_resources"] if condition(r["condition"], context)}
    methods = []
    for resource in result["resources"]:
        if not resource["content"].strip():
            raise Error("EMPTY_METHOD", resource["id"])
        methods.append({"id": resource["id"], "path": resource["path"], "anchor": resource.get("anchor"),
                        "source": "required" if resource["id"] in required else
                        "conditional" if resource["id"] in selected else "dependency",
                        "size": len(resource["content"]), "revision": _snapshot(resource["content"])})
    return methods, result["warnings"], result.get("capacity_match", {}).get("status")


def estimate(root, source, units, uid, scope, methods, rows, request):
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
    paths = {}
    for row in rows:
        loc = row["source_locator"]
        for key in ("path", "record_path"):
            rel = loc[key]
            if rel not in paths:
                paths[rel] = len(inside(root, rel).read_bytes().decode("utf-8"))
    context_size = len(json.dumps({k: v for k, v in request.items() if k != "budget"}, ensure_ascii=False))
    shared = sum(m["size"] for m in methods) + sum(paths.values()) + context_size
    result = {"algorithm": "unicode-codepoint-v1", "unit": "字符", "resource_count": len(methods),
              "context_size": context_size, "upstream": paths, "spans": spans,
              "full_input": full_size + shared, "slice_input": sum(s["size"] for s in spans) + shared}
    return {**result, **pack(spans, shared, request.get("budget"))}


if __name__ == "__main__":
    from production_contract import main
    raise SystemExit(main(estimate_only=True))
