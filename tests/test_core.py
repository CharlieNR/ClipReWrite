import unittest

from cliprewrite import ClipboardWatcher, rewrite_text


class FakeClipboard:
    def __init__(self, value=""):
        self.value = value

    def paste(self):
        return self.value

    def copy(self, value):
        self.value = value


class RewriteTests(unittest.TestCase):
    def test_substring_replacement(self):
        self.assertEqual(
            rewrite_text("Hello there", {"Hello": "Hollo"}),
            "Hollo there",
        )

    def test_multiple_replacements(self):
        self.assertEqual(
            rewrite_text("Hello colour", {"Hello": "Hollo", "colour": "color"}),
            "Hollo color",
        )

    def test_case_insensitive(self):
        self.assertEqual(
            rewrite_text("HELLO hello", {"hello": "hi"}, ignore_case=True),
            "hi hi",
        )

    def test_empty_search_rejected(self):
        with self.assertRaises(ValueError):
            rewrite_text("abc", {"": "x"})

    def test_non_string_input_rejected(self):
        with self.assertRaises(TypeError):
            rewrite_text(123, {"1": "2"})

    def test_watcher_rejects_too_fast_interval(self):
        with self.assertRaises(ValueError):
            ClipboardWatcher({"Hello": "Hollo"}, interval=0.01)

    def test_watcher_rejects_empty_rules(self):
        with self.assertRaises(ValueError):
            ClipboardWatcher({})

    def test_watcher_accepts_injected_backend(self):
        fake = FakeClipboard("Hello")
        watcher = ClipboardWatcher({"Hello": "Hollo"}, backend=fake)
        self.assertEqual(fake.paste(), "Hello")
        self.assertFalse(watcher.running)


if __name__ == "__main__":
    unittest.main()
