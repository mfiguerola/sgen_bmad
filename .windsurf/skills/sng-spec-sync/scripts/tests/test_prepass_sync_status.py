"""
Unit tests for prepass-sync-status.py.

Run from skill root:
    python3 -m unittest discover -s scripts/tests

The script under test has a hyphenated filename and cannot be imported as a
regular module, so we load it via importlib.
"""

from __future__ import annotations

import importlib.util
import sys
import unittest
import unittest.mock as mock
from pathlib import Path
from tempfile import TemporaryDirectory


SCRIPT_PATH = Path(__file__).resolve().parent.parent / "prepass-sync-status.py"
_spec = importlib.util.spec_from_file_location("prepass_sync_status", SCRIPT_PATH)
prepass = importlib.util.module_from_spec(_spec)
sys.modules["prepass_sync_status"] = prepass
_spec.loader.exec_module(prepass)


class ParseMinimalYamlTests(unittest.TestCase):
    def test_flat_stories_shape(self):
        text = (
            "stories:\n"
            "  - key: story-1.1\n"
            "    status: done\n"
            "  - key: story-1.2\n"
            "    status: in-progress\n"
        )
        result = prepass._parse_minimal_yaml(text)
        self.assertEqual(len(result["stories"]), 2)
        self.assertEqual(result["stories"][0], {"key": "story-1.1", "status": "done"})
        self.assertEqual(result["stories"][1], {"key": "story-1.2", "status": "in-progress"})

    def test_nested_epics_shape(self):
        text = (
            "epics:\n"
            "  - id: epic-1\n"
            "    stories:\n"
            "      - key: story-1.1\n"
            "        status: done\n"
            "      - key: story-1.2\n"
            "        status: in-progress\n"
            "  - id: epic-2\n"
            "    stories:\n"
            "      - key: story-2.1\n"
            "        status: Done\n"
        )
        result = prepass._parse_minimal_yaml(text)
        pairs = {(s["key"], s["status"]) for s in result["stories"]}
        self.assertIn(("story-1.1", "done"), pairs)
        self.assertIn(("story-1.2", "in-progress"), pairs)
        self.assertIn(("story-2.1", "done"), pairs)

    def test_quoted_keys_and_status_are_stripped_and_lowercased(self):
        text = (
            "stories:\n"
            "  - key: \"story-1.1\"\n"
            "    status: \"Done\"\n"
            "  - key: 'story-1.2'\n"
            "    status: 'IN-PROGRESS'\n"
        )
        result = prepass._parse_minimal_yaml(text)
        self.assertEqual(result["stories"][0], {"key": "story-1.1", "status": "done"})
        self.assertEqual(result["stories"][1], {"key": "story-1.2", "status": "in-progress"})

    def test_strips_inline_and_full_line_comments(self):
        text = (
            "# top-level comment\n"
            "stories:\n"
            "  - key: story-1.1  # inline\n"
            "    status: done\n"
        )
        result = prepass._parse_minimal_yaml(text)
        self.assertEqual(result["stories"], [{"key": "story-1.1", "status": "done"}])


class ExtractDoneStoryKeysTests(unittest.TestCase):
    def test_walks_nested_structure_and_is_case_insensitive(self):
        parsed = {
            "epics": [
                {"id": "epic-1", "stories": [
                    {"key": "story-1.1", "status": "done"},
                    {"key": "story-1.2", "status": "in-progress"},
                ]},
                {"id": "epic-2", "stories": [
                    {"key": "story-2.1", "status": "DONE"},
                ]},
            ]
        }
        done = prepass.extract_done_story_keys(parsed)
        self.assertEqual(set(done), {"story-1.1", "story-2.1"})

    def test_dedups_repeated_keys(self):
        parsed = {"stories": [
            {"key": "story-1.1", "status": "done"},
            {"key": "story-1.1", "status": "done"},
        ]}
        done = prepass.extract_done_story_keys(parsed)
        self.assertEqual(done, ["story-1.1"])

    def test_accepts_alternative_key_fields(self):
        parsed = {"stories": [
            {"story_id": "story-A", "status": "done"},
            {"id": "story-B", "status": "done"},
            {"story_key": "story-C", "status": "done"},
        ]}
        done = prepass.extract_done_story_keys(parsed)
        self.assertEqual(set(done), {"story-A", "story-B", "story-C"})


class ParseTraceConsumedTests(unittest.TestCase):
    def test_extracts_scope_column_and_skips_header_separator(self):
        with TemporaryDirectory() as td:
            trace = Path(td) / "trace.md"
            trace.write_text(
                "# Trace\n\n"
                "## Consumed sources\n\n"
                "| run-id | scope | source | sections |\n"
                "|--------|-------|--------|----------|\n"
                "| 2026-01-01 | story-3.2 | path/to/story.md | Dev Notes |\n"
                "| 2026-01-02 | story-3.3 | path/to/other.md | Tasks |\n\n"
                "## Other section\n\nignored\n"
            )
            self.assertEqual(
                prepass.parse_trace_consumed(trace),
                {"story-3.2", "story-3.3"},
            )

    def test_returns_empty_when_section_missing(self):
        with TemporaryDirectory() as td:
            trace = Path(td) / "trace.md"
            trace.write_text("# Trace\n\nNo consumed sources here.\n")
            self.assertEqual(prepass.parse_trace_consumed(trace), set())

    def test_returns_empty_when_path_missing_or_none(self):
        self.assertEqual(prepass.parse_trace_consumed(Path("/nonexistent/trace.md")), set())
        self.assertEqual(prepass.parse_trace_consumed(None), set())


class ParseTraceRowsTests(unittest.TestCase):
    def test_extracts_rows_with_all_columns(self):
        with TemporaryDirectory() as td:
            trace = Path(td) / "trace.md"
            trace.write_text(
                "# Trace\n\n"
                "## Consumed sources\n\n"
                "| run-id | scope | source | sections |\n"
                "|--------|-------|--------|----------|\n"
                "| 2026-05-10T1430Z | story-3.2 | path/to/story.md | Dev Notes |\n"
                "| 2026-05-13T0900Z | epic-3 | path/to/retro.md | Discoveries |\n\n"
                "## Omitted (permanent)\n\nignored\n"
            )
            rows = prepass.parse_trace_rows(trace)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0], {
                "run_id": "2026-05-10T1430Z",
                "scope": "story-3.2",
                "source": "path/to/story.md",
                "sections": "Dev Notes",
            })
            self.assertEqual(rows[1]["scope"], "epic-3")

    def test_pads_missing_columns(self):
        with TemporaryDirectory() as td:
            trace = Path(td) / "trace.md"
            trace.write_text(
                "## Consumed sources\n\n"
                "| run-id | scope |\n"
                "|--------|-------|\n"
                "| 2026-05-10T1430Z | story-3.2 |\n"
            )
            rows = prepass.parse_trace_rows(trace)
            self.assertEqual(rows[0], {
                "run_id": "2026-05-10T1430Z",
                "scope": "story-3.2",
                "source": "",
                "sections": "",
            })


class LoadYamlFallbackTests(unittest.TestCase):
    def test_falls_back_to_minimal_parser_when_pyyaml_unavailable(self):
        """Force `import yaml` to fail and verify minimal parser kicks in."""
        with TemporaryDirectory() as td:
            sprint = Path(td) / "sprint-status.yaml"
            sprint.write_text(
                "stories:\n"
                "  - key: story-1.1\n"
                "    status: done\n"
            )
            with mock.patch.dict(sys.modules, {"yaml": None}):
                result = prepass.load_yaml(sprint)
            self.assertEqual(result, {"stories": [{"key": "story-1.1", "status": "done"}]})


class ResolveStoryPathTests(unittest.TestCase):
    def test_returns_none_when_impl_dir_does_not_exist(self):
        path, candidates = prepass.resolve_story_path(Path("/nonexistent/impl"), "story-1.1")
        self.assertIsNone(path)
        self.assertEqual(candidates, [])

    def test_matches_literal_key_glob(self):
        with TemporaryDirectory() as td:
            impl = Path(td)
            (impl / "story-1.1-auth.md").touch()
            (impl / "story-1.2-payments.md").touch()
            path, candidates = prepass.resolve_story_path(impl, "story-1.1")
            self.assertEqual(path, str(impl / "story-1.1-auth.md"))
            self.assertEqual(candidates, [str(impl / "story-1.1-auth.md")])

    def test_matches_dash_normalized_variant_when_literal_misses(self):
        """story-3.2 key but file is story-3-2-foo.md (dots normalized to dashes)."""
        with TemporaryDirectory() as td:
            impl = Path(td)
            (impl / "story-3-2-auth.md").touch()
            path, candidates = prepass.resolve_story_path(impl, "story-3.2")
            self.assertEqual(path, str(impl / "story-3-2-auth.md"))
            self.assertEqual(candidates, [str(impl / "story-3-2-auth.md")])

    def test_returns_none_when_no_match(self):
        with TemporaryDirectory() as td:
            impl = Path(td)
            (impl / "story-other.md").touch()
            path, candidates = prepass.resolve_story_path(impl, "story-9.9")
            self.assertIsNone(path)
            self.assertEqual(candidates, [])

    def test_picks_shortest_filename_when_multiple_match(self):
        with TemporaryDirectory() as td:
            impl = Path(td)
            (impl / "story-1.1-auth.md").touch()
            (impl / "story-1.1-auth-with-a-very-long-slug.md").touch()
            path, candidates = prepass.resolve_story_path(impl, "story-1.1")
            self.assertEqual(path, str(impl / "story-1.1-auth.md"))
            self.assertEqual(len(candidates), 2)

    def test_dedups_when_literal_and_normalized_globs_overlap(self):
        """story-foo has no dots so both patterns are identical — must not double-count."""
        with TemporaryDirectory() as td:
            impl = Path(td)
            (impl / "story-foo-bar.md").touch()
            path, candidates = prepass.resolve_story_path(impl, "story-foo")
            self.assertEqual(path, str(impl / "story-foo-bar.md"))
            self.assertEqual(len(candidates), 1)


class MainImplementationArtifactsTests(unittest.TestCase):
    """End-to-end check that --implementation-artifacts enriches the payload."""

    def _run_main(self, argv: list[str]) -> dict:
        import io
        stdout = io.StringIO()
        with mock.patch.object(sys, "argv", ["prepass"] + argv), \
             mock.patch.object(sys, "stdout", stdout):
            rc = prepass.main()
        self.assertEqual(rc, 0)
        import json as _json
        return _json.loads(stdout.getvalue())

    def test_payload_unchanged_when_flag_absent(self):
        with TemporaryDirectory() as td:
            sprint = Path(td) / "sprint-status.yaml"
            sprint.write_text(
                "stories:\n"
                "  - key: story-1.1\n"
                "    status: done\n"
            )
            payload = self._run_main(["--sprint-status", str(sprint)])
            self.assertNotIn("unsynced_resolved", payload)
            self.assertNotIn("unsynced_unresolved", payload)
            self.assertEqual(payload["unsynced"], ["story-1.1"])

    def test_payload_enriched_with_resolved_paths(self):
        with TemporaryDirectory() as td:
            tdp = Path(td)
            sprint = tdp / "sprint-status.yaml"
            sprint.write_text(
                "stories:\n"
                "  - key: story-1.1\n"
                "    status: done\n"
                "  - key: story-1.2\n"
                "    status: done\n"
            )
            impl = tdp / "impl"
            impl.mkdir()
            (impl / "story-1.1-auth.md").touch()
            # story-1.2 deliberately missing to exercise the unresolved path

            payload = self._run_main([
                "--sprint-status", str(sprint),
                "--implementation-artifacts", str(impl),
            ])
            keys = {item["key"]: item["path"] for item in payload["unsynced_resolved"]}
            self.assertEqual(keys["story-1.1"], str(impl / "story-1.1-auth.md"))
            self.assertIsNone(keys["story-1.2"])
            self.assertEqual(payload["unsynced_unresolved"], ["story-1.2"])
            self.assertEqual(payload["unsynced_ambiguous"], [])
            self.assertTrue(payload["implementation_artifacts_present"])

    def test_trace_history_and_last_sync_aggregates(self):
        with TemporaryDirectory() as td:
            tdp = Path(td)
            sprint = tdp / "sprint-status.yaml"
            sprint.write_text(
                "stories:\n"
                "  - key: story-1.1\n"
                "    status: done\n"
            )
            trace = tdp / "trace.md"
            trace.write_text(
                "## Consumed sources\n\n"
                "| run-id | scope | source | sections |\n"
                "|--------|-------|--------|----------|\n"
                "| 2026-04-01T0900Z | story-1.1 | a.md | Dev |\n"
                "| 2026-05-10T1430Z | epic-3    | b.md | Discoveries |\n"
                "| 2026-05-12T1000Z | story-1.1 | a.md | Dev (resync) |\n"
            )
            payload = self._run_main([
                "--sprint-status", str(sprint),
                "--trace", str(trace),
            ])
            self.assertEqual(payload["last_sync_run_id"], "2026-05-12T1000Z")
            self.assertEqual(
                payload["last_sync_per_scope"],
                {"story-1.1": "2026-05-12T1000Z", "epic-3": "2026-05-10T1430Z"},
            )
            self.assertEqual(len(payload["trace_history"]), 3)
            self.assertEqual(payload["trace_history"][0]["run_id"], "2026-05-12T1000Z")

    def test_ambiguous_resolution_recorded(self):
        with TemporaryDirectory() as td:
            tdp = Path(td)
            sprint = tdp / "sprint-status.yaml"
            sprint.write_text(
                "stories:\n"
                "  - key: story-1.1\n"
                "    status: done\n"
            )
            impl = tdp / "impl"
            impl.mkdir()
            (impl / "story-1.1-auth.md").touch()
            (impl / "story-1.1-auth-alt.md").touch()

            payload = self._run_main([
                "--sprint-status", str(sprint),
                "--implementation-artifacts", str(impl),
            ])
            self.assertEqual(len(payload["unsynced_ambiguous"]), 1)
            self.assertEqual(payload["unsynced_ambiguous"][0]["key"], "story-1.1")
            self.assertEqual(len(payload["unsynced_ambiguous"][0]["candidates"]), 2)
            # The single "path" still points to the shortest match
            resolved = payload["unsynced_resolved"][0]
            self.assertEqual(resolved["path"], str(impl / "story-1.1-auth.md"))


if __name__ == "__main__":
    unittest.main()
