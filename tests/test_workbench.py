from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("workbench", ROOT / "tools" / "workbench.py")
workbench = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(workbench)


class WorkbenchParserTests(unittest.TestCase):
    def test_legacy_worker_address_remains_valid(self):
        jobs = workbench.parse("@lyrics --max-chars 5000\n!RUN")
        self.assertEqual(jobs[0]["kind"], "worker")
        self.assertEqual(jobs[0]["address"], "lyrics")
        self.assertEqual(jobs[0]["args"], ["--max-chars", "5000"])

    def test_named_tasks_and_dependencies(self):
        jobs = workbench.parse(
            "@edit patch tools/example.py\n"
            "MODE: replace-file\n[[CODE]]\nVALUE = 1\n[[/CODE]]\n"
            "@check test workbench\nNEEDS: edit\n!RUN"
        )
        self.assertEqual([j["id"] for j in jobs], ["edit", "check"])
        self.assertEqual(jobs[1]["needs"], ["edit"])

    def test_create_task_is_supported(self):
        jobs = workbench.parse(
            "@new create docs/new-note.md\n[[CODE]]\n# New note\n[[/CODE]]\n!RUN"
        )
        self.assertEqual(jobs[0]["kind"], "create")
        self.assertEqual(jobs[0]["args"], ["docs/new-note.md"])

    def test_unknown_dependency_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown task"):
            workbench.parse("@x styles\nNEEDS: missing\n!RUN")

    def test_dependency_cycle_rejected(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            workbench.parse(
                "@a styles\nNEEDS: b\n"
                "@b lyrics\nNEEDS: a\n!RUN"
            )

    def test_duplicate_edit_target_rejected(self):
        with self.assertRaisesRegex(ValueError, "each target path only once"):
            workbench.parse(
                "@a create docs/a.md\n[[CODE]]\na\n[[/CODE]]\n"
                "@b create docs/a.md\n[[CODE]]\nb\n[[/CODE]]\n!RUN"
            )

    def test_needs_text_inside_code_block_is_literal(self):
        jobs = workbench.parse(
            "@new create docs/code-note.md\n"
            "[[CODE]]\nNEEDS: this is literal document text\n[[/CODE]]\n!RUN"
        )
        self.assertEqual(jobs[0]["code"], ["NEEDS: this is literal document text"])

    def test_command_tokens_inside_code_block_are_literal(self):
        jobs = workbench.parse(
            "@new create docs/literal-commands.md\\n"
            "[[CODE]]\\n@lyrics this is literal\\n!RUN\\n[[/CODE]]\\n!RUN"
        )
        self.assertEqual(jobs[0]["code"], [
            "@lyrics this is literal",
            "!RUN",
        ])

    def test_absolute_paths_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "repository-relative"):
            workbench.safe_path(str(ROOT / "README.md"))

    def test_parent_escape_paths_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "inside the repository"):
            workbench.safe_path("../outside.txt", must_exist=False)

    def test_unregistered_test_profile_rejected(self):
        with self.assertRaisesRegex(ValueError, "registered profile"):
            workbench.parse("@check test arbitrary-shell\n!RUN")


if __name__ == "__main__":
    unittest.main()
