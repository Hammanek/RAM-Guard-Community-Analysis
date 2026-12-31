import tempfile
import unittest
from pathlib import Path

from tools.validate_repo import main, validate_repository


class ValidateRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def write(self, relative_path, content=""):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_valid_minimal_tree_passes(self):
        self.write("README.md", "[Guide](docs/guide.md#real-heading)\n[MS](https://example.com/)\n")
        self.write("docs/guide.md", "# Real heading\n")
        self.write("evidence/release.json", '{"version": 1}\n')

        self.assertEqual(validate_repository(self.root), [])

    def test_missing_relative_link_is_reported(self):
        self.write("guide.md", "[broken](missing.md)\n")

        self.assertIn("missing.md", "\n".join(validate_repository(self.root)))

    def test_missing_heading_fragment_is_reported(self):
        self.write("README.md", "[Guide](docs/guide.md#missing-heading)\n")
        self.write("docs/guide.md", "# Real heading\n")

        self.assertIn("missing-heading", "\n".join(validate_repository(self.root)))

    def test_forbidden_upstream_artifact_is_reported(self):
        self.write("payload.exe")
        self.write("decompiled/background.js")

        errors = validate_repository(self.root)
        self.assertTrue(any("payload.exe" in error for error in errors))
        self.assertTrue(any("background.js" in error for error in errors))

    def test_local_windows_path_is_reported(self):
        self.write("guide.md", "D:" + "\\download\\RAM-Guard\\secret.txt")

        self.assertTrue(any("local path" in error.lower() for error in validate_repository(self.root)))

    def test_invalid_json_is_reported(self):
        self.write("evidence/broken.json", '{"version": }\n')

        self.assertTrue(any("invalid json" in error.lower() for error in validate_repository(self.root)))

    def test_main_returns_one_on_invalid_tree(self):
        self.write("guide.md", "[broken](missing.md)\n")

        self.assertEqual(main([str(self.root)]), 1)
        (self.root / "missing.md").write_text("# Present\n", encoding="utf-8")
        self.assertEqual(main([str(self.root)]), 0)


if __name__ == "__main__":
    unittest.main()
