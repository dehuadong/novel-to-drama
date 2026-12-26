"""B-owned runtime module resolver with installation-layout discovery."""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
import re

# Import order is explicit: each module's top-level imports are satisfied by
# earlier registrations. Values are (skill ID, internal module filename).
_REGISTERED_MODULES = {
    "production_state": ("storyboard-director", "production_state.py"),
    "production_records": ("storyboard-director", "production_records.py"),
    "production_migration": ("storyboard-director", "production_migration.py"),
    "production_resources": ("storyboard-director", "production_resources.py"),
    "production_project": ("storyboard-director", "production_project.py"),
    "production_recovery": ("storyboard-director", "production_recovery.py"),
    "production_validation": ("storyboard-director", "production_validation.py"),
    "production_storyboard": ("storyboard-development", "production_storyboard.py"),
    "production_video": ("shot-prompt-design", "production_video.py"),
    "production_audio": ("audio-editing-design", "production_audio.py"),
    "production_package": ("ai-production-prompt-development", "production_package.py"),
    "production_templates": ("visual-asset-prompt-design", "production_templates.py"),
    "production_preview": ("storyboard-development", "production_preview.py"),
    "production_compile": ("storyboard-director", "production_compile.py"),
    "n2d_style_library": ("visual-asset-prompt-design", "style_library.py"),
}

_LOAD_ORDER = tuple(_REGISTERED_MODULES)
_SKILL_NAME = re.compile(r"(?m)^name:\s*([a-z0-9-]+)\s*$")


def _declared_skill_id(skill_root: Path) -> str | None:
    skill_file = skill_root / "SKILL.md"
    if not skill_file.is_file():
        return None
    match = _SKILL_NAME.search(skill_file.read_text(encoding="utf-8"))
    return match.group(1) if match else None


def skill_root() -> Path:
    """Return the actual root of the installed storyboard-director package."""
    candidate = Path(__file__).resolve().parent.parent
    declared = _declared_skill_id(candidate)
    if declared != "storyboard-director":
        raise RuntimeError(
            f"SKILL_ID_MISMATCH: expected storyboard-director, found {declared!r} at {candidate}"
        )
    return candidate


def skills_dir() -> Path:
    """Return the parent directory containing sibling skill packages."""
    return skill_root().parent.resolve()


def resolve_skill_root(skill_id: str, *, collection: Path | None = None) -> Path:
    """Resolve a sibling skill by canonical ID, never by repository layout."""
    if not isinstance(skill_id, str) or not re.fullmatch(r"[a-z0-9-]+", skill_id):
        raise RuntimeError(f"INVALID_SKILL_ID: {skill_id!r}")
    base = (collection or skills_dir()).resolve()
    candidate = (base / skill_id).resolve()
    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise RuntimeError(f"SKILL_PATH_ESCAPE: {skill_id}") from exc
    if not candidate.is_dir():
        raise RuntimeError(f"SKILL_NOT_FOUND: {skill_id}")
    declared = _declared_skill_id(candidate)
    if declared != skill_id:
        raise RuntimeError(f"SKILL_ID_MISMATCH: expected {skill_id}, found {declared!r}")
    return candidate


def resolve_skill_resource(reference: str, *, collection: Path | None = None) -> Path:
    """Resolve a logical '<skill-id>/<relative-path>' resource reference safely."""
    if not isinstance(reference, str) or not reference.strip():
        raise RuntimeError("INVALID_SKILL_RESOURCE: expected nonempty logical reference")
    raw = Path(reference)
    if raw.is_absolute() or any(part in ("", ".", "..") for part in raw.parts) or len(raw.parts) < 2:
        raise RuntimeError(f"SKILL_RESOURCE_PATH_INVALID: {reference}")
    owner = resolve_skill_root(raw.parts[0], collection=collection)
    target = (owner / Path(*raw.parts[1:])).resolve()
    try:
        target.relative_to(owner)
    except ValueError as exc:
        raise RuntimeError(f"SKILL_RESOURCE_PATH_ESCAPE: {reference}") from exc
    if not target.is_file():
        raise RuntimeError(f"SKILL_RESOURCE_NOT_FOUND: {reference}")
    return target


def repository_root() -> Path:
    """Locate the project root independently from the skill collection directory."""
    configured = os.environ.get("N2D_REPOSITORY_ROOT")
    if configured:
        candidate = Path(configured).expanduser().resolve()
        if not candidate.is_dir():
            raise RuntimeError(f"REPOSITORY_ROOT_NOT_FOUND: {candidate}")
        return candidate
    current = skill_root()
    for candidate in current.parents:
        marker = candidate / ".git"
        if marker.exists():
            return candidate
    raise RuntimeError(
        "REPOSITORY_ROOT_NOT_FOUND: set N2D_REPOSITORY_ROOT when skills are installed outside a Git worktree"
    )


def _registered_path(module_name: str) -> Path:
    registration = _REGISTERED_MODULES.get(module_name)
    if registration is None:
        raise RuntimeError(f"UNKNOWN_RUNTIME_MODULE: {module_name}")
    skill_id, filename = registration
    if Path(filename).name != filename or filename in ("", ".", ".."):
        raise RuntimeError(f"RUNTIME_MODULE_PATH_ESCAPE: {module_name}")
    owner = resolve_skill_root(skill_id)
    scripts_root = (owner / "scripts").resolve()
    target = (scripts_root / filename).resolve()
    try:
        scripts_root.relative_to(owner)
        target.relative_to(scripts_root)
    except ValueError as exc:
        raise RuntimeError(f"RUNTIME_MODULE_PATH_ESCAPE: {module_name}") from exc
    if not target.is_file():
        raise RuntimeError(f"RUNTIME_MODULE_NOT_FOUND: {skill_id}/scripts/{filename}")
    return target


def load_registered_module(module_name: str):
    """Load one explicitly registered module without modifying sys.path."""
    path = _registered_path(module_name)
    existing = sys.modules.get(module_name)
    if existing is not None:
        existing_file = getattr(existing, "__file__", None)
        if not existing_file or Path(existing_file).resolve() != path:
            raise RuntimeError(f"RUNTIME_MODULE_IDENTITY_CONFLICT: {module_name}")
        return existing
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"RUNTIME_MODULE_UNLOADABLE: {module_name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except Exception:
        sys.modules.pop(module_name, None)
        raise
    return module


class RegistrationError(RuntimeError):
    """Identify the failed registration even when its own import failed."""

    def __init__(self, name, cause):
        skill, filename = _REGISTERED_MODULES[name]
        self.name = name
        self.expected = f"{skill}/scripts/{filename}"
        self.loaded = getattr(sys.modules.get(name), "__file__", None)
        self.cause = type(cause).__name__
        super().__init__(str(cause))


def load_registered_modules() -> None:
    """Load B's declared runtime dependencies in deterministic order."""
    for module_name in _LOAD_ORDER:
        try:
            load_registered_module(module_name)
        except (RuntimeError, ImportError, OSError, SyntaxError, ValueError) as exc:
            raise RegistrationError(module_name, exc) from exc
