import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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

    def test_missing_repository_is_not_a_success(self):
        missing = self.root / "definitely-missing-repository"

        errors = validate_repository(missing)
        self.assertTrue(any("does not exist" in error.lower() for error in errors))
        self.assertEqual(main([str(missing)]), 1)

    def test_file_as_repository_is_not_a_success(self):
        repository_file = self.write("not-a-directory.md", "# Not a directory")

        errors = validate_repository(repository_file)
        self.assertTrue(any("not a directory" in error.lower() for error in errors))
        self.assertEqual(main([str(repository_file)]), 1)

    def test_local_paths_in_extensionless_files_are_reported(self):
        self.write("LICENSE", "D:" + "\\download\\secret.txt")
        self.write(".gitignore", "C:" + "/Users/private/file.txt")

        errors = validate_repository(self.root)
        self.assertTrue(any("LICENSE" in error and "local path" in error for error in errors))
        self.assertTrue(any(".gitignore" in error and "local path" in error for error in errors))

    def test_upstream_artifact_types_are_reported(self):
        for relative_path, content in (
            ("upstream.xpi", b"xpi"),
            ("bundle.zip", b"zip"),
            ("image.png", b"not-real-image"),
            ("function.c", b"void FUN_140000000(void) {}"),
            ("payload.bin", b"unknown"),
            (".env", b"TOKEN=example"),
        ):
            with self.subTest(relative_path=relative_path), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / relative_path
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)

                errors = validate_repository(Path(directory))
                self.assertTrue(
                    any(relative_path in error and "public file type" in error for error in errors),
                    errors,
                )

    def test_sensitive_absolute_claims_are_reported(self):
        claims = (
            "RAM Guard nikdy nečte hesla",
            "Kick se určitě aktivuje",
            "RAM Guard vypíná Defender",
            "Odinstalace vše odstraní",
            "Kilo AI (opt-in funkce)",
        )
        for claim in claims:
            with self.subTest(claim=claim), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "guide.md").write_text(claim, encoding="utf-8")

                errors = validate_repository(root)
                self.assertTrue(any("absolute claim" in error for error in errors), errors)

    def test_quoted_third_party_claim_is_not_flagged_as_our_conclusion(self):
        self.write(
            "README.md",
            "| **„RAM Guard vypíná Defender“** | Vypnutí Defenderu nebylo potvrzeno. |\n",
        )

        self.assertFalse(any("Defender" in error for error in validate_repository(self.root)))

    def test_main_reports_read_errors(self):
        bad_path = self.write("bad.md", "# Cannot read")
        original_read_text = Path.read_text

        def controlled_failure(self, *args, **kwargs):
            if self == bad_path:
                raise OSError("simulated read failure")
            return original_read_text(self, *args, **kwargs)

        with patch.object(Path, "read_text", controlled_failure):
            self.assertEqual(main([str(self.root)]), 1)
            self.assertTrue(any("read error" in error for error in validate_repository(self.root)))


if __name__ == "__main__":
    unittest.main()
