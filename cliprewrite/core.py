"""Clipboard access, monitoring, and text rewriting."""

from __future__ import annotations

import threading
from collections.abc import Mapping
from typing import Callable, Optional


class ClipboardError(RuntimeError):
    """Raised when the system clipboard cannot be read or written."""


def _get_clipboard():
    """Load pyperclip only when clipboard access is requested."""
    try:
        import pyperclip
    except ImportError as exc:
        raise ClipboardError(
            "Clipboard support requires pyperclip. Reinstall ClipRewrite."
        ) from exc
    return pyperclip


def paste() -> str:
    """Return the current text contents of the system clipboard.

    Raises ClipboardError if the clipboard cannot be accessed.
    """
    clipboard = _get_clipboard()
    try:
        return clipboard.paste()
    except clipboard.PyperclipException as exc:
        raise ClipboardError(str(exc)) from exc


def copy(text: str) -> None:
    """Replace the current system clipboard contents with text.

    Raises TypeError if text is not a string, or ClipboardError if the
    clipboard cannot be accessed.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    clipboard = _get_clipboard()
    try:
        clipboard.copy(text)
    except clipboard.PyperclipException as exc:
        raise ClipboardError(str(exc)) from exc


def rewrite_text(text: str, replacements: Mapping[str, str], *, ignore_case: bool = False) -> str:
    """Return text with each matching substring replaced.

    Replacements are applied in mapping order. Matching is case-sensitive unless
    ignore_case=True. Empty search strings are rejected.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    result = text
    for search, replacement in replacements.items():
        if not isinstance(search, str) or not isinstance(replacement, str):
            raise TypeError("replacement keys and values must be strings")
        if search == "":
            raise ValueError("search strings cannot be empty")

        if ignore_case:
            import re
            result = re.sub(
                re.escape(search),
                lambda _match: replacement,
                result,
                flags=re.IGNORECASE,
            )
        else:
            result = result.replace(search, replacement)
    return result


class ClipboardWatcher:
    """Monitor the current user's clipboard and rewrite matching text.

    The watcher only reads and writes the clipboard belonging to the process's
    current desktop session. It does not access remote devices or clipboard
    histories. Call start() explicitly to begin monitoring.
    """

    def __init__(
        self,
        replacements: Mapping[str, str],
        *,
        interval: float = 0.25,
        ignore_case: bool = False,
        on_replace: Optional[Callable[[str, str], None]] = None,
        backend=None,
    ):
        if interval < 0.05:
            raise ValueError("interval must be at least 0.05 seconds")
        if not replacements:
            raise ValueError("provide at least one replacement rule")
        rewrite_text("", replacements, ignore_case=ignore_case)

        self.replacements = dict(replacements)
        self.interval = interval
        self.ignore_case = ignore_case
        self.on_replace = on_replace
        self._backend = backend
        self._stop_event = threading.Event()
        self._thread = None
        self._last_seen = None

    def _clipboard(self):
        if self._backend is not None:
            return self._backend
        return _get_clipboard()

    def run(self):
        """Run monitoring in the current thread until stop() is called."""
        clipboard = self._clipboard()
        self._stop_event.clear()
        try:
            self._last_seen = clipboard.paste()
            while not self._stop_event.wait(self.interval):
                current = clipboard.paste()
                if not isinstance(current, str) or current == self._last_seen:
                    continue

                self._last_seen = current
                rewritten = rewrite_text(
                    current, self.replacements, ignore_case=self.ignore_case
                )
                if rewritten != current:
                    clipboard.copy(rewritten)
                    self._last_seen = rewritten
                    if self.on_replace is not None:
                        self.on_replace(current, rewritten)
        finally:
            self._stop_event.set()

    def start(self):
        """Start monitoring in a background daemon thread."""
        if self._thread is not None and self._thread.is_alive():
            return self
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self.run, name="ClipRewrite", daemon=True
        )
        self._thread.start()
        return self

    def stop(self, *, wait: bool = True, timeout: Optional[float] = 2.0):
        """Stop monitoring. By default, wait briefly for the watcher to exit."""
        self._stop_event.set()
        if wait and self._thread is not None and self._thread is not threading.current_thread():
            self._thread.join(timeout=timeout)
        return self

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc, tb):
        self.stop()


def watch(
    replacements: Mapping[str, str],
    *,
    interval: float = 0.25,
    ignore_case: bool = False,
    on_replace: Optional[Callable[[str, str], None]] = None,
) -> ClipboardWatcher:
    """Start a background clipboard watcher and return its controller."""
    return ClipboardWatcher(
        replacements,
        interval=interval,
        ignore_case=ignore_case,
        on_replace=on_replace,
    ).start()
