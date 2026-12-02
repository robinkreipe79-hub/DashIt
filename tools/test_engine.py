#!/usr/bin/env python3
"""Pure unit tests for the DashIt engine (no server, no browser).

Run:  python tools/test_engine.py   (from the repo root)
"""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "skill", "scripts"))
import dashit  # noqa: E402


class LocaleFormatting(unittest.TestCase):
    def tearDown(self):
        dashit.set_locale("en")

    def test_decimal_and_grouping_de(self):
        dashit.set_locale("de")
        self.assertEqual(dashit._dec("37.1"), "37,1")
        self.assertEqual(dashit._grp(9268), "9.268")

    def test_decimal_and_grouping_en(self):
        dashit.set_locale("en")
        self.assertEqual(dashit._dec("37.1"), "37.1")
        self.assertEqual(dashit._grp(9268), "9,268")

    def test_ui_strings_follow_locale(self):
        dashit.set_locale("en")
        self.assertEqual(dashit._t("Entwurf", "Draft"), "Draft")
        dashit.set_locale("de")
        self.assertEqual(dashit._t("Entwurf", "Draft"), "Entwurf")

    def test_pct_format_multiplies_by_100(self):
        dashit.set_locale("en")
        self.assertEqual(dashit.fmt(0.201, "pct"), "20.1%")


class StateHandling(unittest.TestCase):
    def test_get_set_nested(self):
        st = {}
        dashit.state_set(st, "product.status", "Läuft")
        self.assertEqual(dashit.state_get(st, "product.status"), "Läuft")
        self.assertIsNone(dashit.state_get(st, "product.missing"))
        self.assertIsNone(dashit.state_get(st, "nothing.here.at.all"))

    def test_bindings_bake_fallback_and_mark_live(self):
        html, paths = dashit.apply_state_bindings(
            '<p>Status: {{state:product.status}}</p>', {"product": {"status": "Geplant"}})
        self.assertEqual(paths, ["product.status"])
        self.assertIn('data-state="product.status"', html)
        self.assertIn(">Geplant</span>", html)

    def test_bindings_missing_value_show_dash(self):
        html, paths = dashit.apply_state_bindings("X {{state:a.b}} Y", {})
        self.assertEqual(paths, ["a.b"])
        self.assertIn(">—</span>", html)

    def test_bindings_escape_values(self):
        html, _ = dashit.apply_state_bindings("{{state:k}}", {"k": "<script>"})
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


class ActionRegistry(unittest.TestCase):
    def _write(self, tmp, data):
        p = os.path.join(tmp, "actions.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f)
        return p

    def test_valid_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, {"actions": [
                {"id": "a", "type": "open", "target": "https://x.example"},
                {"id": "b", "type": "run", "command": ["python", "x.py"]},
                {"id": "c", "type": "state_cycle", "key": "s", "values": [1, 2]},
            ]})
            reg = dashit.load_actions(tmp)
            self.assertEqual(set(reg), {"a", "b", "c"})
            self.assertTrue(reg["b"]["confirm"], "run must default to confirm")

    def test_duplicate_id_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, {"actions": [
                {"id": "a", "type": "open", "target": "x"},
                {"id": "a", "type": "open", "target": "y"},
            ]})
            with self.assertRaises(dashit.BuildError):
                dashit.load_actions(tmp)

    def test_unknown_type_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, {"actions": [{"id": "a", "type": "shell"}]})
            with self.assertRaises(dashit.BuildError):
                dashit.load_actions(tmp)

    def test_run_without_command_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, {"actions": [{"id": "a", "type": "run"}]})
            with self.assertRaises(dashit.BuildError):
                dashit.load_actions(tmp)

    def test_cycle_without_values_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write(tmp, {"actions": [{"id": "a", "type": "state_cycle", "key": "k"}]})
            with self.assertRaises(dashit.BuildError):
                dashit.load_actions(tmp)

    def test_missing_file_is_empty_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(dashit.load_actions(tmp), {})


class QueryBasics(unittest.TestCase):
    ROWS = [
        {"region": "West", "cat": "A", "val": 10.0, "when": "2024-01-01"},
        {"region": "West", "cat": "B", "val": -5.0, "when": "2024-02-01"},
        {"region": "East", "cat": "A", "val": 7.5, "when": "2024-02-01"},
    ]

    def test_filter_coerces_string_number(self):
        out = dashit.query(self.ROWS, {"filter": {"column": "val", "op": "gt", "value": "8"},
                                       "aggregate": {"column": "val", "fn": "sum"}})
        # single aggregate over the filtered set: only 10.0 passes > 8
        self.assertEqual(out, [("", 10.0)])

    def test_group_sum(self):
        out = dashit.query(self.ROWS, {"group_by": "region",
                                       "aggregate": {"column": "val", "fn": "sum"}})
        got = dict(out)
        self.assertAlmostEqual(got["West"], 5.0)
        self.assertAlmostEqual(got["East"], 7.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
