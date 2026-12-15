"""B-owned runtime module resolver.

Cross-skill modules are located by their registered skill identity and an
internal module filename. This resolver is intentionally local to
storyboard-director; it is not shared with drama-director.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

# Import order is explicit: each module's top-level imports are satisfied by
# earlier registrations. Values are (skill ID, internal script filename).
_REGISTERED_MODULES = {
    "production_state": ("storyboard-director", "production_state.py"),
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

# A deterministic topological order for the modules imported by the B runtime.
_LOAD_ORDER = tuple(_REGISTERED_MODULES)


def repository_root() -> Path:
    current = Path(__file__).resolve()
    for candidate in current.parents:
        marker = candidate / ".agents" / "skills" / "storyboard-director" / "SKILL.md"
        if marker.is_file():
            return candidate
    raise RuntimeError(
        "SKILL_ROOT_NOT_FOUND: cannot locate storyboard-director from this runtime"
    )


def _registered_path(module_name: str) -> Path:
    registration = _REGISTERED_MODULES.get(module_name)
    if registration is None:
        raise RuntimeError(f"UNKNOWN_RUNTIME_MODULE: {module_name}")
    skill_id, filename = registration
    root = repository_root()
    skill_root = (root / ".agents" / "skills" / skill_id).resolve()
    scripts_root = (skill_root / "scripts").resolve()
    target = (scripts_root / filename).resolve()
    try:
        target.relative_to(scripts_root)
    except ValueError as exc:
        raise RuntimeError(f"RUNTIME_MODULE_PATH_ESCAPE: {module_name}") from exc
    if not skill_root.is_dir():
        raise RuntimeError(f"SKILL_NOT_FOUND: {skill_id}")
    if not target.is_file():
        raise RuntimeError(
            f"RUNTIME_MODULE_NOT_FOUND: {skill_id}/scripts/{filename}"
        )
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


def load_registered_modules() -> None:
    """Load B's declared runtime dependencies in deterministic order."""
    for module_name in _LOAD_ORDER:
        load_registered_module(module_name)
