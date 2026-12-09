import unittest

from homophonulator import Homophonulator, TransformStats, match_case, transform


class MatchCaseTests(unittest.TestCase):
    def test_lower(self):
        self.assertEqual(match_case("sea", "see"), "see")

    def test_title(self):
        self.assertEqual(match_case("Sea", "see"), "See")

    def test_upper(self):
        self.assertEqual(match_case("SEA", "see"), "SEE")

    def test_single_capital(self):
        self.assertEqual(match_case("I", "eye"), "Eye")


class TransformTests(unittest.TestCase):
    def setUp(self):
        self.homophonulator = Homophonulator(seed=0)

    def test_every_eligible_word_is_replaced(self):
        text = "The sea is in the hall and I ate a pear."
        words = self.homophonulator.transform(text).split()
        self.assertEqual(len(words), len(text.split()))
        for original in ["sea", "hall", "I", "ate", "pear"]:
            self.assertNotIn(original, words)
        for untouched in ["The", "is", "the", "and", "a"]:
            self.assertIn(untouched, words)

    def test_words_without_homophones_are_untouched(self):
        self.assertEqual(
            self.homophonulator.transform("zebra giraffe"), "zebra giraffe"
        )
        self.assertEqual(self.homophonulator.transform(""), "")

    def test_punctuation_and_whitespace_are_preserved(self):
        text = "Sea,\ttea!\n\n  Sole?  "
        result = self.homophonulator.transform(text)
        self.assertEqual(result, "See,\ttee!\n\n  Soul?  ")

    def test_capitalisation_is_preserved(self):
        self.assertEqual(self.homophonulator.transform("Sea"), "See")
        self.assertEqual(self.homophonulator.transform("SEA"), "SEE")

    def test_multi_word_homophones(self):
        result = self.homophonulator.transform("They're")
        self.assertIn(result, {"There", "Their"})
        self.assertEqual(self.homophonulator.transform("don't"), "don't")

    def test_curly_apostrophes_are_understood(self):
        self.assertIn(
            self.homophonulator.transform("They\u2019re"), {"There", "Their"}
        )

    def test_non_ascii_words_are_left_alone(self):
        self.assertEqual(self.homophonulator.transform("café"), "café")

    def test_seed_makes_output_reproducible(self):
        text = "there is a hole in my sole and it is not an idle tale"
        self.assertEqual(
            transform(text, seed=7),
            transform(text, seed=7),
        )

    def test_different_seeds_explore_the_choices(self):
        text = "there is a hole in my sole and it is not an idle tale"
        self.assertGreater(len({transform(text, seed=seed) for seed in range(20)}), 1)

    def test_all_alternatives_of_a_group_are_reachable(self):
        seen = {transform("pair", seed=seed) for seed in range(40)}
        self.assertEqual(seen, {"pare", "pear"})

    def test_rate_zero_is_identity(self):
        text = "The sea is in the hall."
        self.assertEqual(Homophonulator(seed=0, rate=0.0).transform(text), text)

    def test_partial_rate_replaces_some_words(self):
        text = " ".join(["sea"] * 40)
        result = Homophonulator(seed=0, rate=0.5).transform(text)
        replaced = result.split().count("see")
        self.assertTrue(0 < replaced < 40, replaced)

    def test_rate_is_validated(self):
        with self.assertRaises(ValueError):
            Homophonulator(rate=1.5)

    def test_stats_are_reported(self):
        result, stats = self.homophonulator.transform_with_stats("The sea and zebra")
        self.assertNotIn("sea", result.split())
        self.assertEqual(stats, TransformStats(tokens=4, eligible=1, replaced=1))

    def test_stats_accumulate(self):
        self.assertEqual(
            TransformStats(1, 2, 3) + TransformStats(4, 5, 6),
            TransformStats(5, 7, 9),
        )


if __name__ == "__main__":
    unittest.main()
