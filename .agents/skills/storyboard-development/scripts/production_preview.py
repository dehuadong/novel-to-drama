"""Assemble professionally selected storyboard panels, not media."""
from production_state import ConfigError
from production_storyboard import validate
from production_validation import check_prompt_references


def compile_preview(data):
    def require(ok, code, detail):
        if not ok:
            raise ConfigError(code, detail)

    def body(value, field):
        require(isinstance(value, str) and bool(value.strip()), "INVALID_PREVIEW_TEXT", field)
        return value

    require(data.get("schema_version") == 1, "INVALID_SCHEMA", "preview schema_version")
    board = data.get("storyboard")
    require(isinstance(board, dict), "MISSING_STORYBOARD", "explicit storyboard required")
    validation = validate(board)
    require(validation["status"] == "OK", "INVALID_STORYBOARD",
            str(validation["diagnostics"]))
    require(isinstance(data.get("source_versions"), dict) and bool(data["source_versions"].get("storyboard")),
            "MISSING_SOURCE_VERSION", "storyboard")
    header = data.get("page_header")
    require(isinstance(header, dict), "INVALID_PAGE_HEADER", "page_header")
    for key in ("rows", "columns"):
        require(type(header.get(key)) is int and header[key] > 0, "INVALID_LAYOUT", key)
    for key in ("reading_order", "page_aspect", "panel_aspect"):
        body(header.get(key), key)
    panels = data.get("ordered_panels")
    require(isinstance(panels, list) and bool(panels), "MISSING_PANELS", "ordered_panels")
    require(len(panels) <= header["rows"] * header["columns"], "PAGE_CAPACITY", "too many panels")
    order = header.get("cell_order", list(range(1, len(panels) + 1)))
    require(isinstance(order, list) and len(order) == len(panels)
            and all(type(c) is int for c in order) and len(set(order)) == len(order),
            "INVALID_CELL_ORDER", "explicit reading sequence")
    require([p.get("cell") if isinstance(p, dict) else None for p in panels] == order,
            "PANEL_ORDER_MISMATCH", "ordered_panels must follow cell_order")
    known = {p["id"]: p for p in board.get("panels", [])}
    seen, cells, mapping, descriptions = set(), set(), [], []
    for item in panels:
        require(isinstance(item, dict), "INVALID_PANEL", "panel object")
        pid, cell = item.get("panel_id"), item.get("cell")
        require(isinstance(pid, str) and pid in known and pid not in seen, "INVALID_PANEL_ID", str(pid))
        require(type(cell) is int and 1 <= cell <= header["rows"] * header["columns"] and cell not in cells,
                "INVALID_PANEL_CELL", str(cell))
        seen.add(pid)
        cells.add(cell)
        descriptions.append("第" + str(cell) + "格：" + body(item.get("text"), pid))
        mapping.append({"panel_id": pid, "cell": cell, "source_refs": known[pid]["source_refs"],
                        "selection_kind": known[pid]["selection_kind"],
                        "projection_ref": known[pid].get("projection_ref")})
    prompt = "\n".join([
        f"生成一张由{len(panels)}个独立电影画面组成的故事板，{header['rows']}行{header['columns']}列，"
        f"阅读顺序：{header['reading_order']}；整图画幅：{header['page_aspect']}；单格画幅：{header['panel_aspect']}。各格边界清晰。",
        body(data.get("shared_constraints"), "shared_constraints"),
        *descriptions,
        body(data.get("continuity_constraints"), "continuity_constraints"),
        body(data.get("negative_constraints"), "negative_constraints"),
        "画面内不加入字幕、编号、水印、箭头或对白框。"
    ])
    checks = check_prompt_references(prompt, data.get("references", []))
    require(all(c["status"] == "PASS" for c in checks), "PREVIEW_REFERENCE_INVALID", str(checks))
    return {"prompt": prompt, "panel_mapping": mapping, "reference_checks": checks,
            "coverage": {"panels": len(mapping), "page_capacity": header["rows"] * header["columns"]},
            "semantic_status": "NEEDS_REVIEW", "media_readiness": "NOT_APPLICABLE",
            "acceptance_status": "NOT_ACCEPTED"}
