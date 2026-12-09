import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def run_cli(*args, stdin=""):
    return subprocess.run(
        [sys.executable, "-m", "homophonulator", *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )


class CliTests(unittest.TestCase):
    def test_transforms_standard_input(self):
        result = run_cli("--seed", "3", stdin="The sea is calm.\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("sea", result.stdout)
        self.assertTrue(result.stdout.endswith(".\n"))

    def test_transforms_a_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "in.txt"
            source.write_text("My sole is bare.\n", encoding="utf-8")
            result = run_cli("--seed", "3", str(source))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("sole", result.stdout)
        self.assertNotIn("bare", result.stdout)

    def test_writes_to_an_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "out.txt"
            result = run_cli("--seed", "3", "-o", str(target), stdin="A sea.\n")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "")
            self.assertNotIn("sea", target.read_text(encoding="utf-8"))

    def test_missing_file_fails(self):
        result = run_cli("does-not-exist.txt")
        self.assertEqual(result.returncode, 1)
        self.assertIn("does-not-exist.txt", result.stderr)

    def test_groups_are_listed(self):
        result = run_cli("--groups")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("sea, see", result.stdout)
        self.assertIn("their, there, they're", result.stdout)

    def test_groups_honour_dialect_flag(self):
        self.assertNotIn("ant, aunt", run_cli("--groups").stdout)
        self.assertIn("ant, aunt", run_cli("--groups", "--dialect").stdout)

    def test_stats_go_to_standard_error(self):
        result = run_cli("--stats", "--seed", "1", stdin="The sea\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("replaced 1 of 2 words", result.stderr)

    def test_rate_must_be_a_fraction(self):
        result = run_cli("--rate", "2", stdin="sea\n")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--rate", result.stderr)

    def test_rate_zero_passes_text_through(self):
        result = run_cli("--rate", "0", stdin="The sea.\n")
        self.assertEqual(result.stdout, "The sea.\n")

    def test_seed_is_reproducible(self):
        first = run_cli("--seed", "42", stdin="The sea is in the hall.\n")
        second = run_cli("--seed", "42", stdin="The sea is in the hall.\n")
        self.assertEqual(first.stdout, second.stdout)

    def test_version(self):
        result = run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("homophonulator", result.stdout)


if __name__ == "__main__":
    unittest.main()
