"""ClipRewrite: access and rewrite text in your own desktop clipboard."""

from .core import ClipboardError, ClipboardWatcher, copy, paste, watch, rewrite_text

__all__ = [
    "ClipboardError",
    "ClipboardWatcher",
    "copy",
    "paste",
    "watch",
    "rewrite_text",
]
__version__ = "0.1.0"
