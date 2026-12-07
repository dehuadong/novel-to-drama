"""Shared text-compilation dispatch for N2D production stages.

Only the P12 video compiler is enabled in I04-C. Additional media/package
compilers are registered by their own implementation batches.
"""
from n2d_core import ConfigError
from n2d_video import compile_video


def compile_prompt(kind, payload):
    if kind == "video":
        return compile_video(payload)
    raise ConfigError("UNSUPPORTED_COMPILE_KIND", str(kind))
