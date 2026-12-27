"""Offline catalog contracts. No Firefox, Tk widgets, network or physical input."""
from dataclasses import FrozenInstanceError, replace
import unittest

from experiment_registry import CATALOG, Experiment, ExperimentRegistry, Variant


def keys(entries):
    return [v.id for item in entries for v in item.variants]


class CatalogContracts(unittest.TestCase):
    def test_legacy_order_and_bindings(self):
        expected = {
            "A32": "a32", "A34": "a34", "A36": "a36", "A38": "a38", "A41": "a41",
            "STRONG": "strong", "STRONG14000": "strong14000", "A27V4": "a27_v4",
        }
        self.assertEqual(keys(CATALOG.search(live_only=True)), list(expected))
        for key, module in expected.items():
            with self.subTest(key=key):
                plan = CATALOG.require_plan(key)
                self.assertEqual(plan.adapter.__name__, f"engine001_{module}_live")
                identity = plan.adapter.report_identity()
                self.assertEqual(identity["schema"], plan.adapter.SCHEMA)
                self.assertEqual(identity["plan_sha256"], plan.adapter.PLAN_SHA)
                self.assertEqual(identity["archive_sha256"], plan.adapter.ARCHIVE_SHA)

    def test_quota_and_warnings_follow_the_plan(self):
        for key in keys(CATALOG.search(live_only=True)):
            plan = CATALOG.require_plan(key)
            text = plan.quota_text(300)
            if key in ("A41", "STRONG", "STRONG14000", "A27V4"):
                self.assertIn("5990/6000", text)
                self.assertIn("резерв 10 CHALK", text)
            else:
                self.assertEqual(text, "резерв 300 CHALK")
            short = {"STRONG14000": 69, "A27V4": 137}.get(key)
            if short:
                self.assertIn(str(short), plan.warning)
                self.assertIn("MODEL_ONLY", plan.warning)
            else:
                self.assertFalse(plan.warning)

    def test_search_filters_children_without_mutating_catalog(self):
        self.assertEqual(keys(CATALOG.search("  strong 14 ")), ["STRONG14000"])
        self.assertEqual(keys(CATALOG.search("geo1-e Wv")), ["GEO1-E-WV"])
        self.assertEqual(keys(CATALOG.search("контур дуга", group="diagnostics")),
                         ["BOARD-CLOSED-01-ARC"])
        self.assertEqual(len(CATALOG.search("strong")[0].variants), 2)
        self.assertEqual(len(CATALOG.search("geo1-e")[0].variants), 5)
        self.assertEqual(CATALOG.search("missing"), ())
        self.assertEqual(CATALOG.search("strong", group="archive"), ())

    def test_prototypes_and_unknown_ids_never_resolve(self):
        previews = set(keys(CATALOG.search())) - set(keys(CATALOG.search(live_only=True)))
        self.assertIn("GEO1-E-PINK", previews)
        self.assertIn("BOARD-CLOSED-01-CW", previews)
        for key in previews | {"", "unknown", "A32 ", "a32", "GEO1-E", "BOARD-CLOSED-01"}:
            with self.subTest(key=key), self.assertRaises(ValueError):
                CATALOG.require_plan(key)

    def test_reorder_and_extension_preserve_existing_keys(self):
        extra = Experiment("NEW", "Пример", "new-group", (Variant("NEW-X", "X"),))
        catalog = ExperimentRegistry((extra, *reversed(CATALOG.search())))
        self.assertEqual(keys(catalog.search(group="new-group")), ["NEW-X"])
        for key in keys(CATALOG.search(live_only=True)):
            self.assertIs(catalog.require_plan(key), CATALOG.require_plan(key))
        with self.assertRaises(FrozenInstanceError):
            catalog.require_plan("A32").label = "changed"

    def test_reject_invalid_metadata_before_display(self):
        a, b = CATALOG.search()[:2]
        v = a.variants[0]
        for bad in (replace(a, id=b.id), replace(a, version=2), replace(a, id="../A32"),
                    replace(a, variants=()), replace(a, variants=b.variants),
                    replace(a, variants=(v, replace(v, id="CLONE")))):
            with self.assertRaises(ValueError):
                ExperimentRegistry((bad, b))
        for plan in (replace(v.plan, reference="../x.png"), replace(v.plan, control="CON.png"),
                     replace(v.plan, control=v.plan.reference.upper()), replace(v.plan, adapter=None)):
            with self.assertRaises(ValueError):
                ExperimentRegistry((replace(a, variants=(replace(v, plan=plan),)),))
