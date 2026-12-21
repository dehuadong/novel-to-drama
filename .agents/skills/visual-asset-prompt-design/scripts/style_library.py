"""Shared style resources: standard-library structural validation and derived index."""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "references"
INDEX_FIELDS = ("id", "version", "anchor", "display_name", "aliases", "author_group",
                "medium", "branches", "technique_tags", "narrative_tasks", "source_type",
                "verification_status")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def validate_value(value, schema, path):
    """Validate the deliberately small JSON Schema subset used by this contract."""
    types = {"object": dict, "array": list, "string": str, "null": type(None)}
    expected = schema.get("type")
    if expected and not any(isinstance(value, types[t]) for t in
                            ([expected] if isinstance(expected, str) else expected)):
        raise ValueError(path + ": invalid type")
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError(path + ": invalid enum")
    if isinstance(value, str):
        if len(value.strip()) < schema.get("minLength", 0):
            raise ValueError(path + ": empty string")
        if "pattern" in schema and not re.fullmatch(schema["pattern"], value):
            raise ValueError(path + ": invalid pattern")
    if isinstance(value, list):
        if not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", len(value)):
            raise ValueError(path + ": invalid array length")
        for i, item in enumerate(value):
            validate_value(item, schema.get("items", {}), f"{path}[{i}]")
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                raise ValueError(path + ": missing " + key)
        for key, item in value.items():
            rule = schema.get("properties", {}).get(key, schema.get("additionalProperties", {}))
            if rule is False:
                raise ValueError(path + ": unexpected " + key)
            if isinstance(rule, dict):
                validate_value(item, rule, path + "." + key)


def load_cards(lib=LIB):
    schema = read(lib / "style-card.schema.json")
    rules = read(lib / "style-library-fit-rules.json")
    media = set(rules["media"].values())
    cards = {}
    anchors = set()
    for path in sorted(lib.glob("style-card-*.json")):
        if path.is_symlink():
            raise ValueError("symlink card: " + path.name)
        card = read(path)
        validate_value(card, schema, path.name)
        key = card["id"]
        if path.stem != "style-card-" + key or key in cards or card["anchor"] != "N2D-STYLE-CARD-" + key or card["anchor"] in anchors:
            raise ValueError("invalid identity: " + path.name)
        if card["medium"] == rules["branch_medium"]:
            if len(set(card["branches"])) < 2 or not set(card["branches"]) <= media:
                raise ValueError("invalid branches: " + key)
        elif card["medium"] not in media or card["branches"]:
            raise ValueError("invalid medium: " + key)
        if card["source_type"] == "researched_full_card" and not {"visual", "performance"} <= {e["kind"] for e in card["examples"]}:
            raise ValueError("missing full-card examples: " + key)
        cards[key] = card
        anchors.add(card["anchor"])
    if not cards:
        raise ValueError("empty library")
    return cards


def derive(cards):
    return {"schema_version": 1, "anchor": "N2D-STYLE-CATALOG",
            "cards": [{**{k: card[k] for k in INDEX_FIELDS}, "path": "style-card-" + key + ".json"}
                      for key, card in sorted(cards.items())]}


def encode(value):
    if isinstance(value, dict) and "operation" in value:
        gate_scripts = Path(__file__).resolve().parents[2] / "storyboard-director" / "scripts"
        if str(gate_scripts) not in sys.path:
            sys.path.insert(0, str(gate_scripts))
        from production_gate_contract import enrich_envelope
        enrich_envelope(value, owner_hint="visual-asset-prompt-design")
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def query(lib, operation, *, key=None, term=None, media=None, tag=None):
    # Never serve recommendations from a stale derived index.
    cards = load_cards(lib)
    catalog = derive(cards)
    if read(lib / "style-library-catalog.json") != catalog:
        raise ValueError("catalog drift")
    entries = catalog["cards"]
    rules = read(lib / "style-library-fit-rules.json")
    if operation == "list":
        return {"cards": entries}
    if operation == "get":
        entry = next((e for e in entries if e["id"] == key), None)
        if entry is None:
            raise ValueError("unknown style ID: " + str(key))
        path = lib / ("style-card-" + key + ".json")
        if entry["path"] != "style-card-" + key + ".json" or not re.fullmatch(r"[0-9]{2,}", key) or path.is_symlink():
            raise ValueError("invalid card path")
        card = read(path)
        validate_value(card, read(lib / "style-card.schema.json"), path.name)
        if derive({key: card})["cards"][0] != entry:
            raise ValueError("catalog drift: " + key)
        return {"card": card}
    if operation == "search":
        if not term or not term.strip():
            raise ValueError("search requires nonempty --query")
        needle = term.strip().casefold()
        selected = [e for e in entries if any(needle in v.casefold() for v in
                    [e["id"], e["display_name"], *e["aliases"], *e["technique_tags"]])]
        return {"cards": selected, "matched": len(selected)}
    if media is None and tag is None:
        raise ValueError("filter requires --media or --tag")
    if media is not None and media not in rules["media"]:
        raise ValueError("unknown media: " + media)
    if tag is not None and not tag.strip():
        raise ValueError("empty tag")
    selected, excluded = [], []
    target = rules["media"].get(media)
    for entry in entries:
        reasons = []
        branch = entry["medium"] == rules["branch_medium"]
        if target and entry["medium"] != target and not (branch and target in entry["branches"]):
            reasons.append("MEDIA_MISMATCH")
        if tag is not None and tag.casefold() not in [v.casefold() for v in entry["technique_tags"]]:
            reasons.append("TAG_MISMATCH")
        if reasons:
            excluded.append({"id": entry["id"], "reasons": reasons})
        else:
            selected.append({**entry, "required_branch": target if branch else None,
                             "needs_branch_confirmation": branch,
                             "needs_hybrid_roles": entry["medium"] == rules["media"]["hybrid"]})
    return {"cards": selected, "excluded": excluded, "matched": len(selected)}


def recommend(lib, *, media, tags=(), tasks=(), selected_id=None, limit=5):
    """Return metadata-grounded candidates without turning recommendations into user decisions."""
    if not 1 <= limit <= 100:
        raise ValueError("limit must be 1..100")
    if not media:
        raise ValueError("recommend requires explicit --media")
    filtered = query(lib, "filter", media=media)
    candidates = filtered["cards"]
    validation = {
        "catalog": "MATCHED",
        "card_schema": "VALIDATED",
        "media_filter": "APPLIED",
    }
    if selected_id:
        chosen = query(lib, "get", key=selected_id)["card"]
        match = next((e for e in candidates if e["id"] == chosen["id"]), None)
        if match is None:
            return {
                "cards": [],
                "selected_id": selected_id,
                "decision_required": True,
                "recommendation_status": "CONFLICT",
                "reason": "SELECTED_MEDIA_CONFLICT",
                "excluded": filtered["excluded"],
                "data_validation": validation,
            }
        professional_requirements = []
        resolved_branch = media if match["needs_branch_confirmation"] else None
        if match["needs_hybrid_roles"]:
            professional_requirements.append("HYBRID_RENDER_ROLES_MUST_BE_ASSIGNED")
        return {
            "cards": [{**match, "reasons": ["USER_SELECTED"],
                       "resolved_branch": resolved_branch,
                       "professional_requirements": professional_requirements}],
            "selected_id": selected_id,
            "decision_required": False,
            "recommendation_status": "USER_SELECTED",
            "excluded": filtered["excluded"],
            "data_validation": validation,
        }

    wanted_tags = {v.strip().casefold() for v in tags if isinstance(v, str) and v.strip()}
    wanted_tasks = {v.strip().casefold() for v in tasks if isinstance(v, str) and v.strip()}
    ranked = []
    for entry in candidates:
        tag_hits = sorted(wanted_tags & {v.casefold() for v in entry["technique_tags"]})
        task_hits = sorted(wanted_tasks & {v.casefold() for v in entry["narrative_tasks"]})
        score = len(tag_hits) + len(task_hits)
        if not score:
            continue
        professional_requirements = []
        resolved_branch = media if entry["needs_branch_confirmation"] else None
        if entry["needs_hybrid_roles"]:
            professional_requirements.append("HYBRID_RENDER_ROLES_MUST_BE_ASSIGNED")
        ranked.append({
            **entry,
            "score": score,
            "matched_tags": tag_hits,
            "matched_tasks": task_hits,
            "reasons": (["EXACT_TECHNIQUE_TAG_MATCH"] if tag_hits else [])
                       + (["EXACT_NARRATIVE_TASK_MATCH"] if task_hits else []),
            "resolved_branch": resolved_branch,
            "professional_requirements": professional_requirements,
        })

    # Exact metadata matches are ranking evidence, not a quality score.
    ranked.sort(key=lambda e: (-e["score"], e["id"]))
    groups, unique, duplicates = set(), [], []
    for entry in ranked:
        group = entry["author_group"]
        if group and group in groups:
            duplicates.append({"id": entry["id"], "reason": "AUTHOR_GROUP_DUPLICATE",
                               "author_group": group})
            continue
        if group:
            groups.add(group)
        unique.append(entry)

    if not candidates:
        return {
            "cards": [],
            "decision_required": False,
            "recommendation_status": "NO_MEDIA_CANDIDATES",
            "reason": "NO_MEDIA_COMPATIBLE_CANDIDATES",
            "candidate_count": 0,
            "excluded": filtered["excluded"],
            "data_validation": validation,
        }
    if not ranked:
        # Do not expose ID order as a recommendation. The agent must continue
        # with professional assessment of a deliberately selected small set.
        return {
            "cards": [],
            "decision_required": False,
            "recommendation_status": "UNRANKED",
            "reason": "NO_EXPLICIT_METADATA_MATCH",
            "candidate_count": len(candidates),
            "matched_metadata_count": 0,
            "excluded": filtered["excluded"],
            "data_validation": validation,
        }
    return {
        "cards": unique[:limit],
        "decision_required": False,
        "recommendation_status": "RANKED_CANDIDATES",
        "ranking_basis": "exact technique-tag and narrative-task metadata matches; ties use stable ID only and do not indicate quality",
        "preference_matches": len(ranked),
        "candidate_count": len(candidates),
        "excluded": filtered["excluded"],
        "deduplicated": duplicates,
        "remaining": max(0, len(unique) - limit),
        "data_validation": validation,
    }

def recommendation_outcome(result, media):
    """Map recommendation evidence to the same diagnostic and exit code in both CLIs."""
    kind = result["recommendation_status"]
    if kind in {"USER_SELECTED", "RANKED_CANDIDATES"}:
        return "OK", [], 0

    actual = {"media": media}
    field = "media"
    if kind == "CONFLICT":
        status = "NEEDS_DECISION"
        field = "selected_id"
        selected = result["selected_id"]
        excluded = next(row for row in result["excluded"] if row["id"] == selected)
        actual.update(selected_id=selected, excluded_reasons=excluded["reasons"])
        reason = f"所选风格卡 {selected} 与媒介 {media} 不兼容。先核实输入和已有授权，确有冲突才请用户取舍。"
    elif kind == "UNRANKED":
        status = "PARTIAL"
        field = "matched_metadata_count"
        count = result["candidate_count"]
        matches = result["matched_metadata_count"]
        actual.update(candidate_count=count, matched_metadata_count=matches)
        reason = f"媒介 {media} 有 {count} 张兼容卡，元数据匹配 {matches} 张，无法排序。按画像检索并阅读完整卡片后比较。"
    elif kind == "NO_MEDIA_CANDIDATES":
        status = "PARTIAL"
        actual["candidate_count"] = result["candidate_count"]
        reason = f"媒介 {media} 下没有兼容卡。核实媒介登记，正确时说明库内缺口，不得自动更换媒介。"
    else:
        raise ValueError("unknown recommendation status: " + str(kind))
    return status, [{"code": result["reason"], "status": status, "field": field,
                     "actual": actual, "detail": reason}], 2


def extract(lib, *, key, phase, branch=None, hybrid_roles=None, version=None):
    rules = read(lib / "style-library-fit-rules.json")
    if phase not in rules["phase_slots"]:
        raise ValueError("unsupported phase: " + str(phase))
    card = query(lib, "get", key=key)["card"]
    if version is not None and version != card["version"]:
        raise ValueError("style version mismatch: " + key)
    result = {k: card[k] for k in ("id", "version", "anchor", "display_name", "medium",
              "medium_detail", "conditions", "alternatives", "risks", "source_type", "verification_status")}
    result["phase"] = phase
    if card["medium"] == rules["branch_medium"]:
        if branch is None:
            return {**result, "decision_required": "MEDIA_BRANCH_REQUIRED", "branches": card["branches"]}
        if rules["media"].get(branch) not in card["branches"]:
            raise ValueError("incompatible branch")
    elif branch is not None:
        raise ValueError("branch only applies to branch cards")
    if card["medium"] == rules["media"]["hybrid"]:
        if not hybrid_roles:
            return {**result, "decision_required": "HYBRID_ROLES_REQUIRED"}
        if not isinstance(hybrid_roles, dict) or set(hybrid_roles) != {"character", "background"} or any(
                not isinstance(v, str) or not v.strip() for v in hybrid_roles.values()):
            raise ValueError("hybrid roles require character and background descriptions")
    elif hybrid_roles is not None:
        raise ValueError("hybrid roles only apply to hybrid cards")
    slots = rules["phase_slots"][phase]
    result.update(branch=branch, hybrid_roles=hybrid_roles,
                  parameters={k: card["parameters"][k] for k in slots},
                  candidate_ranges={k: v for k, v in card.get("candidate_ranges", {}).items() if k in slots},
                  omitted_slots=[k for k in card["parameters"] if k not in slots],
                  usage="candidate parameters only; apply professional translation protocol",
                  decision_required=None)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["validate", "build-index", "list", "search", "filter", "get", "recommend", "extract"])
    parser.add_argument("--lib", type=Path, default=LIB)
    parser.add_argument("--id")
    parser.add_argument("--query")
    parser.add_argument("--media")
    parser.add_argument("--tag")
    parser.add_argument("--prefer-tag", action="append", default=[])
    parser.add_argument("--task", action="append", default=[])
    parser.add_argument("--selected-id")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--phase")
    parser.add_argument("--branch")
    parser.add_argument("--hybrid-roles", help="JSON object with character and background descriptions")
    parser.add_argument("--version")
    args = parser.parse_args()
    try:
        if args.operation == "extract":
            result = extract(args.lib, key=args.id, phase=args.phase, branch=args.branch,
                             hybrid_roles=json.loads(args.hybrid_roles) if args.hybrid_roles else None,
                             version=args.version)
            decision = result["decision_required"]
            print(encode({"status": "NEEDS_DECISION" if decision else "OK", "operation": args.operation,
                          "result": result, "diagnostics": [{"code": decision}] if decision else []}), end="")
            return 2 if decision else 0
        if args.operation == "recommend":
            result = recommend(args.lib, media=args.media, tags=args.prefer_tag, tasks=args.task,
                               selected_id=args.selected_id, limit=args.limit)
            status, diagnostics, exit_code = recommendation_outcome(result, args.media)
            print(encode({"status": status, "operation": args.operation, "result": result,
                          "diagnostics": diagnostics}), end="")
            return exit_code
        if args.operation in {"list", "search", "filter", "get"}:
            result = query(args.lib, args.operation, key=args.id, term=args.query, media=args.media, tag=args.tag)
            empty = "cards" in result and not result["cards"]
            print(encode({"status": "PARTIAL" if empty else "OK", "operation": args.operation, "result": result, "diagnostics": [{"code": "NO_MATCH"}] if empty else []}), end="")
            return 2 if empty else 0
        cards = load_cards(args.lib)
        catalog = derive(cards)
        path = args.lib / "style-library-catalog.json"
        if args.operation == "build-index":
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=args.lib, delete=False) as stream:
                tmp = Path(stream.name)
                stream.write(encode(catalog))
            try:
                tmp.replace(path)
            finally:
                tmp.unlink(missing_ok=True)
        elif read(path) != catalog:
            raise ValueError("catalog drift")
        print(encode({"status": "OK", "operation": args.operation, "coverage": {"cards": len(cards), "slots": sum(len(c["parameters"]) for c in cards.values())}}), end="")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(encode({"status": "ERROR", "operation": args.operation, "diagnostics": [{"code": "STYLE_LIBRARY_INVALID", "message": str(exc)}]}), end="")
        return 1


if __name__ == "__main__":
    sys.exit(main())
