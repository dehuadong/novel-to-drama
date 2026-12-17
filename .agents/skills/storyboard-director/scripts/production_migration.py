"""Explicit, fail-closed legacy layout migration; never used in normal queries."""
import copy
import json
import re
import shutil
import tempfile
from pathlib import Path
from production_state import Error, inside, read_json, config, checked_state, lock
from production_records import OUTPUT_PATHS, ROOTS, digest, layout, locator_text, validate_data

def parse_record_matches(source):
    # Only explicit record anchors followed by a JSON fence are indexed.
    pattern = r"(?m)^<!-- N2D-RECORD: ([A-Za-z0-9_.-]+) -->[ \t]*\n[ \t]*\n?\x60\x60\x60json[ \t]*\n([\s\S]*?)^\x60\x60\x60[ \t]*$"
    matches = list(re.finditer(pattern, source))
    # Ignore examples nested inside other fenced blocks.
    visible, fence = set(), None
    for i, line in enumerate(source.splitlines(), 1):
        token = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fence is None:
            visible.add(i)
            if token:
                fence = token[1]
        elif token and token[1][0] == fence[0] and len(token[1]) >= len(fence) and not token[2].strip():
            fence = None
    matches = [m for m in matches if source.count("\n", 0, m.start()) + 1 in visible]
    anchors = [i for i, line in enumerate(source.splitlines(), 1) if i in visible and line.startswith("<!-- N2D-RECORD:")]
    return matches, len(anchors) != len(matches)


def destination(artifact, payloads):
    phase, wl, kind = artifact["phase_anchor"].removeprefix("N2D-"), artifact["workline"], artifact["kind"]
    old = Path(artifact["path"])
    if phase == "P10":
        if kind == "asset_inventory":
            relative = "inventory.md"
        elif kind == "style_baseline":
            relative = "style.md"
        else:
            categories = {p.get("category") for p in payloads}
            if len(categories) != 1:
                raise Error("MIGRATION_CATEGORY_AMBIGUOUS", str(old))
            category = categories.pop()
            from production_records import CATEGORIES
            if category not in CATEGORIES:
                raise Error("MIGRATION_CATEGORY_AMBIGUOUS", str(old))
            relative = f"characters/{category}.md" if category in CATEGORIES[:5] else f"{category}.md"
    elif phase == "P11":
        scenes = {p.get("scene_id") for p in payloads}
        if len(scenes) != 1 or None in scenes:
            raise Error("MIGRATION_SCENE_AMBIGUOUS", str(old))
        scene = scenes.pop()
        prefix = {"storyboard": "", "storyboard_panels": "panels/", "professional_review": "reviews/"}[kind]
        relative = prefix + scene + ".md"
    elif phase in ("P12", "P13"):
        if phase == "P13" and all(p["kind"] in ("soundscape", "voice_profile") for p in payloads):
            relative = "voice-profiles.md"
        else:
            units = {p.get("unit_id") for p in payloads}
            if len(units) != 1 or None in units:
                raise Error("MIGRATION_UNIT_AMBIGUOUS", str(old))
            suffix = {"generation_segments": "video", "reference_plan": "wiring",
                      "previs_prompt": "previs", "audio_editing_plan": "audio"}[kind]
            relative = units.pop() + "-" + suffix + ".md"
    else:
        relative = {"delivery_manifest": "delivery.md", "delivery_review": "review.md"}[kind]
    return f"{ROOTS[phase]}/{wl}/{relative}", f"records/{wl}/{phase}/{relative[:-3]}.json"


def migrate_layout(config_path, apply=False):
    path = Path(config_path).absolute()
    root = path.parent.resolve()
    with lock(path):
        old_config = read_json(path)
        old_state = read_json(root / "production-state.json")
        if old_config.get("schema_version") != 1 or old_state.get("schema_version") != 1:
            raise Error("MIGRATION_VERSION", "expected legacy schema 1 config and state")
        new_config, new_state = copy.deepcopy(old_config), copy.deepcopy(old_state)
        new_config.update(schema_version=2, output_paths=OUTPUT_PATHS.copy(), records_root="records")
        new_state["schema_version"] = 2
        config(path, new_config)
        plan, outputs, blockers = [], {}, []
        digest_map = {}
        for a in new_state.get("artifacts", []):
            try:
                old = inside(root, a["path"])
                if old != root / a["path"]:
                    raise Error("MIGRATION_PATH_ALIAS", str(old))
                raw = old.read_bytes()
                source = raw.decode("utf-8")
                if a.get("sha256") and a["sha256"] != digest(raw):
                    raise Error("MIGRATION_SOURCE_CHANGED", str(old))
                matches, malformed = parse_record_matches(source)
                if malformed or not matches:
                    raise Error("MIGRATION_RECORD_UNRESOLVED", str(old))
                records = []
                used = set()
                for m in matches:
                    from production_project import strict_object, reject_constant
                    p = json.loads(m[2], object_pairs_hook=strict_object, parse_constant=reject_constant)
                    if p.get("id") != m[1] or p["id"] in used:
                        raise Error("MIGRATION_RECORD_UNRESOLVED", m[1])
                    used.add(p["id"])
                    records.append(p)
                md_path, record_path = destination(a, records)
                if any(p in outputs or (root / p).exists() and root / p != old for p in (md_path, record_path)):
                    raise Error("MIGRATION_PATH_CONFLICT", md_path)
                # Only explicit locator evidence is accepted. Never invent missing professional facts.
                clean = source
                for m in reversed(matches):
                    clean = clean[:m.start()] + clean[m.end():]
                items = []
                for p in records:
                    data = {k: v for k, v in p.items() if k not in ("id", "kind", "uses", "locator")}
                    locator = p.get("locator")
                    locator_text(clean, locator)
                    validate_data(p["kind"], data)
                    items.append({"id": p["id"], "kind": p["kind"], "locator": locator,
                                  "uses": p.get("uses", []), "data": data})
                old_digest=digest(raw)
                a.update(path=md_path, record_path=record_path, sha256=digest(clean.encode()))
                digest_map[(a["workline"],a["artifact_id"],a["revision"])]=(old_digest,a["sha256"])

                obj = {"schema_version": 2, "artifact_id": a["artifact_id"], "workline": a["workline"],
                       "phase": a["phase_anchor"].removeprefix("N2D-"), "kind": a["kind"],
                       "revision": a["revision"], "document": {"path": md_path, "sha256": a["sha256"]},
                       "records": items}
                rr = (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
                a["record_sha256"] = digest(rr)
                layout(a)
                outputs.update({md_path: clean.encode(), record_path: rr})
                plan.append({"artifact_id": a["artifact_id"], "old_path": str(old.relative_to(root)),
                             "path": md_path, "record_path": record_path})
            except (Error, OSError, ValueError, KeyError, TypeError) as exc:
                blockers.append({"artifact_id": a.get("artifact_id"), "code": getattr(exc, "code", "MIGRATION_UNRESOLVED"),
                                 "detail": str(exc)})
        result = {"applied": False, "plan": plan, "blockers": blockers}
        if blockers:
            if apply:
                raise Error("MIGRATION_BLOCKED", json.dumps(blockers, ensure_ascii=False))
            return result
        # Removing the legacy record fences changes the MD checksum. Translate
        # only refs proven to point at that exact legacy version, never stale refs.
        def rebind(value):
            if isinstance(value,list):
                for item in value:
                    rebind(item)
            elif isinstance(value,dict):
                scope=value.get("scope")
                if (isinstance(scope,dict) and scope.get("project")==new_config["production_project_id"]
                    and {"artifact_id","record_id","revision","sha256"} <= value.keys()):
                    key=(scope.get("workline"),value["artifact_id"],value["revision"])
                    if key in digest_map and value["sha256"]==digest_map[key][0]:
                        value["sha256"]=digest_map[key][1]
                for child in value.values():
                    rebind(child)
        for a in new_state.get("artifacts",[]):
            obj=json.loads(outputs[a["record_path"]])
            rebind(obj["records"])
            rr=(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()
            outputs[a["record_path"]]=rr
            a["record_sha256"]=digest(rr)
        # Build and validate a complete sibling copy before moving the project root.
        # The original remains a recoverable backup; rename is on the same filesystem.
        with tempfile.TemporaryDirectory(prefix=".production-migrate-", dir=root.parent) as t:
            stage = Path(t) / root.name
            shutil.copytree(root, stage, symlinks=True)
            for entry in plan:
                old = stage / entry["old_path"]
                if entry["old_path"] != entry["path"]:
                    old.unlink()
            for name, content in outputs.items():
                dest = inside(stage, name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
            for name, data in (("production-project.json", new_config), ("production-state.json", new_state)):
                (stage / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            validation_config = copy.deepcopy(new_config)
            script = Path(new_config["script_input"]["path"])
            if script.is_absolute() and script.resolve().is_relative_to(root):
                validation_config["script_input"]["external_read_only"] = True
                (stage / path.name).write_text(json.dumps(validation_config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            stage_root, _ = config(stage / path.name, validation_config)
            checked_state(validation_config, new_state, stage_root)
            from production_project import records
            for wl in {a["workline"] for a in new_state["artifacts"]}:
                _, _, _, diagnostics = records(stage / path.name, wl)
                if any(x["code"] in ("CROSS_WORKLINE_REFERENCE", "UNRESOLVED_REFERENCE", "STALE_REFERENCE","REFERENCE_ARTIFACT_MISMATCH","AMBIGUOUS_REFERENCE") for x in diagnostics):
                    raise Error("MIGRATION_REFERENCE_UNRESOLVED", str(diagnostics))
            backup = root.parent / (root.name + ".pre-layout-v2")
            if backup.exists():
                raise Error("MIGRATION_BACKUP_EXISTS", str(backup))
            if not apply:
                return result
            if validation_config != new_config:
                (stage / path.name).write_text(json.dumps(new_config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            root.rename(backup)
            try:
                stage.rename(root)
            except BaseException:
                backup.rename(root)
                raise
            result.update(applied=True, backup=str(backup))
        return result
