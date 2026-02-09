import unittest

from kit_core.converter import hebrew_text_to_kit_core
from kit_core.lexicon_families import build_lexicon


class ConverterAlefApostropheTests(unittest.TestCase):
    def test_key_examples(self):
        self.assertEqual(hebrew_text_to_kit_core("אדם"), "a'dam")
        self.assertEqual(hebrew_text_to_kit_core("אין"), "e'n")

    def test_no_regression_for_lexicon_entries_with_apostrophe(self):
        lexicon = build_lexicon()
        apostrophe_entries = {he: kit for he, kit in lexicon.items() if isinstance(kit, str) and "'" in kit}

        self.assertTrue(apostrophe_entries, "Expected at least one apostrophe entry in lexicon")

        for hebrew_word, expected in apostrophe_entries.items():
            with self.subTest(word=hebrew_word):
                self.assertEqual(hebrew_text_to_kit_core(hebrew_word), expected)


if __name__ == "__main__":
    unittest.main()
