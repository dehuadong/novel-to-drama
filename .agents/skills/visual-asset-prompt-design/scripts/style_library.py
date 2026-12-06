"""Shared style resources: standard-library structural validation and derived index."""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "references" / "style-library"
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
    rules = read(lib / "fit-rules.json")
    media = set(rules["media"].values())
    cards = {}
    anchors = set()
    for path in sorted((lib / "cards").glob("*.json")):
        if path.is_symlink():
            raise ValueError("symlink card: " + path.name)
        card = read(path)
        validate_value(card, schema, path.name)
        key = card["id"]
        if key != path.stem or key in cards or card["anchor"] != "N2D-STYLE-CARD-" + key or card["anchor"] in anchors:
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
            "cards": [{**{k: card[k] for k in INDEX_FIELDS}, "path": "cards/" + key + ".json"}
                      for key, card in sorted(cards.items())]}


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=["validate", "build-index"])
    parser.add_argument("--lib", type=Path, default=LIB)
    args = parser.parse_args()
    try:
        cards = load_cards(args.lib)
        catalog = derive(cards)
        path = args.lib / "catalog.json"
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
