#!/usr/bin/env python3
"""Validate active skill-ID resource references and parallel-orchestrator boundaries."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

SKILL_NAME = re.compile(r"(?m)^name: ([a-z0-9-]+)$")
RELATIVE_CROSS_SKILL = re.compile(r"(?<![A-Za-z0-9_.-])(?:\.\./)+(?P<target>[a-z0-9-]+)/(?:references/|SKILL\.md)")
PHYSICAL_CROSS_SKILL = re.compile(r"\.agents/skills/(?P<target>[a-z0-9-]+)/(?:references/|SKILL\.md)")
# Match the whole path once so a qualified reference cannot also resolve locally.
LOGICAL_REFERENCE = re.compile(
    r"(?<![A-Za-z0-9_./-])(?:(?P<target>[a-z0-9-]+)/)?references/"
    r"(?P<file>[A-Za-z0-9._-]+\.md)(?![A-Za-z0-9_/-]|\.[A-Za-z0-9_])"
    r"(?:#(?P<anchor>[A-Za-z0-9_-]+))?"
)
LEGACY_ORCHESTRATOR_NAME = "ancient-text-to-drama"
LEGACY_ORCHESTRATOR_PATH = re.compile(r"(?:\.agents/skills/)?ancient-text-to-drama/(?:references/|scripts/|SKILL\.md)")
HISTORICAL_SOURCE_NAMESPACES = {"short-drama-director", "sd-combat-engine", "sd-real-engine", "sd-xuanhuan-engine"}
RETIRED_SKILLS = ("drama-director", "story-mining", "original-work-research",
                  "drama-adaptation-development", "ai-screenplay-development")
RETIRED_REFERENCE = re.compile(
    r"(?<![A-Za-z0-9_-])(?:" + "|".join(RETIRED_SKILLS) + r")(?![A-Za-z0-9_-])|"
    r"\b(?:drama\.py|screenplay-(?:project|state)\.schema\.json|p0-screenplay-(?:tasks|contract)\.md|"
    r"screenplay-(?:cli|workflow-anchors|writing)\.md|p9-editorial-pipeline\.md)\b|"
    r"N2D-(?:(?:ENTRY|EXEC)-)?P(?:0A|[1-9])(?:-|\b(?!\[))"
)
ORCHESTRATORS = {"screenplay-engine": "storyboard-director", "storyboard-director": "screenplay-engine"}


def display_path(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def skill_ids(skill_root: Path) -> set[str]:
    found = set()
    for skill_dir in skill_root.iterdir():
        skill_file = skill_dir / "SKILL.md"
        if skill_file.is_file():
            match = SKILL_NAME.search(skill_file.read_text(encoding="utf-8"))
            if match:
                found.add(match.group(1))
    return found


def anchor_count(text: str, anchor: str) -> int:
    comment = re.compile(rf"(?m)^<!--\s*{re.escape(anchor)}\s*-->\s*$")
    labelled = re.compile(rf"(?m)^锚点：\`{re.escape(anchor)}\`\s*$")
    heading = re.compile(rf"(?m)^#{{1,6}}\s+{re.escape(anchor)}(?=$|[｜|:：\s])")
    return len(comment.findall(text)) + len(labelled.findall(text)) + len(heading.findall(text))

def natural_heading_count(text, title):
    """Count exact visible Markdown titles, excluding fenced examples."""
    if not isinstance(title, str) or not title.strip():
        return 0
    count, fence = 0, None
    for line in text.splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
        elif fence is None:
            heading = re.match(r"^#{1,6}\s+(.+)$", line)
            if heading and heading[1].strip() == title:
                count += 1
    return count


def inspect_reference_text(source_skill, source_path, text, known_skills, read_target, registered_headings=()):
    errors = []
    for number, line in enumerate(text.splitlines(), 1):
        if LEGACY_ORCHESTRATOR_PATH.search(line):
            errors.append(f"{source_path}:{number}: LEGACY_ORCHESTRATOR_RUNTIME_REFERENCE")
        for match in RELATIVE_CROSS_SKILL.finditer(line):
            if match.group("target") != source_skill:
                errors.append(f"{source_path}:{number}: CROSS_SKILL_RELATIVE_PATH: {match.group(0)}")
        for match in PHYSICAL_CROSS_SKILL.finditer(line):
            if match.group("target") != source_skill:
                errors.append(f"{source_path}:{number}: CROSS_SKILL_PHYSICAL_PATH: {match.group(0)}")
        for match in LOGICAL_REFERENCE.finditer(line):
            target = match.group("target") or source_skill
            filename = match.group("file")
            anchor = match.group("anchor") or ""
            if target not in known_skills:
                if target not in HISTORICAL_SOURCE_NAMESPACES:
                    errors.append(f"{source_path}:{number}: UNKNOWN_SKILL_ID: {target}")
                continue
            if source_skill != target and not anchor:
                errors.append(f"{source_path}:{number}: CROSS_SKILL_ANCHOR_REQUIRED: {target}/references/{filename}")
            target_rel = f"{target}/references/{filename}"
            target_text = read_target(target, filename)
            if target_text is None:
                errors.append(f"{source_path}:{number}: MISSING_REFERENCE_TARGET: {target_rel}")
            elif anchor:
                count = anchor_count(target_text, anchor) + ((target_rel, anchor) in registered_headings)
                if count != 1:
                    errors.append(f"{source_path}:{number}: REFERENCE_ANCHOR_COUNT_{count}: {target_rel}#{anchor}")
    return errors


def inspect_orchestrator_script(owner, source_path, text):
    import ast

    forbidden = ORCHESTRATORS[owner]
    errors = []
    try:
        tree = ast.parse(text, filename=source_path)
    except SyntaxError as exc:
        return [f"{source_path}:{exc.lineno or 1}: PYTHON_SYNTAX_ERROR"]

    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                docstrings.add(id(body[0].value))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imported = [item.name for item in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            if any(forbidden in name for name in imported):
                errors.append(f"{source_path}:{node.lineno}: CROSS_ORCHESTRATOR_RUNTIME_DEPENDENCY: {forbidden}")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            if forbidden in node.value:
                errors.append(f"{source_path}:{node.lineno}: CROSS_ORCHESTRATOR_RUNTIME_DEPENDENCY: {forbidden}")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            target = node.func.value
            if (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name)
                    and target.value.id == "sys" and target.attr == "path"
                    and node.func.attr in {"insert", "append"}):
                errors.append(f"{source_path}:{node.lineno}: GLOBAL_SYS_PATH_MUTATION")
    return errors

def validate_resource_registry_paths(root: Path, skill_root: Path | None = None, *, registered_headings=None):
    root = root.resolve()
    errors = []
    skill_root = (skill_root or (root / ".agents" / "skills")).resolve()
    if registered_headings is None:
        registered_headings = set()
    for registry in sorted(skill_root.glob("*/references/resource-registry.json")):
        try:
            payload = json.loads(registry.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{display_path(registry, root)}:1: RESOURCE_REGISTRY_INVALID: {exc}")
            continue
        if not isinstance(payload, dict) or not isinstance(payload.get("resources"), list):
            errors.append(f"{display_path(registry, root)}:1: RESOURCE_REGISTRY_INVALID")
            continue
        for index, item in enumerate(payload["resources"]):
            raw_path = item.get("path") if isinstance(item, dict) else None
            if not isinstance(raw_path, str) or not raw_path.strip():
                errors.append(f"{display_path(registry, root)}:resource[{index}]: RESOURCE_PATH_REQUIRED")
                continue
            if LEGACY_ORCHESTRATOR_NAME in raw_path:
                errors.append(
                    f"{display_path(registry, root)}:resource[{index}]: LEGACY_ORCHESTRATOR_RUNTIME_REFERENCE: {raw_path}"
                )
            raw_path = raw_path.replace("\\", "/")
            parts = raw_path.split("/")
            if (re.match(r"^[A-Za-z]:", raw_path) or Path(raw_path).is_absolute()
                    or len(parts) < 2 or any(part in ("", ".", "..") for part in parts)):
                errors.append(
                    f"{display_path(registry, root)}:resource[{index}]: RESOURCE_REGISTRY_PATH_ESCAPE: {raw_path}"
                )
                continue
            if parts[1] in {"docs", "tests", ".github"}:
                errors.append(f"{display_path(registry, root)}:resource[{index}]: DEVELOPMENT_DEPENDENCY: {raw_path}")
                continue
            owner = (skill_root / parts[0]).resolve()
            try:
                owner.relative_to(skill_root)
            except ValueError:
                errors.append(
                    f"{display_path(registry, root)}:resource[{index}]: RESOURCE_REGISTRY_PATH_ESCAPE: {raw_path}"
                )
                continue
            skill_file = owner / "SKILL.md"
            match = SKILL_NAME.search(skill_file.read_text(encoding="utf-8")) if skill_file.is_file() else None
            if not match or match.group(1) != parts[0]:
                errors.append(
                    f"{display_path(registry, root)}:resource[{index}]: RESOURCE_SKILL_ID_INVALID: {parts[0]}"
                )
                continue
            resolved = (owner / Path(*parts[1:])).resolve()
            try:
                resolved.relative_to(owner)
            except ValueError:
                errors.append(
                    f"{display_path(registry, root)}:resource[{index}]: RESOURCE_REGISTRY_PATH_ESCAPE: {raw_path}"
                )
                continue
            if not resolved.is_file():
                errors.append(
                    f"{display_path(registry, root)}:resource[{index}]: MISSING_RESOURCE_REGISTRY_PATH: {raw_path}"
                )
            elif "heading" in item:
                text = resolved.read_text(encoding="utf-8")
                anchor = item.get("anchor")
                if (not isinstance(anchor, str) or not anchor or anchor_count(text, anchor)
                        or (raw_path, anchor) in registered_headings
                        or natural_heading_count(text, item["heading"]) != 1):
                    errors.append(f"{display_path(registry, root)}:resource[{index}]: "
                                  f"RESOURCE_ANCHOR_INVALID: {raw_path}#{anchor}")
                else:
                    registered_headings.add((raw_path, anchor))
            elif "anchor" in item and (not isinstance(item["anchor"], str) or not item["anchor"]
                                       or anchor_count(resolved.read_text(encoding="utf-8"), item["anchor"]) != 1):
                errors.append(f"{display_path(registry, root)}:resource[{index}]: "
                              f"RESOURCE_ANCHOR_INVALID: {raw_path}#{item['anchor']}")
    return errors


def validate_repository(root: Path, skills_dir: Path | None = None):
    root = root.resolve()
    skill_root = (skills_dir or (root / ".agents" / "skills")).resolve()
    known, errors, cache = skill_ids(skill_root), [], {}
    registered_headings = set()
    errors.extend(validate_resource_registry_paths(root, skill_root, registered_headings=registered_headings))

    def read_target(skill, filename):
        key = (skill, filename)
        if key not in cache:
            path = skill_root / skill / "references" / filename
            try:
                cache[key] = path.read_text(encoding="utf-8") if path.is_file() else None
            except OSError:
                cache[key] = None
        return cache[key]

    for name in (LEGACY_ORCHESTRATOR_NAME, *RETIRED_SKILLS):
        legacy_dir = skill_root / name
        if legacy_dir.exists():
            errors.append(f"{display_path(legacy_dir, root)}:1: RETIRED_ORCHESTRATOR_DIRECTORY_PRESENT")

    for skill_dir in sorted(skill_root.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            continue
        match = SKILL_NAME.search(skill_file.read_text(encoding="utf-8"))
        if not match or match.group(1) != skill_dir.name:
            errors.append(f"{display_path(skill_file, root)}:1: SKILL_ID_DIRECTORY_MISMATCH")
        sources = [skill_file]
        refs = skill_dir / "references"
        if refs.is_dir():
            sources.extend(sorted(refs.glob("*.md")))
        for source in sources:
            source_text = source.read_text(encoding="utf-8")
            if match := RETIRED_REFERENCE.search(source_text):
                line = source_text.count("\n", 0, match.start()) + 1
                errors.append(f"{display_path(source, root)}:{line}: RETIRED_SCREENPLAY_REFERENCE: {match.group()}")
            if LEGACY_ORCHESTRATOR_NAME in source_text:
                errors.append(f"{display_path(source, root)}:1: LEGACY_ORCHESTRATOR_RUNTIME_REFERENCE")
            errors.extend(inspect_reference_text(
                skill_dir.name, display_path(source, root),
                source_text, known, read_target, registered_headings
            ))

        # Runtime manifests and code are not Markdown references, but must not
        # retain the retired skill ID or any physical path into its directory.
        runtime_suffixes = {".py", ".json", ".yaml", ".yml", ".toml", ".sh", ".ps1"}
        for source in sorted(skill_dir.rglob("*")):
            if not source.is_file() or source.suffix.lower() not in runtime_suffixes:
                continue
            source_text = source.read_text(encoding="utf-8")
            if match := RETIRED_REFERENCE.search(source_text):
                line = source_text.count("\n", 0, match.start()) + 1
                errors.append(f"{display_path(source, root)}:{line}: RETIRED_SCREENPLAY_REFERENCE: {match.group()}")
            if LEGACY_ORCHESTRATOR_NAME in source_text:
                errors.append(f"{source.relative_to(root)}:1: LEGACY_ORCHESTRATOR_RUNTIME_REFERENCE")

    # The two orchestrators may use their own phase skills, never each other.
    for owner in ORCHESTRATORS:
        scripts = skill_root / owner / "scripts"
        if scripts.is_dir():
            for source in sorted(scripts.rglob("*.py")):
                errors.extend(inspect_orchestrator_script(
                    owner, display_path(source, root), source.read_text(encoding="utf-8")
                ))
    return errors


# Inspect instructions that affect execution, not arbitrary occurrences of a
# directory name in dialogue, project data or source attribution.
DEV_PATH = re.compile(
    r"(?<![\w.-])(?:[A-Za-z]:)?(?:[./\w-]+/)?"
    r"(?:docs|tests?|\.github|scripts)/(?u:[\w./-]+)", re.ASCII | re.I)
DIRECTIVE = re.compile(r"方法见|详见|参见|查阅|参照|必读|读取|回读|打开|依据|调用|执行|运行|加载|参考|见\s*[`\[]|"
                       r"\b(?:read|see|load|run|python3?|cat|source|bash|pwsh)\b", re.I)
GUIDE = re.compile(r"(?:另见|方法见|详见|参见|查阅|必读|读取|依据).{0,45}(?:外部指南|开发文档|指南\s*§|指南[。！]|指南$)")
DATA = re.compile(r"^\s*(?:[-*]\s*)?(?:台词|对白|来源|示例路径|用户指定|项目输入|外部材料|source_note|source_url)\s*[:：]")
LINK = re.compile(r"\]\(<?([^)>]+)>?\)")


def inspect_instructions(text, owner, source):
    from urllib.parse import unquote

    fenced = False
    for number, raw in enumerate(text.splitlines(), 1):
        line = unquote(raw).replace("\\", "/")
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        for clause in re.split(r"[。；;]|[，,](?=\s*(?:必须|再|然后|另|必读|读取))", line):
            if DATA.match(clause) or not clause.strip() or re.search(r"禁止|不得|无需|不依赖|用户(?:明确)?指定|项目自定义", clause):
                continue
            links = LINK.findall(clause)
            operational = DIRECTIVE.search(clause) or fenced or re.search(
                r'["\']?(?:template|method|resource|command|resource_path|instruction|prompt|模板|方法|必读资源)["\']?\s*[:=：]', clause)
            found = False
            for match in DEV_PATH.finditer(clause):
                path = match.group().rstrip(".")
                if not operational and not any(path in link for link in links):
                    continue
                # Installed scripts are legitimate. A repository-root command
                # or a relative traversal outside the owner is not.
                if "/scripts/" in "/" + path:
                    if clause[:match.start()].endswith(("<SKILLS_DIR>", "<技能目录>")):
                        relative = Path(path.lstrip("/"))
                        package = owner.parent / relative.parts[0]
                        script = (owner.parent / relative).resolve()
                        if (".." not in relative.parts and script.is_relative_to(package)
                                and (package / "SKILL.md").is_file() and script.is_file()):
                            continue
                        yield number, "SCRIPT_TARGET_INVALID", path
                        continue
                    path = path.removeprefix(owner.name + "/")
                    if (owner / path).resolve().is_relative_to(owner) and (owner / path).is_file():
                        continue
                if "://" in clause and not operational:
                    continue
                found = True
                yield number, "DEVELOPMENT_DEPENDENCY", path
            if not found and GUIDE.search(clause):
                yield number, "REVIEW_GUIDE", clause.strip()[:120]
            for link in links:
                if "://" in link or link.startswith("#") or DEV_PATH.search(link):
                    continue
                filename, _, anchor = link.partition("#")
                if not filename.endswith(".md"):
                    continue
                base = owner if filename.startswith("references/") else source.parent
                target = (base / filename).resolve()
                if not target.is_relative_to(owner):
                    yield number, "LINK_ESCAPE", link
                elif not target.is_file():
                    yield number, "LINK_MISSING", link
                elif anchor.startswith("N2D-") and anchor_count(target.read_text(encoding="utf-8"), anchor) != 1:
                    yield number, "LINK_ANCHOR_INVALID", link


def inspect_reads(text, owner, source):
    """Resolve simple constant paths at read sites. Flag uncertain fallbacks."""
    import ast

    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        yield exc.lineno, "PYTHON_SYNTAX_ERROR", exc.msg
        return
    bindings = {"__file__": source}
    dynamic = set()
    suspect = re.compile(r"fallback|repo(?:sitory)?_root|__file__|['\"](?:docs|tests|scripts)(?:/|['\"])", re.I)

    def path_of(expr):
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            return Path(expr.value.replace("\\", "/"))
        if isinstance(expr, ast.Name):
            return bindings.get(expr.id)
        if (isinstance(expr, ast.Subscript) and isinstance(expr.value, ast.Attribute)
                and expr.value.attr == "parents" and isinstance(expr.slice, ast.Constant)
                and type(expr.slice.value) is int):
            base = path_of(expr.value.value)
            if base and 0 <= expr.slice.value < len(base.parents):
                return base.parents[expr.slice.value]
        if isinstance(expr, ast.Attribute) and expr.attr == "parent":
            base = path_of(expr.value)
            return base.parent if base else None
        if isinstance(expr, ast.Call):
            if isinstance(expr.func, ast.Name) and expr.func.id == "Path" and expr.args:
                return path_of(expr.args[0])
            if isinstance(expr.func, ast.Attribute) and expr.func.attr == "resolve":
                return path_of(expr.func.value)
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Div):
            left, right = path_of(expr.left), path_of(expr.right)
            return left / right if left and right else None
        return None

    for node in sorted(ast.walk(tree), key=lambda n: getattr(n, "lineno", 0)):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    bindings[target.id] = path_of(node.value)
                    if suspect.search(ast.unparse(node.value)):
                        dynamic.add(target.id)
                    else:
                        dynamic.discard(target.id)
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if isinstance(func, ast.Attribute) and func.attr in {"open", "read_text", "read_bytes"}:
            expr = func.value
        elif isinstance(func, ast.Name) and func.id in {"open", "read", "read_json"} and node.args:
            expr = node.args[0]
        else:
            continue
        path = path_of(expr)
        if path is not None:
            target = (owner / path).resolve()
            if not target.is_relative_to(owner) or (DEV_PATH.search(path.as_posix()) and not target.is_file()):
                yield node.lineno, "RUNTIME_READ_ESCAPE", str(path)
            elif not target.is_file():
                yield node.lineno, "RUNTIME_READ_MISSING", str(path)
        elif suspect.search(ast.unparse(expr)) or any(
                isinstance(part, ast.Name) and part.id in dynamic for part in ast.walk(expr)):
            yield node.lineno, "REVIEW_DYNAMIC_READ", ast.unparse(expr)


INSTRUCTION_FIELD = re.compile(
    r'"(?:template|method|command|instruction|prompt|resource_path)"\s*:\s*("(?:[^"\\]|\\.)*")')


def manifest_instructions(text):
    """Extract string values without mistaking adjacent JSON provenance for a command."""
    for match in INSTRUCTION_FIELD.finditer(text):
        try:
            value = json.loads(match.group(1))
        except ValueError:
            continue
        yield text.count("\n", 0, match.start(1)) + 1, value


def runtime_findings(skills):
    """Return collection-relative locations, stable across detached installs."""
    skills = skills.resolve()
    for entry in sorted(skills.glob("*/SKILL.md")):
        owner = entry.parent
        for source in sorted(owner.rglob("*")):
            if source.suffix not in {".md", ".py", ".sh", ".ps1", ".json", ".yaml", ".yml", ".toml"} or not source.is_file():
                continue
            name = source.relative_to(skills).as_posix()
            if not source.resolve().is_relative_to(owner):
                yield f"{name}:1: RESOURCE_ESCAPE"
                continue
            inspect = inspect_reads if source.suffix == ".py" else inspect_instructions
            text = source.read_text(encoding="utf-8")
            if source.suffix == ".json":
                for number, value in manifest_instructions(text):
                    for _, code, evidence in inspect_instructions("instruction: " + value, owner, source):
                        yield f"{name}:{number}: {code}: {evidence}"
                continue
            if source.suffix in {".yaml", ".yml", ".toml"}:
                # Only instruction-bearing fields, never source or project metadata.
                text = "\n".join(line if re.search(
                    r'["\']?(?:template|method|command|instruction|prompt|resource_path)["\']?\s*[:=]', line)
                    else "" for line in text.splitlines())
            for line, code, evidence in inspect(text, owner, source):
                yield f"{name}:{line}: {code}: {evidence}"


def audit_runtime(skills, baseline=None):
    """Compare only against an explicit, separate snapshot. Never exempt a file."""
    from collections import Counter

    previous = Counter()
    if baseline is not None:
        if baseline.resolve() == skills.resolve() or not any(baseline.glob("*/SKILL.md")):
            raise ValueError("expected a separate populated baseline skill collection")
        previous.update(runtime_findings(baseline))
    for finding in runtime_findings(skills):
        name, number, detail = finding.split(":", 2)
        state = "REVIEW" if detail.startswith(" REVIEW_") else "ERROR"
        if previous[finding]:
            old = (baseline / name).read_bytes().splitlines()
            new = (skills / name).read_bytes().splitlines()
            if old[int(number)-1] == new[int(number)-1]:
                previous[finding] -= 1
                state = "EXISTING_" + state
        yield state, finding


def ci_base(root):
    """Only the actual checkout has an event base. Fixture repositories stay independent."""
    import os

    workspace = os.environ.get("GITHUB_WORKSPACE")
    if not workspace or Path(workspace).resolve() != root or os.environ.get("GITHUB_ACTIONS") != "true":
        return None
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    base = event.get("pull_request", {}).get("base", {}).get("sha") or event.get("before")
    if not base or base == "0" * 40:
        return None
    if not re.fullmatch("[a-f0-9]{40}", base):
        raise ValueError("invalid event base SHA")
    return base


def compare_checkout(root, base):
    """Read the event's exact parent tree without checking out or running its code."""
    import subprocess
    import tarfile
    import tempfile

    def git(*args, **kwargs):
        return subprocess.run(["git", *args], cwd=root, check=True, timeout=90, **kwargs)

    try:
        git("cat-file", "-e", base + "^{commit}", stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        # actions/checkout normally provides only one commit. No branch or remote ref updates.
        git("fetch", "--no-tags", "--no-write-fetch-head", "--no-recurse-submodules",
            "--depth=1", "origin", base)
    with tempfile.TemporaryDirectory() as folder:
        archive = Path(folder) / "base.tar"
        git("archive", "--format=tar", "--output=" + str(archive), base, ".agents/skills")
        with tarfile.open(archive) as stream:
            stream.extractall(folder, filter="data")
        return list(audit_runtime(root / ".agents/skills", Path(folder) / ".agents/skills"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--skills-dir", type=Path, help="技能集合目录；默认 <repo>/.agents/skills")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--structure-only", action="store_true", help="仅验原有引用结构，不判运行时自足性")
    mode.add_argument("--baseline-skills-dir", type=Path, help="独立基线技能快照，仍逐项报告历史问题")
    args = parser.parse_args()
    skills_dir = args.skills_dir.expanduser().resolve() if args.skills_dir else None
    errors = validate_repository(args.repo, skills_dir)
    if args.structure_only:
        if errors:
            print("\n".join(errors))
            return 1
        print("STRUCTURE ONLY: active skill IDs, references and anchors valid. Runtime audit not run.")
        return 0
    pending = False
    try:
        base = None if skills_dir or args.baseline_skills_dir else ci_base(args.repo.resolve())
        if base:
            print(f"Runtime change audit against {base}")
            findings = compare_checkout(args.repo.resolve(), base)
        else:
            findings = list(audit_runtime(skills_dir or args.repo / ".agents/skills", args.baseline_skills_dir))
    except ValueError as exc:
        parser.error(str(exc))
    for state, finding in findings:
        if state == "ERROR":
            errors.append(finding)
        else:
            print(state, finding)
            if not state.startswith("EXISTING_"):
                pending = True
    if errors:
        print("\n".join(errors))
        print(f"FAILED: {len(errors)} skill reference/isolation violation(s)")
        return 1
    if pending:
        print("INCOMPLETE: review outstanding runtime dependencies")
        return 2
    if findings:
        print("No new violations. Existing findings above remain open; full runtime audit incomplete.")
        return 0
    print("PASS: active skill IDs, logical resource references, anchors, and A/B runtime isolation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
