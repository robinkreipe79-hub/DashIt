#!/usr/bin/env python3
"""Pure unit tests for the DashIt engine (no server, no browser).

Run:  python tools/test_engine.py   (from the repo root)
"""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "skill", "scripts"))
import dashit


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
    ROWS: list = [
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

    def test_group_month_granularity(self):
        rows = [
            {"when": datetime(2024, 1, 2)},
            {"when": datetime(2024, 2, 3)},
            {"when": datetime(2024, 2, 20)},
        ]
        out = dashit.query(rows, {"group_by": {"column": "when", "granularity": "month"},
                                  "aggregate": {"fn": "count"}})
        self.assertEqual(dict(out), {"2024-01": 1, "2024-02": 2})


class CsvTyping(unittest.TestCase):
    def _csv(self, tmp):
        p = os.path.join(tmp, "main.csv")
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write("name,count,when,empty\n"
                    "a,3,2024-01-02,\n"
                    "b,NA,2024-02-03,x\n"
                    "c,4.5,,\n")
        return p

    def test_na_markers_do_not_break_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            cols, rows = dashit.load_csv(self._csv(tmp))
            self.assertEqual(cols["count"], "num")
            self.assertEqual(cols["when"], "date")
            self.assertEqual(cols["name"], "str")
            self.assertEqual(rows[1]["count"], None)  # NA -> None, not str
            self.assertNotIsInstance(rows[2]["count"], str)


class FormatVariants(unittest.TestCase):
    def tearDown(self):
        dashit.set_locale("en")

    def test_int_grouping(self):
        self.assertEqual(dashit.fmt(1234567, "int"), "1,234,567")

    def test_signed(self):
        self.assertEqual(dashit.fmt(-4115.0, "signed"), "-4,115")
        self.assertEqual(dashit.fmt(88.0, "eur_signed"), "+€88")

    def test_compact_magnitudes(self):
        self.assertEqual(dashit.fmt(753000.0, "eur"), "€753K")
        self.assertEqual(dashit.fmt(10400.0, "eur"), "€10.4K")


class EndToEndBuild(unittest.TestCase):
    """Build a real micro-project in a temp dir and inspect the artifact."""

    def test_build_produces_html_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "blocks"))
            os.makedirs(os.path.join(tmp, "data"))
            with open(os.path.join(tmp, "data", "main.csv"), "w",
                      encoding="utf-8", newline="") as f:
                f.write("region,val\nWest,10\nEast,-4\nWest,2\n")
            with open(os.path.join(tmp, "dashboard.json"), "w", encoding="utf-8") as f:
                json.dump({
                    "name": "Micro", "subtitle": "", "theme": "light",
                    "data": [{"id": "main", "file": "data/main.csv", "format": "csv"}],
                    "blocks": [
                        {"file": "blocks/kpi.json", "span": 4},
                        {"file": "blocks/bar.json", "span": 8},
                    ],
                }, f)
            with open(os.path.join(tmp, "blocks", "kpi.json"), "w", encoding="utf-8") as f:
                json.dump({"type": "kpi", "title": "Summe", "goal": "test",
                           "data": {"source": "main",
                                    "aggregate": {"column": "val", "fn": "sum"},
                                    "format": "int"},
                           "options": {"note": "test note"}}, f)
            with open(os.path.join(tmp, "blocks", "bar.json"), "w", encoding="utf-8") as f:
                json.dump({"type": "bar", "title": "Je Region", "goal": "test",
                           "data": {"source": "main", "group_by": "region",
                                    "aggregate": {"column": "val", "fn": "sum"}}}, f)
            dashit.build(tmp)
            with open(os.path.join(tmp, "build", "index.html"), encoding="utf-8") as f:
                html = f.read()
            with open(os.path.join(tmp, "build", "report.txt"), encoding="utf-8") as f:
                report = f.read()
            self.assertIn("build ok", report)
            self.assertIn("<!doctype html>", html)
            self.assertIn(">8<", html)             # KPI value 10+2-4
            self.assertIn('class="block block-kpi"', html)
            self.assertIn('class="block block-chart"', html)
            self.assertNotIn("{{state:", html)     # no stray bindings without state
            self.assertNotIn("fetch(", html)       # no client JS without actions

    def test_missing_goal_fails_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "blocks"))
            os.makedirs(os.path.join(tmp, "data"))
            with open(os.path.join(tmp, "data", "main.csv"), "w", encoding="utf-8") as f:
                f.write("a\n1\n")
            with open(os.path.join(tmp, "dashboard.json"), "w", encoding="utf-8") as f:
                json.dump({"name": "X", "theme": "light",
                           "data": [{"id": "main", "file": "data/main.csv",
                                     "format": "csv"}],
                           "blocks": [{"file": "blocks/b.json", "span": 6}]}, f)
            with open(os.path.join(tmp, "blocks", "b.json"), "w", encoding="utf-8") as f:
                json.dump({"type": "bar", "title": "no goal",
                           "data": {"source": "main", "group_by": "a"}}, f)
            with self.assertRaises(dashit.BuildError):
                dashit.build(tmp)


if __name__ == "__main__":
    unittest.main(verbosity=2)
