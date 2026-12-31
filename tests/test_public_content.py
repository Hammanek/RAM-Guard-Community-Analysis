import json
import unittest
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]


class PublicContentTests(unittest.TestCase):
    def read_public_file(self, relative_path):
        path = REPOSITORY / relative_path
        self.assertTrue(path.is_file(), f"Missing public file: {relative_path}")
        return path.read_text(encoding="utf-8")

    def test_release_identity_and_artifacts(self):
        data = json.loads(self.read_public_file("evidence/release-v14.5.237.json"))

        self.assertEqual(data["schema_version"], 1)
        self.assertEqual(data["project"], "RAM-Guard-Community-Analysis")
        self.assertTrue(data["unofficial"])
        self.assertEqual(data["analyzed_version"], "v14.5.237")
        self.assertEqual(data["repository_head"], "98264ad")
        self.assertEqual(data["analyzed_date"], "2026-12-31")
        self.assertEqual(data["upstream"], "https://github.com/Spankycze/RAM-Guard")

        expected_artifacts = [
            (
                "RAM_Guard_Setup.exe",
                16463872,
                "d7421d155c409e932cbb4853a03418ced2bace02ee4cb279aba46447f2e26f76",
            ),
            (
                "resource-101.exe",
                1505280,
                "047e6ea4845d34a80ee5b747d03b8cad6aaac822fdbd8a0a6bde6d12cb8051d6",
            ),
            (
                "resource-187.exe",
                30418432,
                "5993f11ec12131f2f7614e25f34c395b8294c751ff98fa978f7e74b8c824de3b",
            ),
        ]
        actual_artifacts = [
            (artifact["name"], artifact["size_bytes"], artifact["sha256"])
            for artifact in data["artifacts"]
        ]
        self.assertEqual(actual_artifacts, expected_artifacts)
        for artifact in data["artifacts"]:
            self.assertIn("public_label", artifact)
            self.assertEqual(
                artifact["release_url"],
                "https://github.com/Spankycze/RAM-Guard/releases/tag/v14.5.237",
            )

        self.assertEqual(
            data["analysis_coverage"],
            {
                "installer": {"selected": 1341, "written": 1107, "external": 234, "failed": 0},
                "runtime": {"selected": 2081, "written": 1780, "external": 287, "failed": 14},
            },
        )

    def test_overview_and_install_doc_cover_actual_behavior(self):
        overview = self.read_public_file("docs/01-co-program-dela.md")
        for expected in (
            "EmptyWorkingSet",
            "Restart Manager",
            "adblock",
            "proxy",
            "Native Messaging",
            "Kilo Gateway",
            "statické analýzy",
        ):
            self.assertIn(expected, overview)

        install = self.read_public_file("docs/02-instalace-a-beh-na-pozadi.md").lower()
        for expected in (
            "requireadministrator",
            "program files",
            "currentversion\\run",
            "--backgroundshort",
            "com.ramguard.bridge",
            "native messaging",
            "notsigned",
            "neprozkouman",
        ):
            self.assertIn(expected, install)
        for cleanup_area in ("host", "proxy", "ca", "native messaging"):
            self.assertIn(cleanup_area, install)
        self.assertNotIn("odinstalace byla ověřena", install)

    def test_memory_doc_separates_measurement_from_proven_benefit(self):
        text = self.read_public_file("docs/03-pamet-a-procesy.md")
        lower = text.lower()

        for expected in (
            "EmptyWorkingSet",
            "OpenProcess(0x1100)",
            "PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_SET_QUOTA",
            "GetProcessMemoryInfo",
            "GetCurrentProcess",
            "TerminateProcess",
        ):
            self.assertIn(expected, text)
        for expected in (
            "před a po",
            "uvolněno",
            "page fault",
            "skutečný přínos nebyl měřen",
            "nebyl plně zmapován",
            "nezaručuje zrychlení",
            "learn.microsoft.com/en-us/windows/win32/api/psapi/nf-psapi-emptyworkingset",
        ):
            self.assertIn(expected, lower)

    def test_privacy_doc_preserves_detection_boundaries(self):
        text = self.read_public_file("docs/04-soukromi-a-sitova-komunikace.md")
        lower = text.lower()
        for expected in ("cookies.sqlite", "logins.json", "RmRegisterResources", "RmGetList"):
            self.assertIn(expected, text)
        for expected in (
            "pid",
            "obsah databází",
            "nebylo potvrzeno vypínání windows defenderu",
            "disableantispyware",
            "disablerealtimemonitoring",
            "hosts",
            "127.0.0.1:8877",
            "ram guard ca",
            "výchozí aktivace",
            "nebyla prokázána",
        ):
            self.assertIn(expected, lower)

    def test_network_doc_names_real_external_paths(self):
        text = self.read_public_file("docs/04-soukromi-a-sitova-komunikace.md")
        lower = text.lower()
        for expected in (
            "api.github.com/repos",
            "sha-256",
            "authenticode",
            "runas --silent",
            "ai-gateway.kilo.ai",
            "post /api/v1/chat/completions",
            "upstage/solar-mini-4-5-free",
            "temperature",
            "0,2",
            "max_tokens",
            "900",
            "dynamická část promptu",
            "nebyla plně rekonstruována",
        ):
            self.assertIn(expected, lower)

    def test_claims_table_preserves_bounded_negative_findings(self):
        text = self.read_public_file("docs/06-tvrzeni-vs-pozorovani.md").lower()
        for expected in (
            "100 % lokálně",
            "pouze chatgpt",
            "žádné zásahy",
            "optimalizace ram",
            "github",
            "kilo",
            "prewarm",
            "v analyzovaných cestách",
            "neškodnost",
            "nebyl spuštěn",
        ):
            self.assertIn(expected, text)

    def test_extension_doc_covers_beyond_chatgpt_behavior(self):
        text = self.read_public_file("docs/05-chatgpt-doplnak.md")
        lower = text.lower()
        for expected in (
            "https://*/*",
            "http://*/*",
            "chatgpt",
            "twitch",
            "youtube",
            "všechny karty",
            "originy navigací",
            "posledních pět",
            "storage.session",
            "20 minut",
            "90 sekund",
            "agregovaný stav",
            "security-report",
            "hostname",
            "opt-in",
            "45 sekund",
            "shrnutí konverzace",
            "schránky",
            "22 000 znaků",
            "32 chatů",
            "prewarm",
            "management",
            "declarativenetrequest",
            "discard",
            "freeze",
        ):
            self.assertIn(expected, lower)

    def test_extension_doc_preserves_bounded_negative_findings(self):
        text = self.read_public_file("docs/05-chatgpt-doplnak.md")
        lower = text.lower()
        for expected in (
            "formdirty",
            "pouze boolean",
            "prohledaných zdrojích",
            "webSocket".lower(),
            "sendbeacon",
            "kick",
            "aktivní injekce",
            "nebyla nalezena",
            "výchozím stavu",
            "nebylo nalezeno",
        ):
            self.assertIn(expected, lower)
        self.assertNotIn("žádná síťová komunikace neexistuje", lower)
        self.assertNotIn("žádná citlivá data se nikam neposílají", lower)

    def test_readme_is_unofficial_and_links_all_chapters(self):
        text = self.read_public_file("README.md")
        lower = text.lower()
        for expected in (
            "neoficiální",
            "v14.5.237",
            "requireadministrator",
            "autostart",
            "emptyworkingset",
            "github",
            "kilo",
            "prewarm",
            "twitch",
            "youtube",
            "native messaging",
            "není důkaz neškodnosti",
        ):
            self.assertIn(expected, lower)
        chapters = (
            "docs/01-co-program-dela.md",
            "docs/02-instalace-a-beh-na-pozadi.md",
            "docs/03-pamet-a-procesy.md",
            "docs/04-soukromi-a-sitova-komunikace.md",
            "docs/05-chatgpt-doplnak.md",
            "docs/06-tvrzeni-vs-pozorovani.md",
            "docs/07-metodika-a-meze.md",
            "docs/08-rekonstrukce-a-licence.md",
        )
        for chapter in chapters:
            self.assertEqual(text.count(f"]({chapter})"), 1, chapter)
        self.assertEqual(text.count("](evidence/release-v14.5.237.json)"), 1)

    def test_methodology_has_actual_coverage_and_execution_limits(self):
        text = self.read_public_file("docs/07-metodika-a-meze.md").lower()
        for expected in (
            "rgc1",
            "lzms",
            "1 341",
            "1 107",
            "234",
            "0 selhání",
            "2 081",
            "1 780",
            "287",
            "14 selhání",
            "nebyl spuštěn žádný instalátor",
            "žádný antivirový verdikt",
            "nebyla nahrána",
            "negativní nález",
            "prokázaná absence",
            "není původní zdrojový kód",
        ):
            self.assertIn(expected, text)

    def test_reconstruction_doc_preserves_legal_and_build_boundaries(self):
        text = self.read_public_file("docs/08-rekonstrukce-a-licence.md").lower()
        for expected in (
            "pseudokód",
            "není připravený ke kompilaci",
            "cargo.toml",
            "cargo.lock",
            "30 418 432",
            "rune ui",
            "nebylo dekompilováno",
            "license",
            "copying",
            "notice",
            "autor",
            "cc by 4.0",
            "přispěvatelé projektu ram-guard-community-analysis",
            "pouze na nový vlastní obsah",
        ):
            self.assertIn(expected, text)

    def test_all_planned_public_files_exist(self):
        for relative_path in (
            "README.md",
            "LICENSE",
            "THIRD_PARTY_NOTICES.md",
            "docs/01-co-program-dela.md",
            "docs/02-instalace-a-beh-na-pozadi.md",
            "docs/03-pamet-a-procesy.md",
            "docs/04-soukromi-a-sitova-komunikace.md",
            "docs/05-chatgpt-doplnak.md",
            "docs/06-tvrzeni-vs-pozorovani.md",
            "docs/07-metodika-a-meze.md",
            "docs/08-rekonstrukce-a-licence.md",
            "evidence/release-v14.5.237.json",
        ):
            self.assertTrue((REPOSITORY / relative_path).is_file(), relative_path)

    def test_kilo_ai_is_not_labeled_opt_in_without_evidence(self):
        text = self.read_public_file("README.md").lower()
        self.assertNotIn("kilo ai (opt-in", text)
        self.assertIn("aktivace za běhu neověřena", text)

    def test_third_party_notice_identifies_documented_developer(self):
        text = self.read_public_file("THIRD_PARTY_NOTICES.md").lower()
        self.assertIn("vývojář dle upstream dokumentace", text)
        self.assertIn("spankycze", text)


if __name__ == "__main__":
    unittest.main()
