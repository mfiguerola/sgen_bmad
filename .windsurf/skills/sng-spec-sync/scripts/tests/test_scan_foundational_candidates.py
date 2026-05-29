"""
Unit tests for scan-foundational-candidates.py.

Run from skill root:
    python3 -m unittest discover -s scripts/tests
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory


SCRIPT_PATH = Path(__file__).resolve().parent.parent / "scan-foundational-candidates.py"
_spec = importlib.util.spec_from_file_location("scan_foundational_candidates", SCRIPT_PATH)
scan_module = importlib.util.module_from_spec(_spec)
sys.modules["scan_foundational_candidates"] = scan_module
_spec.loader.exec_module(scan_module)


class ClassifyConventionTests(unittest.TestCase):
    def test_prd_variants(self):
        self.assertEqual(scan_module.classify_convention(Path("PRD.md")), "prd")
        self.assertEqual(scan_module.classify_convention(Path("prd.md")), "prd")
        self.assertEqual(scan_module.classify_convention(Path("prd-v2.md")), "prd")

    def test_architecture_variants(self):
        self.assertEqual(scan_module.classify_convention(Path("architecture.md")), "architecture")
        self.assertEqual(scan_module.classify_convention(Path("arch.md")), "architecture")
        self.assertEqual(scan_module.classify_convention(Path("architecture-overview.md")), "architecture")

    def test_project_context(self):
        self.assertEqual(scan_module.classify_convention(Path("project-context.md")), "project-context")
        self.assertEqual(scan_module.classify_convention(Path("project_context.md")), "project-context")

    def test_design_system(self):
        self.assertEqual(scan_module.classify_convention(Path("design-system.md")), "design")
        self.assertEqual(scan_module.classify_convention(Path("design_system.md")), "design")

    def test_unrelated_filenames_return_empty(self):
        self.assertEqual(scan_module.classify_convention(Path("README.md")), "")
        self.assertEqual(scan_module.classify_convention(Path("story-1.md")), "")
        self.assertEqual(scan_module.classify_convention(Path("notes.md")), "")


class ExtractFrontmatterTypeTests(unittest.TestCase):
    def test_extracts_unquoted_type(self):
        head = "---\ntype: spec\nauthor: foo\n---\n\n# Title\n"
        self.assertEqual(scan_module.extract_frontmatter_type(head), "spec")

    def test_extracts_quoted_type(self):
        head = '---\ntype: "architecture"\n---\n\n# Title\n'
        self.assertEqual(scan_module.extract_frontmatter_type(head), "architecture")

    def test_returns_empty_when_no_frontmatter(self):
        head = "# Title\n\nNo frontmatter here.\n"
        self.assertEqual(scan_module.extract_frontmatter_type(head), "")

    def test_returns_empty_when_frontmatter_lacks_type(self):
        head = "---\nauthor: foo\ndate: 2026\n---\n\n# Title\n"
        self.assertEqual(scan_module.extract_frontmatter_type(head), "")


class ExtractFirstH1Tests(unittest.TestCase):
    def test_finds_h1_after_frontmatter(self):
        head = "---\ntype: spec\n---\n\n# Real Title\n\n## Sub\n"
        self.assertEqual(scan_module.extract_first_h1(head), "Real Title")

    def test_finds_h1_without_frontmatter(self):
        head = "# Architecture Overview\n\nText.\n"
        self.assertEqual(scan_module.extract_first_h1(head), "Architecture Overview")

    def test_returns_empty_when_no_h1(self):
        head = "Some text without heading.\n## Only h2\n"
        self.assertEqual(scan_module.extract_first_h1(head), "")


class KeywordMatchTests(unittest.TestCase):
    def test_english_keywords(self):
        self.assertEqual(scan_module.keyword_match("System Architecture", "en"), "architecture")
        self.assertEqual(scan_module.keyword_match("Data Model", "en"), "data model")

    def test_spanish_keywords(self):
        self.assertEqual(scan_module.keyword_match("Arquitectura del sistema", "es"), "arquitectura")
        self.assertEqual(scan_module.keyword_match("Modelo de datos", "es"), "modelo de datos")

    def test_unknown_language_falls_back_to_combined_set(self):
        # Unknown language → tries en + es combined.
        self.assertEqual(scan_module.keyword_match("Architecture", "fr"), "architecture")
        self.assertEqual(scan_module.keyword_match("Arquitectura del módulo", "fr"), "arquitectura")

    def test_no_match_returns_empty(self):
        self.assertEqual(scan_module.keyword_match("Random heading", "en"), "")
        self.assertEqual(scan_module.keyword_match("", "en"), "")


class LooksLikeNonFoundationalNameTests(unittest.TestCase):
    def test_story_path_segments(self):
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("docs/stories/story-1.md")))
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("story-1.md")))
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("docs/story/file.md")))

    def test_retro_variants(self):
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("docs/retro-2026.md")))
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("docs/retros/epic-1.md")))

    def test_changelog_and_other_disqualified(self):
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("CHANGELOG.md")))
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("deferred-work.md")))
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("sprint-status.md")))
        self.assertTrue(scan_module.looks_like_non_foundational_name(Path("lessons-learned.md")))

    def test_foundational_names_are_not_disqualified(self):
        self.assertFalse(scan_module.looks_like_non_foundational_name(Path("PRD.md")))
        self.assertFalse(scan_module.looks_like_non_foundational_name(Path("architecture.md")))
        self.assertFalse(scan_module.looks_like_non_foundational_name(Path("design-system.md")))


class FindAdrDirectoryTests(unittest.TestCase):
    def test_finds_in_planning_artifacts(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            planning = root / "planning"
            planning.mkdir()
            adrs = planning / "adrs"
            adrs.mkdir()
            (adrs / "adr-001-x.md").write_text("# ADR 1\n")
            (adrs / "adr-002-y.md").write_text("# ADR 2\n")
            (adrs / "README.md").write_text("not counted\n")
            path, count, status = scan_module.find_adr_directory(planning, root)
            self.assertEqual(path, str(adrs))
            self.assertEqual(count, 2)
            self.assertEqual(status, "found")

    def test_falls_back_to_project_root_adrs(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            planning = root / "planning"
            planning.mkdir()
            adrs = root / "adrs"
            adrs.mkdir()
            (adrs / "adr-001-x.md").write_text("# ADR 1\n")
            path, count, status = scan_module.find_adr_directory(planning, root)
            self.assertEqual(path, str(adrs))
            self.assertEqual(count, 1)
            self.assertEqual(status, "found")

    def test_falls_back_to_docs_adrs(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            planning = root / "planning"
            planning.mkdir()
            adrs = root / "docs" / "adrs"
            adrs.mkdir(parents=True)
            (adrs / "adr-001-x.md").write_text("# ADR 1\n")
            path, count, status = scan_module.find_adr_directory(planning, root)
            self.assertEqual(path, str(adrs))
            self.assertEqual(count, 1)
            self.assertEqual(status, "found")

    def test_returns_planning_default_when_not_yet_created(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            planning = root / "planning"
            planning.mkdir()
            path, count, status = scan_module.find_adr_directory(planning, root)
            self.assertEqual(path, str(planning / "adrs"))
            self.assertEqual(count, 0)
            self.assertEqual(status, "not-yet-created")


def _write_doc(path: Path, *, frontmatter_type: str = "", h1: str = "", lines: int = 50) -> None:
    """Build a .md file with optional frontmatter, optional H1, and `lines` total lines."""
    path.parent.mkdir(parents=True, exist_ok=True)
    parts: list[str] = []
    if frontmatter_type:
        parts.extend(["---", f"type: {frontmatter_type}", "---", ""])
    if h1:
        parts.extend([f"# {h1}", ""])
    while len(parts) < lines:
        parts.append("body content")
    path.write_text("\n".join(parts[:lines]) + "\n")


class ScanIntegrationTests(unittest.TestCase):
    def test_full_scan_finds_convention_discovery_and_respects_exclusions(self):
        with TemporaryDirectory() as td:
            root = Path(td)
            planning = root / "planning"
            impl = root / "src"
            planning.mkdir()
            impl.mkdir()

            # Convention matches
            _write_doc(planning / "PRD.md", h1="Product Requirements", lines=50)
            _write_doc(root / "docs" / "architecture.md", h1="System Architecture", lines=50)

            # Discovery via frontmatter type (>= MIN_LINES_DISCOVERY)
            _write_doc(root / "docs" / "api-spec.md", frontmatter_type="api", h1="API", lines=40)

            # Discovery via H1 keyword + line count > MIN_LINES_KEYWORD_PROMOTION
            _write_doc(root / "docs" / "data-model.md", h1="Data Model", lines=150)

            # Excluded: matches non-foundational name pattern (story)
            _write_doc(root / "docs" / "story-1.md", frontmatter_type="spec", h1="Foo", lines=50)

            # Excluded: below MIN_LINES_DISCOVERY
            _write_doc(root / "docs" / "short.md", h1="Architecture", lines=10)

            # Excluded: inside implementation_artifacts
            _write_doc(impl / "internal-arch.md", frontmatter_type="architecture", h1="Internal", lines=200)

            # Excluded: inside spec-sync subdirectory
            _write_doc(planning / "spec-sync" / "report.md", frontmatter_type="spec", h1="Report", lines=200)

            args = Namespace(
                planning_artifacts=planning,
                implementation_artifacts=impl,
                project_root=root,
                language="en",
            )
            result = scan_module.scan(args)

            convention_names = {Path(e.path).name for e in result.convention}
            self.assertIn("PRD.md", convention_names)
            self.assertIn("architecture.md", convention_names)

            discovered_names = {Path(e.path).name for e in result.discovered}
            self.assertIn("api-spec.md", discovered_names)
            self.assertIn("data-model.md", discovered_names)

            all_found_names = convention_names | discovered_names
            for excluded in ("story-1.md", "short.md", "internal-arch.md", "report.md"):
                self.assertNotIn(excluded, all_found_names)

            api_entry = next(e for e in result.discovered if Path(e.path).name == "api-spec.md")
            self.assertEqual(api_entry.frontmatter_type, "api")
            self.assertIn("frontmatter type", api_entry.reason)

            data_entry = next(e for e in result.discovered if Path(e.path).name == "data-model.md")
            self.assertIn("h1 keyword", data_entry.reason)


if __name__ == "__main__":
    unittest.main()
