"""ClipRewrite: rewrite matching text in your own desktop clipboard."""

from .core import ClipboardWatcher, watch, rewrite_text

__all__ = ["ClipboardWatcher", "watch", "rewrite_text"]
__version__ = "0.1.0"
