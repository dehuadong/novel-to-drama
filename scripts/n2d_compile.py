"""Shared text-compilation dispatch for N2D production stages."""
from n2d_core import ConfigError
from n2d_video import compile_video


def compile_prompt(kind, payload):
    if kind == "video":
        return compile_video(payload)
    if kind == "audio":
        from n2d_audio import compile_audio
        return compile_audio(payload)
    raise ConfigError("UNSUPPORTED_COMPILE_KIND", str(kind))
