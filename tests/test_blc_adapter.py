"""
Taktical Vision
Vision-BLC-Adapter / 0.1 Genesis

Automatische Adapter-Funktionstests.
"""

import unittest
import json

from decimal import Decimal

from core.vision_core import VisionCore
from core.vision_registry import VisionRegistry
from core.vision_catalog import VisionCatalog
from core.vision_connector import VisionConnector
from core.vision_eda import VisionEDA
from core.vision_blc_adapter import VisionBLCAdapter


class TestVisionBLCAdapter(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.adapter = VisionBLCAdapter()
        cls.core = VisionCore()

        cls.request = {
            "grundbaustein": "Genesis",
            "parameter": {
                "vorkommen": {
                    "K1.1": 3
                }
            },
            "funktionsauswahl": {
                "K1.1": ["F1", "F2", "F3"]
            },
            "koordinaten": ["K1.1"],
            "kreuzpunkte": [
                ["K1", "K2"]
            ]
        }

        cls.information = cls.core.receive(
            cls.request,
            source="Adapter-Test"
        )

        cls.model = cls.adapter.build(
            cls.adapter.receive(
                cls.information
            )
        )

    # 1. Informationsaufnahme
    def test_receive(self):

        information = self.core.receive(
            "Genesis"
        )

        self.assertEqual(
            self.adapter.receive(information),
            {"grundbaustein": "Genesis"}
        )

        self.assertEqual(
            self.adapter.receive(
                self.information
            ),
            self.request
        )

        invalid = (
            "",
            "   ",
            123,
            [],
            {},
            {
                "grundbaustein": "Test",
                "unknown": True
            },
            {
                "grundbaustein": "Test",
                "parameter": {
                    "anzahl": 13
                }
            },
            {
                "grundbaustein": "Test",
                "parameter": {
                    "genauigkeit": 25
                }
            },
            {
                "grundbaustein": "Test",
                "parameter": {
                    "unknown": 1
                }
            }
        )

        for value in invalid:

            with self.subTest(value=value):

                with self.assertRaises(
                    (TypeError, ValueError)
                ):

                    self.adapter.receive(
                        self.core.receive(value)
                    )

    # 2. Modellgenerierung
    def test_build(self):

        self.assertEqual(
            self.model["grundbaustein"],
            "Genesis"
        )

        self.assertEqual(
            self.model["Y"],
            Decimal("32")
        )

        self.assertEqual(
            len(
                self.model["kategorienpunkte"]
            ),
            1555
        )

        nodes = {
            node["id"]: node
            for node
            in self.model["kategorienpunkte"]
        }

        self.assertEqual(
            nodes["K1.1"]["vorkommen"],
            3
        )

        self.assertFalse(
            self.model["kontextanalyse"]["aktiv"]
        )

    # 3. Funktionsselektion
    def test_select(self):

        selected = self.adapter.select(
            self.model,
            self.request
        )

        self.assertEqual(
            len(selected["nodes"]),
            1555
        )

        self.assertEqual(
            selected["functions"],
            {"K1.1": ["F1", "F2", "F3"]}
        )

        self.assertEqual(
            selected["coordinates"],
            ["K1.1"]
        )

        self.assertEqual(
            selected["pairs"],
            [["K1", "K2"]]
        )

        invalid = (
            {"koordinaten": ["K99"]},
            {"koordinaten": ["K1"] * 37},
            {
                "funktionsauswahl": {
                    "K1.1": ["F9"]
                }
            },
            {
                "funktionsauswahl": {
                    "K1.1": ["F1", "F1"]
                }
            },
            {"kreuzpunkte": [["K1"]]},
            {
                "kreuzpunkte":
                [["K1", "K2"]] * 7
            }
        )

        for request in invalid:

            with self.subTest(request=request):

                with self.assertRaises(
                    (TypeError, ValueError)
                ):

                    self.adapter.select(
                        self.model,
                        request
                    )

    # 4. Funktionsausfuehrung
    def test_execute(self):

        selected = self.adapter.select(
            self.model,
            self.request
        )

        result = self.adapter.execute(
            self.model,
            selected
        )

        self.assertEqual(
            len(result["functions"]),
            3
        )

        self.assertEqual(
            [
                record["status"]
                for record in result["functions"]
            ],
            [
                "ausgefuehrt",
                "ausgefuehrt",
                "nicht_ausfuehrbar"
            ]
        )

        self.assertEqual(
            len(result["coordinates"]),
            1
        )

        self.assertEqual(
            result["coordinates"][0]["id"],
            "K1.1"
        )

        intersection = result["intersections"][0]

        self.assertGreater(
            intersection["count"],
            0
        )

        self.assertEqual(
            intersection["count"],
            len(intersection["points"])
        )

        for point in intersection["points"]:

            self.assertEqual(
                point["hauptwort"],
                "Identifikation"
            )

            self.assertEqual(
                len(point["funktionen"]),
                3
            )

            self.assertFalse(
                point["konsensneubildung"]
            )

    # 5. Ergebnisaufbereitung und Ausgabe
    def test_output(self):

        selected = self.adapter.select(
            self.model,
            self.request
        )

        executed = self.adapter.execute(
            self.model,
            selected
        )

        prepared = self.adapter.prepare(
            self.information,
            self.model,
            executed
        )

        result = self.adapter.output(
            prepared
        )

        self.assertEqual(
            result["structure"]["total"],
            1555
        )

        self.assertEqual(
            result["structure"]["functions"],
            4662
        )

        self.assertEqual(
            result["structure"]["executable"],
            2
        )

        self.assertEqual(
            result["structure"]["pending"],
            4660
        )

        self.assertEqual(
            [
                record["status"]
                for record in result["records"]
            ],
            ["executed", "executed", "pending"]
        )

        for record in result["records"]:

            self.assertEqual(
                record["information_id"],
                self.information.id
            )

            self.assertEqual(
                record["source"],
                "Adapter-Test"
            )

            self.assertEqual(
                record["category"],
                "K1.1"
            )

        self.assertEqual(
            Decimal(result["Y"]),
            Decimal("32")
        )

        self.assertFalse(
            result["context_analysis"]
        )

        encoded = json.dumps(
            result,
            ensure_ascii=False,
            allow_nan=False
        )

        self.assertLessEqual(
            len(encoded.encode("utf-8")),
            self.adapter.MAX_OUTPUT
        )

        with self.assertRaises(ValueError):

            self.adapter.output({
                "value": "X" * 500001
            })

        with self.assertRaises(ValueError):

            self.adapter.output({
                "value": Decimal("NaN")
            })

    # 6. Genesis-Anschluss und EDA
    def test_integration(self):

        core = VisionCore()
        registry = VisionRegistry()
        catalog = VisionCatalog()

        adapter = VisionBLCAdapter()

        registry.register(
            adapter.codec()
        )

        catalog.load(registry)

        self.assertTrue(
            registry.availability(
                "Vision-BLC"
            )
        )

        connector = VisionConnector(
            core,
            registry
        )

        information = connector.receive(
            self.request,
            source="Genesis-Test"
        )

        results = connector.transfer(
            information,
            ["Vision-BLC"]
        )

        self.assertEqual(
            len(results),
            1
        )

        self.assertEqual(
            results[0]["status"],
            "executed"
        )

        value = results[0]["value"]

        self.assertEqual(
            value["information_id"],
            information.id
        )

        with VisionEDA(":memory:") as database:

            identifiers = database.store(
                value["records"]
            )

            self.assertEqual(
                len(identifiers),
                3
            )

            records = database.select(
                codec="Vision-BLC",
                category="K1.1"
            )

            self.assertEqual(
                len(records),
                3
            )

            summary = database.summary(
                codec="Vision-BLC"
            )

            self.assertEqual(
                summary["by_status"],
                {
                    "executed": 2,
                    "pending": 1
                }
            )

            self.assertFalse(
                summary["consensus"]
            )

        # Inkompatibler Informationstyp
        incompatible = connector.transfer(
            connector.receive(123),
            ["Vision-BLC"]
        )

        self.assertEqual(
            incompatible[0]["status"],
            "incompatible"
        )


if __name__ == "__main__":
    unittest.main()
