# ClipRewrite

**Rewrite matching text in your clipboard automatically.**

ClipRewrite is a small Python library that watches the text clipboard exposed to the current desktop session. When copied text contains one of your configured search strings, ClipRewrite replaces the matching text in the clipboard.

For example, copy `Hello there` and ClipRewrite can change the clipboard contents to `Hollo there`.

## Features

- Multiple replacement rules.
- Case-sensitive or case-insensitive matching.
- Replaces matching substrings inside longer text.
- Configurable clipboard polling interval.
- Optional callback when a replacement occurs.
- Start and stop the watcher programmatically.
- Context-manager support.
- Windows, macOS and Linux desktop support, subject to platform clipboard dependencies.

## Installation

Install the latest version directly from GitHub:

```bash
python -m pip install --upgrade git+https://github.com/CharlieNR/ClipReWrite.git
```

To install from a locally downloaded or cloned copy of the repository, run this from its root directory:

```bash
python -m pip install .
```

For development (editable install with the test dependency):

```bash
python -m pip install -e ".[dev]"
```

**Dependencies:** `pyperclip` is installed automatically by pip as part of ClipRewrite's declared dependencies. You do not need to install it separately.

## Direct clipboard access

ClipRewrite also provides simple functions for reading and writing the current
text clipboard:

```python
import cliprewrite

current_text = cliprewrite.paste()
cliprewrite.copy("Replacement text")
```

These functions use the same local desktop clipboard as the watcher. Clipboard
access errors are raised as `cliprewrite.ClipboardError`.

## Quick start

```python
import cliprewrite

watcher = cliprewrite.watch({
    "Hello": "Hollo"
})

try:
    input("ClipRewrite is active. Press Enter to stop. ")
finally:
    watcher.stop()
```

Keep this Python process running. When you copy text containing `Hello`, the clipboard is rewritten to contain `Hollo`.

## Multiple rules and options

```python
import cliprewrite

watcher = cliprewrite.watch(
    {
        "Hello": "Hollo",
        "colour": "color",
    },
    interval=0.2,
    ignore_case=False,
    on_replace=lambda before, after: print(
        f"Changed: {before!r} -> {after!r}"
    ),
)

try:
    input("Monitoring clipboard. Press Enter to stop. ")
finally:
    watcher.stop()
```

### Options

| Option | Description |
|---|---|
| `replacements` | Mapping of search strings to replacement strings. |
| `interval` | Time between clipboard checks, in seconds. Minimum: `0.05`. |
| `ignore_case` | If true, matching ignores letter case. |
| `on_replace` | Optional callback receiving the original and rewritten text. |

Rules are applied in mapping order. Search strings cannot be empty. Replacements apply to substrings, not only whole clipboard contents.

## Manual control

You can construct a watcher without starting it immediately:

```python
from cliprewrite import ClipboardWatcher

watcher = ClipboardWatcher({"Hello": "Hollo"})

watcher.start()
# Do other work...
watcher.stop()
```

Or use a context manager:

```python
from cliprewrite import ClipboardWatcher

with ClipboardWatcher({"Hello": "Hollo"}):
    input("Press Enter to stop monitoring. ")
```

## Platform support and limitations

ClipRewrite operates on the clipboard available to the Python process on the **same device and desktop session**.

- It does not synchronise or modify clipboards on other devices.
- It does not inspect clipboard history.
- It only handles text clipboard contents.
- It does not change text that has already been pasted into an application.
- The Python process must remain running while monitoring.
- On Linux, clipboard access may require a desktop clipboard utility such as `xclip`, `xsel`, or `wl-clipboard`, depending on the session.
- iOS and Android restrict background clipboard access; this package is not a mobile background service and does not bypass those restrictions.

Clipboard access is provided by [pyperclip](https://pypi.org/project/pyperclip/).

## Development

Run the tests with:

```bash
python -m unittest discover -s tests -v
```

## Licence

ClipRewrite is released under the MIT Licence. See [LICENSE](LICENSE).
