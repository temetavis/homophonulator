import unittest

from homophonulator import HomophoneSet, build_index, load_groups


class LoadGroupsTests(unittest.TestCase):
    def test_groups_are_loaded(self):
        groups = load_groups()
        self.assertGreater(len(groups), 400)
        for group in groups:
            self.assertGreaterEqual(len(group), 2, group)
            for word in group:
                self.assertEqual(word, word.lower(), group)

    def test_dialect_groups_are_opt_in(self):
        plain = load_groups()
        with_dialect = load_groups(include_dialect=True)
        self.assertGreater(len(with_dialect), len(plain))
        self.assertIn(("ant", "aunt"), with_dialect)
        self.assertNotIn(("ant", "aunt"), plain)


class BuildIndexTests(unittest.TestCase):
    def test_index_is_symmetric(self):
        index = build_index(load_groups(include_dialect=True))
        for word, alternatives in index.items():
            self.assertTrue(alternatives, word)
            self.assertNotIn(word, alternatives, word)
            for alternative in alternatives:
                self.assertIn(word, index[alternative], (word, alternative))

    def test_word_in_several_groups_gets_merged_alternatives(self):
        index = build_index(load_groups())
        self.assertEqual(set(index["read"]), {"red", "reed"})


class HomophoneSetTests(unittest.TestCase):
    def setUp(self):
        self.homophones = HomophoneSet.from_data()

    def test_alternatives(self):
        self.assertEqual(self.homophones.alternatives("sea"), ("see",))
        self.assertEqual(
            set(self.homophones.alternatives("there")), {"their", "they're"}
        )

    def test_lookup_is_case_insensitive(self):
        self.assertEqual(self.homophones.alternatives("Sea"), ("see",))
        self.assertEqual(
            self.homophones.alternatives("THERE"), self.homophones.alternatives("there")
        )

    def test_unknown_words_have_no_alternatives(self):
        self.assertEqual(self.homophones.alternatives("zebra"), ())
        self.assertNotIn("zebra", self.homophones)

    def test_dialect_pairs_can_be_switched_on(self):
        self.assertEqual(self.homophones.alternatives("vary"), ())
        dialect = HomophoneSet.from_data(include_dialect=True)
        self.assertEqual(dialect.alternatives("vary"), ("very",))

    def test_every_group_has_a_lookup_entry(self):
        for group in self.homophones.groups:
            for word in group:
                self.assertIn(word, self.homophones, group)


if __name__ == "__main__":
    unittest.main()
